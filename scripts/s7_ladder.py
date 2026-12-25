"""Bậc thang hiểu nghĩa (docs/07_ladder.md). Dùng: s7_ladder.py candidates|build|second|report

candidates: 10 bài đứng đầu của 4B cho LLM chọn → pick/batch_*.jsonl (s7_pick.sh)
build: gộp mọi bậc, xáo trộn, ghi lô chấm mù → label/batch_*.jsonl (s3_label.sh claude)
second: cặp Claude không cho là D → label/second (s3_label.sh codex)
"""

import json
import sys
from pathlib import Path

import numpy as np
import polars as pl
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer

from narrativecast.config import load_config
from narrativecast.embed.confirm import nearest, second_round
from narrativecast.embed.pairs import System, folder, majority, read_rater, write_batches
from narrativecast.forecast.report import vn, write

cfg = second_round(load_config())
OUT = Path(cfg["paths"]["interim"]) / "s7_ladder"
MODELS = {
    "MiniLM": "minilm/comment",
    "Qwen3 0.6B": "qwen_stance/comment",
    "Qwen3 4B": "qwen4b_stance/comment",
}
posts = pl.read_parquet(folder(cfg) / "posts.parquet")
ids, text = posts["id"].to_list(), posts["text"].fill_null("").to_list()
at = {p: k for k, p in enumerate(ids)}
old = pl.read_csv("configs/embedding_confirm2.csv")
anchors = sorted(at[a] for a in old["a"].unique())
author, root = posts["author"].to_numpy(), posts["root"].to_numpy()


def allowed(i):
    return (author != author[i]) & (root != root[i])


def bm25(k=1.2, b=0.75):
    x = CountVectorizer(stop_words="english").fit_transform(text).tocsr().astype(float)
    n, size = x.shape[0], np.asarray(x.sum(1)).ravel()
    df = np.bincount(x.indices, minlength=x.shape[1])
    idf = np.log(1 + (n - df + 0.5) / (df + 0.5))
    query = x[anchors].copy()
    query.data[:] = 1
    rows = np.repeat(np.arange(n), np.diff(x.indptr))
    x.data = x.data * (k + 1) / (x.data + k * (1 - b + b * size[rows] / size.mean()))
    x.data *= idf[x.indices]
    return (query @ x.T).toarray()


def lexical():
    v = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), min_df=2, sublinear_tf=True)
    z = v.fit_transform(text)
    yield "TF-IDF", (z[anchors] @ z.T).toarray()
    yield "BM25", bm25()
    yield "Ngẫu nhiên", np.random.default_rng(cfg["seed"] + 77).random((len(anchors), len(ids)))


def candidates():
    system = System(cfg, *MODELS["Qwen3 4B"].split("/"), ids)
    rng, rows = np.random.default_rng(cfg["seed"] + 78), []
    for n, i in enumerate(anchors):
        best = np.argsort(-np.where(allowed(i), system.against_all(i), -np.inf))[:10]
        order = [int(j) for j in rng.permutation(best)]
        options = {str(k + 1): text[j] for k, j in enumerate(order)}
        rows.append({"i": n, "a": text[i], "options": options, "ids": [ids[j] for j in order]})
    where = OUT / "pick"
    where.mkdir(parents=True, exist_ok=True)
    (OUT / "options.json").write_text(json.dumps([[ids[anchors[r["i"]]], r["ids"]] for r in rows]))
    for k in range(0, len(rows), 6):
        lines = [
            json.dumps({c: r[c] for c in ("i", "a", "options")}, ensure_ascii=False)
            for r in rows[k : k + 6]
        ]
        (where / f"batch_{k // 6:02d}.jsonl").write_text("\n".join(lines) + "\n")
    print("bài neo", len(rows))


def picked():
    options, got = json.loads((OUT / "options.json").read_text()), {}
    for f in sorted((OUT / "pick").glob("agy_batch_*.csv")):
        for line in f.read_text().split():
            i, k = map(int, line.split(","))
            got[i] = (options[i][0], options[i][1][k - 1], "LLM")
    if set(got) != set(range(len(options))):
        raise SystemExit(f"Error: LLM mới chọn {len(got)}/{len(options)}")
    return list(got.values())


