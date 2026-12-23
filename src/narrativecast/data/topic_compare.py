"""So các bộ lọc chủ đề: học nhãn trước kỳ, chấm nhãn của kỳ kế tiếp (đến hết 06/2025).

Điểm do `scripts/s2_compare_train.py` tạo trên GPU.
Đọc điểm thô của từng mô hình ở mọi kỳ (`data/interim/topic_compare/scores.parquet`: id, k là số thứ
tự kỳ, mỗi mô hình một cột; `first` là xác suất của bộ lọc đầu tiên), học cách ghép trên nhãn giữ
lại của quá khứ rồi chấm. Ghi reports/tables/s2_filter_compare.md.
"""

from __future__ import annotations

import numpy as np
import polars as pl
from sklearn.metrics import average_precision_score

from narrativecast.config import ROOT, load_config
from narrativecast.data.candidates import month_epoch
from narrativecast.data.topic import apply_stack, fit_stack

SETS = {
    "TF-IDF": ["tfidf"],
    "MiniLM": ["minilm"],
    "DistilRoBERTa": ["distilroberta"],
    "DeBERTa-v3-base": ["deberta"],
    "MPNet": ["mpnet"],
    "RoBERTa-large": ["roberta"],
    "RoBERTa-large + TF-IDF": ["roberta", "tfidf"],
    "MPNet + RoBERTa-large + TF-IDF": ["mpnet", "roberta", "tfidf"],
    "DeBERTa-v3-base + MPNet + RoBERTa-large + TF-IDF": ["deberta", "mpnet", "roberta", "tfidf"],
    "DeBERTa-v3-large": ["deberta_large"],
    "**DeBERTa-v3-large + MPNet + RoBERTa-large + TF-IDF (chọn)**": [
        "deberta_large",
        "mpnet",
        "roberta",
        "tfidf",
    ],
}
LATE = ["p5", "p6", "p7"]  # nhãn thêm sau khi có bộ lọc đầu tiên: chỉ để học, không để chấm


def next_period(df: pl.DataFrame, names: list[str], starts: list[int]) -> pl.DataFrame:
    """Xác suất của mỗi bài, từ mô hình và cách ghép chỉ học dữ liệu trước kỳ chứa nó."""
    out = []
    for k, (start, end) in enumerate(zip(starts, starts[1:], strict=False)):
        part = df.filter(pl.col("k") == k)
        t = pl.col("t")
        held = part.filter(t.is_between(start - 730 * 86_400, start, closed="left"))
        test = part.filter(t.is_between(start, end, closed="left"), ~pl.col("batch").is_in(LATE))
        fit = fit_stack(
            held["y"].to_numpy(), held.select(names).to_numpy(), held["weight"].to_numpy()
        )
        p = apply_stack(test.select(names).to_numpy(), fit)
        out.append(test.with_columns(p=pl.Series(p)))
    return pl.concat(out).sort("id")


def recall_at(y: np.ndarray, p: np.ndarray, w: np.ndarray, target: float) -> float:
    """Recall lớn nhất còn giữ precision ≥ target (bỏ 100 bài đầu, nơi ước lượng quá nhiễu)."""
    order = np.argsort(-p, kind="stable")
    hit, seen = np.cumsum((y * w)[order]), np.cumsum(w[order])
    ok = np.flatnonzero((hit / seen >= target) & (np.arange(len(y)) >= 100))
    return float(hit[ok[-1]] / hit[-1]) if len(ok) else 0.0


def run() -> None:
    cfg = load_config()
    topic, interim = cfg["topic"], cfg["paths"]["interim"]
    labels = pl.read_csv(ROOT / topic["labels"]).with_columns(weight="fit_weight")
    where = pl.scan_parquet(interim / "candidates" / "*.parquet").select("id", "t", "root")
    where = where.filter(pl.col("id").is_in(labels["id"].implode())).collect()
    scores = pl.read_parquet(interim / "topic_compare" / "scores.parquet")
    df = scores.join(labels, on="id").join(where, on="id")
    dev = [m for m in topic["periods"] if month_epoch(m) <= cfg["data"]["dev_end_epoch"]]
    starts = [month_epoch(m) for m in dev]

    base = next_period(df, ["tfidf"], starts)
    y, w = base["y"].to_numpy(), base["weight"].to_numpy()
    _, thread = np.unique(base["root"].to_numpy(), return_inverse=True)
    rng, n = np.random.default_rng(cfg["seed"]), thread.max() + 1
    draws = [np.bincount(rng.integers(0, n, n), minlength=n)[thread] * w for _ in range(500)]

    def f(v: float, sign: str = "", digits: int = 3) -> str:
        return f"{v:{sign}.{digits}f}".replace(".", ",")

    first = base["first"].to_numpy()
    old = [average_precision_score(y, first, sample_weight=d) for d in draws]
    rows = [("Bộ lọc đầu tiên (nhãn cũ, ngưỡng 0,752)", first, 0.7516)]
    for name, parts in SETS.items():
        rows.append((name, next_period(df, parts, starts)["p"].to_numpy(), topic["limit"]))
    chosen = next(p for name, p, _ in rows if "(chọn)" in name)
    now = [average_precision_score(y, chosen, sample_weight=d) for d in draws]
    lines = [
        "# S2 — So các bộ lọc chủ đề",
        "",
        "Sinh bởi `python -m narrativecast.data.topic_compare`. Học nhãn trước kỳ, chấm nhãn "
        f"của kỳ kế tiếp; {len(y):,} bài 04/2023–06/2025 có trọng số; KTC 95% bootstrap "
        "theo thread, ghép cặp với bộ lọc đầu tiên (`cũ`) và với bộ được chọn.",
        "",
        "| Bộ lọc | AP | Hơn cũ (KTC AP) | Hơn bộ chọn (KTC AP) | Recall ở precision 0,85 / 0,90 | Precision / recall ở ngưỡng |",  # noqa: E501
        "|---|---|---|---|---|---|",
    ]
    for name, p, limit in rows:
        mine = [average_precision_score(y, p, sample_weight=d) for d in draws]

        def ci(than: np.ndarray, base: list[float], p=p, mine=mine) -> str:
            if p is than:
                return "–"
            lo, hi = np.quantile(np.subtract(mine, base), [0.025, 0.975])
            return f"{f(lo, '+')} đến {f(hi, '+')}"

        kept = p >= limit
        hit = (y * w)[kept].sum()
        lines.append(
            f"| {name} | {f(average_precision_score(y, p, sample_weight=w))} "
            f"| {ci(first, old)} | {ci(chosen, now)} "
            f"| {f(recall_at(y, p, w, 0.85), digits=2)} / {f(recall_at(y, p, w, 0.9), digits=2)} "
            f"| {f(hit / w[kept].sum())} / {f(hit / (y * w).sum())} |"
        )
    text = "\n".join(lines) + "\n"
    (cfg["paths"]["tables"] / "s2_filter_compare.md").write_text(text, "utf-8")
    print(text)


if __name__ == "__main__":
    run()
