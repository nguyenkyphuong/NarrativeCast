"""Chấm mọi phương án biểu diễn trên bộ cặp bình luận và ghi bảng so sánh.

Tiêu chí (chốt trước khi có nhãn): trung bình của AUC(cùng so với trái lập trường) và
AUC(cùng so với khác mệnh đề). Bài neo số chẵn dùng để chọn, số lẻ để báo cáo. KTC 95% bootstrap
theo bài neo. Nhãn M (vừa cùng vừa trái) và cặp không có đa số bị loại khỏi phép đo.
"""

from __future__ import annotations

import json

import numpy as np
import polars as pl
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import average_precision_score

from narrativecast.config import load_config
from narrativecast.embed.encode import fetch
from narrativecast.embed.pairs import NOT_MODELS, PAIRS, System, folder, load_eval
from narrativecast.embed.units import KINDS, text_hash

LAMBDAS = [0.05, 0.1, 0.2, 0.4]
DIMS = [512, 256]


def wins(pos: np.ndarray, neg: np.ndarray) -> np.ndarray:
    """Ma trận thắng: 1 nếu cặp dương điểm cao hơn cặp âm, 0,5 nếu bằng."""
    d = pos[:, None] - neg[None, :]
    return (d > 0) + 0.5 * (d == 0)


def weighted_auc(win: np.ndarray, wp: np.ndarray, wn: np.ndarray) -> np.ndarray:
    """AUC cho từng dòng trọng số bootstrap (B × số cặp)."""
    return ((wp @ win) * wn).sum(1) / (wp.sum(1) * wn.sum(1))


def bootstrap_weights(anchor: np.ndarray, n: int, seed: int) -> np.ndarray:
    """Dòng 0 là dữ liệu gốc; các dòng sau rút lại nguyên bài neo."""
    groups, code = np.unique(anchor, return_inverse=True)
    rng = np.random.default_rng(seed)
    counts = rng.multinomial(len(groups), np.full(len(groups), 1 / len(groups)), size=n)
    return np.r_[np.ones((1, len(groups))), counts][:, code].astype(float)


def criteria(score: np.ndarray, label: np.ndarray, w: np.ndarray) -> dict[str, np.ndarray]:
    s, o, d = (label == c for c in "SOD")
    so = weighted_auc(wins(score[s], score[o]), w[:, s], w[:, o])
    sd = weighted_auc(wins(score[s], score[d]), w[:, s], w[:, d])
    return {"so": so, "sd": sd, "mean": (so + sd) / 2}


def contradiction(cfg: dict, texts: list[tuple[str, str]]) -> np.ndarray:
    """Xác suất mâu thuẫn của cặp đơn vị, trung bình hai chiều; có cache theo mã băm văn bản."""
    spec = cfg["embedding"]["models"]["polarity"]
    path = folder(cfg) / f"nli_{spec['revision'][:12]}.json"
    cache = json.loads(path.read_text()) if path.exists() else {}
    both = texts + [(b, a) for a, b in texts]
    keys = [f"{text_hash(a)}|{text_hash(b)}" for a, b in both]
    todo = {k: ab for k, ab in zip(keys, both, strict=True) if k not in cache}
    if todo:
        from sentence_transformers import CrossEncoder

        model = CrossEncoder(str(fetch(spec["repo"], spec["revision"])), max_length=256)
        p = model.predict(
            list(todo.values()), batch_size=64, apply_softmax=True, show_progress_bar=False
        )
        cache |= {k: float(v) for k, v in zip(todo, p[:, 0], strict=True)}
        path.write_text(json.dumps(cache))
    p = np.array([cache[k] for k in keys])
    return (p[: len(texts)] + p[len(texts) :]) / 2


def all_scores(cfg: dict, pairs: pl.DataFrame) -> tuple[dict[str, np.ndarray], dict]:
    """Điểm của mọi phương án trên các cặp; khóa là tên phương án."""
    base = folder(cfg)
    posts = pl.read_parquet(base / "posts.parquet")
    ids = posts["id"].to_list()
    at = {p: k for k, p in enumerate(ids)}
    ij = [(at[a], at[b]) for a, b in pairs.select("a", "b").iter_rows()]
    units = pl.read_parquet(base / "units" / "opinion.parquet")
    texts = units["text"].to_list()
    p = load_eval(cfg, "polarity", "opinion", units)
    polar = p[:, 0] - p[:, 1]
    out, best_units = {}, {}
    tfidf = TfidfVectorizer(sublinear_tf=True, min_df=2, stop_words="english")
    x = tfidf.fit_transform(posts["text"])
    out["tfidf/comment"] = np.array([x[i].multiply(x[j]).sum() for i, j in ij])
    for model in cfg["embedding"]["models"]:
        if model in NOT_MODELS:
            continue
        for kind in KINDS:
            system = System(cfg, model, kind, ids)
            grids = [system.unit_scores(i, j) for i, j in ij]
            name = f"{model}/{kind}"
            out[name] = np.array([g.max() for g in grids])
            if kind != "opinion":
                continue
            gaps = [
                np.abs(polar[system.rows(i)][:, None] - polar[system.rows(j)][None]) / 2
                for i, j in ij
            ]
            for lam in LAMBDAS:
                out[f"{name}+cực({lam})"] = np.array(
                    [(g - lam * h).max() for g, h in zip(grids, gaps, strict=True)]
                )
            top = [np.unravel_index(g.argmax(), g.shape) for g in grids]
            best_units[name] = [
                (texts[system.starts[i] + u], texts[system.starts[j] + v])
                for (i, j), (u, v) in zip(ij, top, strict=True)
            ]
            if model in ("gemma", "qwen", "qwen_stance"):
                for dim in DIMS:
                    small = System(cfg, model, kind, ids, dim)
                    out[f"{name}@{dim}"] = np.array([small.unit_scores(i, j).max() for i, j in ij])
    return out, best_units