def build():
    rows = picked()
    for name, system in MODELS.items():
        rows += [(a, b, name) for a, b, _ in nearest(cfg, system, posts, anchors)]
    for name, s in lexical():
        for n, i in enumerate(anchors):
            rows.append((ids[i], ids[int(np.where(allowed(i), s[n], -np.inf).argmax())], name))
    top = pl.DataFrame(rows, schema=["a", "b", "system"], orient="row")
    pairs = top.group_by("a", "b", maintain_order=True).agg(pl.col("system").str.join("|"))
    pairs = pairs.sample(fraction=1, shuffle=True, seed=cfg["seed"] + 79).with_row_index("i")
    (OUT / "label").mkdir(exist_ok=True)
    pairs.write_parquet(OUT / "pairs.parquet")
    write_batches(pairs, posts, OUT / "label", 30)
    print("cặp cần chấm:", len(pairs))


def second():
    pairs = pl.read_parquet(OUT / "pairs.parquet").join(read_rater(OUT / "label", "claude"), on="i")
    where = OUT / "label/second"
    where.mkdir(exist_ok=True)
    todo = pairs.filter(pl.col("claude") != "D")
    write_batches(todo, posts, where, 60)
    print("đã chấm", len(pairs), "| cần gán lần hai", len(todo))


def report():
    pairs = pl.read_parquet(OUT / "pairs.parquet")
    n = len(pairs)
    pairs = pairs.join(read_rater(OUT / "label", "claude"), on="i", how="left")
    pairs = pairs.join(read_rater(OUT / "label/second", "codex"), on="i", how="left")
    missing = pairs.filter(
        pl.col("claude").is_null() | ((pl.col("claude") != "D") & pl.col("codex").is_null())
    )
    if len(missing):
        raise SystemExit(f"Error: thiếu nhãn ở {len(missing)}/{n} cặp")
    label = [majority(list(v)) for v in pairs.select("claude", "codex").iter_rows()]
    pairs = pairs.with_columns(label=pl.Series(label, dtype=pl.String)).sort("i")
    pairs.write_csv("configs/ladder_labels.csv")
    long = pairs.with_columns(pl.col("system").str.split("|")).explode("system")
    names = ["Ngẫu nhiên", "TF-IDF", "BM25", *MODELS, "LLM"]
    hit = {}
    for s in names:
        t = long.filter(pl.col("system") == s).sort("a")
        if len(t) != len(anchors):
            raise SystemExit(f"Error: {s} có {len(t)} cặp")
        hit[s] = {c: (t["label"] == c).fill_null(False).to_numpy().astype(float) for c in "SO"}
        hit[s]["một phiếu"] = (
            (t["claude"] == "S") | (t["codex"] == "S").fill_null(False)
        ).to_numpy() * 1.0
    m = len(anchors)
    w = np.random.default_rng(cfg["seed"]).multinomial(m, np.full(m, 1 / m), size=10_000) / m

    def ci(v):
        lo, hi = np.quantile(w @ v, [0.025, 0.975])
        return f"{vn(lo)} đến {vn(hi)}"

    lines = [
        "# S7 — Bậc thang hiểu nghĩa",
        "",
        f"{m} bài neo, {n} cặp, chấm mù một lượt. Thiết kế: docs/07_ladder.md.",
        "",
        "| Bậc | S@1 (cả hai bên cho S) | KTC 95% | O@1 | S@1 nếu chỉ cần một bên |",
        "|---|---|---|---|---|",
    ]
    for s in names:
        v = hit[s]
        lines.append(
            f"| {s} | {vn(v['S'].mean())} | {ci(v['S'])} | {vn(v['O'].mean())} | {vn(v['một phiếu'].mean())} |"
        )
    word = max(("TF-IDF", "BM25"), key=lambda s: hit[s]["S"].mean())
    lines += ["", "| So sánh S@1 | Chênh | KTC 95% | p hai phía |", "|---|---|---|---|"]
    for a, b, note in (
        ("Qwen3 4B", word, "**H5** "),
        ("LLM", "Qwen3 4B", ""),
        ("MiniLM", "BM25", ""),
        ("LLM", word, ""),
    ):
        v = hit[a]["S"] - hit[b]["S"]
        d = w @ v
        p = min(1.0, 2 * min((d <= 0).mean(), (d >= 0).mean()))
        lines.append(
            f"| {note}{a} trừ {b} | {vn(v.mean())} | {ci(v)} | {p:.4f} |".replace("0.", "0,")
        )
    write(cfg, "s7_ladder", lines)


if __name__ == "__main__":
    {"candidates": candidates, "build": build, "second": second, "report": report}[sys.argv[1]]()
