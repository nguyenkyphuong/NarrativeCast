"""Bao nhiêu bài đúng chủ đề bị loại ngay ở vòng từ khóa (chưa từng tới bộ phân loại)?

  sample  rút mẫu theo tầng từ các bài 04/2023–06/2025 không phải ứng viên, ghi lô gán nhãn
  report  gộp nhãn (đa số ba bên), ước lượng số bài sót và recall của cả hai vòng

Gán nhãn: scripts/s2_label.sh codex|claude|agy data/interim/s2_labels/outside3
"""

from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

import numpy as np
import polars as pl
from sklearn.metrics import cohen_kappa_score

from narrativecast.config import ROOT, load_config
from narrativecast.data.candidates import (
    EVIDENCE,
    ID_LOOKBACK,
    ai_pattern,
    month_epoch,
    with_context,
)
from narrativecast.data.download import months
from narrativecast.data.labeling import guard
from narrativecast.data.topic_eval import decision_stamp, known_labels, load_pool

LABELS = ROOT / "configs" / "topic_outside_labels.csv"
SIZES = ROOT / "configs" / "topic_outside_strata.csv"
STAMP = ROOT / "configs" / "topic_outside_stamp.txt"
# Tầng: thread có bài được giữ hay không × bài hoặc ngữ cảnh có từ về AI hay không.
STRATA = {
    "thread_ai": ("Thread có bài được giữ, có từ về AI", 300),
    "thread_no_ai": ("Thread có bài được giữ, không có từ về AI", 300),
    "other_ai": ("Thread khác, có từ về AI", 300),
    "other_no_ai": ("Thread khác, không có từ về AI", 600),
}
RATERS = ("claude", "codex", "agy")


def folder(cfg: dict) -> Path:
    return Path(cfg["paths"]["interim"]) / "s2_labels" / "outside3"


def dev_months(cfg: dict) -> list[str]:
    return [
        m for m in months("2023-04", "2025-06") if month_epoch(m) < cfg["data"]["dev_end_epoch"]
    ]


def run_sample(cfg: dict) -> None:
    interim, out = Path(cfg["paths"]["interim"]), folder(cfg)
    clean = pl.scan_parquet(interim / "clean" / "*.parquet")
    vocabulary = json.loads((interim / "vocabulary.json").read_text())
    stamp = decision_stamp(load_pool(cfg).select("id", "t", "kept").collect())
    kept = pl.scan_parquet(cfg["paths"]["processed"] / "topic.parquet").select("root", "t")
    kept = kept.filter(pl.col("t") < cfg["data"]["dev_end_epoch"]).collect()
    roots = kept["root"].unique().implode()
    rng = np.random.default_rng(cfg["seed"] + 20)
    counts, best = dict.fromkeys(STRATA, 0), {s: [] for s in STRATA}
    for name in dev_months(cfg):
        year, month = map(int, name.split("-"))
        after = month_epoch(f"{year + month // 12}-{month % 12 + 1:02d}")
        inside = pl.col("t").is_between(month_epoch(name), after, closed="left")
        cand = pl.read_parquet(interim / "candidates" / f"{name}.parquet", columns=["id"])["id"]
        df = clean.filter(inside).collect().filter(~pl.col("id").is_in(cand.implode()))
        refs = pl.concat([df["parent"], df["root"]]).unique()
        near = pl.col("id").is_between(df["id"].min() - ID_LOOKBACK, df["id"].max())
        context = clean.filter(near & pl.col("id").is_in(refs.implode()))
        df = with_context(df.sort("id"), context.select("id", "title", "text").collect())
        thread = (
            pl.when(pl.col("root").is_in(roots)).then(pl.lit("thread")).otherwise(pl.lit("other"))
        )
        ai = EVIDENCE.str.contains(ai_pattern(vocabulary[name]))
        tail = pl.when(ai).then(pl.lit("_ai")).otherwise(pl.lit("_no_ai"))
        df = df.select(
            "id",
            "own",
            "parent_text",
            "root_title",
            stratum=thread + tail,
            u=pl.Series(rng.random(len(df))),
        )
        for (s,), part in df.partition_by("stratum", as_dict=True).items():
            counts[s] += len(part)
            best[s] = [pl.concat([*best[s], part]).bottom_k(STRATA[s][1], by="u")]
        print(name, counts, flush=True)
    sample = pl.concat([b for v in best.values() for b in v])
    sample = sample.sample(fraction=1, shuffle=True, seed=cfg["seed"]).drop("u").with_row_index("i")
    out.mkdir(parents=True, exist_ok=True)
    guard(out, sample)
    STAMP.write_text(stamp + "\n")
    sample.write_parquet(out / "sample.parquet")
    pl.DataFrame({"stratum": list(counts), "n": list(counts.values())}).write_csv(SIZES)
    for start in range(0, len(sample), 50):
        lines = [
            json.dumps(
                {
                    "i": r["i"],
                    "title": r["root_title"][:200],
                    "parent": r["parent_text"][:350],
                    "text": r["own"][:1200],
                },
                ensure_ascii=False,
            )
            for r in sample[start : start + 50].iter_rows(named=True)
        ]
        (out / f"batch_{start // 50:02d}.jsonl").write_text("\n".join(lines) + "\n")
    print("mẫu:", len(sample))


def collect(cfg: dict) -> None:
    out = folder(cfg)
    df = pl.read_parquet(out / "sample.parquet").select("i", "id", "stratum")
    for r in RATERS:
        files = [f for f in sorted(out.glob(f"{r}_batch_*.csv")) if f.stat().st_size]
        votes = [pl.read_csv(f, has_header=False, new_columns=["i", r]) for f in files]
        votes = pl.concat(votes).unique("i", keep="first").with_columns(pl.col("i").cast(pl.UInt32))
        df = df.join(votes, on="i", how="left")
    if df.null_count().select(RATERS).sum_horizontal().item():
        raise ValueError("còn bài chưa đủ ba nhãn")
    y = (pl.sum_horizontal(RATERS) >= 2).cast(pl.Int8)
    df.with_columns(y=y).sort("id").drop("i").write_csv(LABELS)