def evaluate(cfg: dict) -> tuple[pl.DataFrame, pl.DataFrame, dict]:
    pairs = pl.read_csv(PAIRS).filter(pl.col("label").is_in(["S", "O", "D"]))
    scores, best_units = all_scores(cfg, pairs)
    label, anchor = pairs["label"].to_numpy(), pairs["anchor"].to_numpy()
    halves = {"select": anchor % 2 == 0, "report": anchor % 2 == 1}
    weights = {h: bootstrap_weights(anchor[m], 2000, cfg["seed"]) for h, m in halves.items()}

    def row(name: str, score: np.ndarray) -> tuple[dict, np.ndarray]:
        r: dict = {"system": name}
        for h, m in halves.items():
            c = criteria(score[m], label[m], weights[h])
            r |= {f"{h}_{k}": v[0] for k, v in c.items()}
            if h == "report":
                r["lo"], r["hi"] = np.nanquantile(c["mean"][1:], [0.025, 0.975])
                r["ap"] = average_precision_score(label[m] == "S", score[m])
            else:
                draws = c["mean"]  # KTC của chênh lệch dùng để chọn nên chỉ tính trên nửa chọn
        return r, draws

    rows, draws = [], {}
    for name, score in scores.items():
        r, draws[name] = row(name, score)
        rows.append(r)
    # Phép đối chứng đắt nhất: đọc từng cặp bằng NLI. Chỉ áp cho hai phương án opinion tốt nhất.
    ranked = sorted((r for r in rows if r["system"] in best_units), key=lambda r: -r["select_mean"])
    for r0 in ranked[:2]:
        name = r0["system"]
        c = contradiction(cfg, best_units[name])
        for lam in LAMBDAS:
            r, draws[f"{name}+nli({lam})"] = row(f"{name}+nli({lam})", scores[name] - lam * c)
            rows.append(r)
    table = pl.DataFrame(rows).sort("select_mean", descending=True)
    best = draws[table["system"][0]]
    diff = [np.nanquantile(best[1:] - draws[s][1:], [0.025, 0.975]) for s in table["system"]]
    table = table.with_columns(
        gap_lo=pl.Series([d[0] for d in diff]), gap_hi=pl.Series([d[1] for d in diff])
    )
    return table, pairs, halves


def run() -> None:
    cfg = load_config()
    table, pairs, halves = evaluate(cfg)
    counts = {h: pairs.filter(m)["label"].value_counts().sort("label") for h, m in halves.items()}

    def f(v: float) -> str:
        return f"{v:.3f}".replace(".", ",")

    lines = [
        "# S3 — So sánh biểu diễn văn bản trên cặp bình luận",
        "",
        "Sinh bởi `python -m narrativecast.embed.evaluate`. Bài 04/2023–06/2025.",
        "",
        "Số cặp: "
        + "; ".join(
            f"{'nửa chọn' if h == 'select' else 'nửa báo cáo'} "
            + ", ".join(f"{a} {n}" for a, n in c.iter_rows())
            for h, c in counts.items()
        )
        + " (S cùng mệnh đề, O trái lập trường, D khác mệnh đề).",
        "",
        "Tiêu chí = trung bình AUC(S>O) và AUC(S>D). Xếp theo nửa chọn; các cột còn lại đo trên "
        "nửa báo cáo. Cột cuối: KTC 95% của (dòng đầu − dòng này) trên nửa chọn, bootstrap theo "
        "bài neo. TF-IDF và các biến thể (cực, nli, @dim) không góp cặp nên AUC của chúng hơi "
        "lạc quan.",
        "",
        "| Phương án | Tiêu chí, nửa chọn | Tiêu chí, báo cáo (KTC 95%) | AUC S>O | AUC S>D "
        "| AP của S | Dòng đầu hơn |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in table.iter_rows(named=True):
        lines.append(
            f"| {r['system']} | {f(r['select_mean'])} "
            f"| {f(r['report_mean'])} ({f(r['lo'])}–{f(r['hi'])}) | {f(r['report_so'])} "
            f"| {f(r['report_sd'])} | {f(r['ap'])} | {f(r['gap_lo'])} đến {f(r['gap_hi'])} |"
        )
    out = cfg["paths"]["tables"] / "s3_representation.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[4:]))


if __name__ == "__main__":
    run()