def labelled(cfg: dict) -> tuple[int, int]:
    """Bài đúng chủ đề (được giữ, bị loại) trong các ứng viên đã có nhãn từ trước.

    Chúng không thuộc tổng thể của mẫu eval nên được đếm thẳng, không ngoại suy.
    """
    where = Path(cfg["paths"]["interim"]) / "topic_scores"
    files = [where / f"{m}.parquet" for m in dev_months(cfg)]
    known = pl.scan_parquet(files).select("id", "kept").collect().join(known_labels(cfg), on="id")
    kept = known.filter(pl.col("y") == 1)["kept"]
    return int(kept.sum()), int((~kept).sum())


def run_report(cfg: dict) -> None:
    if folder(cfg).exists():
        collect(cfg)
    df, sizes = pl.read_csv(LABELS), dict(pl.read_csv(SIZES).iter_rows())
    rng = np.random.default_rng(cfg["seed"])
    lines, missed, draws = [], 0.0, np.zeros(10_000)
    for s, (title, _) in STRATA.items():
        y = df.filter(pl.col("stratum") == s)["y"].to_numpy()
        k, n = int(y.sum()), len(y)
        draw = rng.beta(k + 0.5, n - k + 0.5, 10_000) * sizes[s]  # Jeffreys
        lo, hi = np.quantile(draw, [0.025, 0.975])
        missed, draws = missed + k / n * sizes[s], draws + draw
        lines.append((title, sizes[s], n, k, k / n * sizes[s], lo, hi))
    lab = pl.read_csv(ROOT / cfg["topic"]["eval_labels"])
    pool = load_pool(cfg).select("id", "t", "kept").collect()
    if STAMP.read_text().strip() != decision_stamp(pool):
        raise ValueError("Mẫu ngoài ứng viên được rút với một bộ lọc khác: rút mẫu mới")
    n = {bool(k): v for k, v in pool.group_by("kept").len().iter_rows()}
    kept, dropped = (lab.filter(pl.col("kept") == k)["y"].to_numpy() for k in (1, 0))
    # Tổng thể của eval5 là ứng viên trừ các bài đã có nhãn; phần đã có nhãn được cộng thẳng.
    known_kept, known_lost = labelled(cfg)

    def split(a: np.ndarray, b: np.ndarray) -> tuple[float, float]:
        return a.mean() * n[True] + known_kept, b.mean() * n[False] + known_lost

    found, lost = split(kept, dropped)
    boot = [
        split(rng.choice(kept, len(kept)), rng.choice(dropped, len(dropped))) for _ in range(10_000)
    ]
    f, d = np.array(boot).T
    stage1 = np.quantile((f + d) / (f + d + draws), [0.025, 0.975])
    both = np.quantile(f / (f + d + draws), [0.025, 0.975])
    share = np.quantile(draws / (f + d + draws), [0.025, 0.975])
    total = found + lost + missed

    def num(v: float) -> str:
        return f"{v:,.0f}".replace(",", ".")

    def pct(v: float) -> str:
        return f"{100 * v:.1f}%".replace(".", ",")

    agree = [
        f"{a}–{b} {cohen_kappa_score(df[a].to_list(), df[b].to_list()):.2f}".replace(".", ",")
        for a, b in itertools.combinations(RATERS, 2)
    ]
    text = [
        "# S2 — Bài đúng chủ đề bị loại ở vòng từ khóa",
        "",
        f"Sinh bởi `python -m narrativecast.data.topic_outside report`. {len(df)} bài không phải "
        "ứng viên, 04/2023–06/2025, ba bên gán mù (Claude, Codex, Gemini), nhãn theo đa số. "
        "KTC 95%: Jeffreys theo tầng, bootstrap cho mẫu eval5.",
        "",
        "| Tầng | Số bài | Mẫu | Đúng chủ đề | Ước lượng số bài sót (KTC 95%) |",
        "|---|---|---|---|---|",
        *(
            f"| {t} | {num(size)} | {m} | {k} | {num(v)} ({num(lo)}–{num(hi)}) |"
            for t, size, m, k, v, lo, hi in lines
        ),
        "",
        f"- Bài đúng chủ đề trong ứng viên: khoảng {num(found + lost)}; ngoài ứng viên: khoảng "
        f"{num(missed)}, tức {pct(missed / total)} tổng số (KTC {pct(share[0])}–{pct(share[1])}).",
        f"- Recall của vòng từ khóa: {pct((found + lost) / total)} "
        f"(KTC {pct(stage1[0])}–{pct(stage1[1])}).",
        f"- **Recall của cả hai vòng: {pct(found / total)}** (KTC {pct(both[0])}–{pct(both[1])}).",
        f"- Trong đó {num(known_kept + known_lost)} bài đã có nhãn từ trước được đếm thẳng. Khoảng "
        "tin cậy ghép bootstrap (trong ứng viên) với hậu nghiệm Jeffreys (ngoài ứng viên), nên là "
        "khoảng xấp xỉ; tầng không thấy bài đúng nào đóng góp phần lớn độ rộng.",
        f"- Đồng thuận κ: {'; '.join(agree)}.",
    ]
    (cfg["paths"]["tables"] / "s2_outside.md").write_text("\n".join(text) + "\n", "utf-8")
    print("\n".join(text))


if __name__ == "__main__":
    {"sample": run_sample, "report": run_report}[sys.argv[1]](load_config())
