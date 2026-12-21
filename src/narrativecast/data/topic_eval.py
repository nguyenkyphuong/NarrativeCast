"""Đo bộ lọc chủ đề trên giai đoạn phát triển (sau kỳ gán nhãn huấn luyện, trước 07/2025).

`sample` rút 200 bài được giữ và 300 bài ứng viên bị loại, trộn lẫn để người gán không biết
bài thuộc nhóm nào. `report` tính precision, recall và khoảng tin cậy từ nhãn cuối cùng.
"""

from __future__ import annotations

import sys

import numpy as np
import polars as pl

from narrativecast.config import ROOT, load_config
from narrativecast.data.candidates import month_epoch
from narrativecast.data.labeling import write_batches

N_KEPT, N_DROPPED = 200, 300


def load_pool(cfg: dict) -> pl.DataFrame:
    interim, topic = cfg["paths"]["interim"], cfg["topic"]
    scores = pl.scan_parquet(interim / "topic_scores" / "*.parquet")
    return (
        pl.scan_parquet(interim / "candidates" / "*.parquet")
        .join(scores, on="id")
        .filter(
            pl.col("t").is_between(
                month_epoch(topic["periods"][0]), cfg["data"]["dev_end_epoch"], closed="left"
            )
        )
    )


def wilson(k: float, n: float, z: float = 1.96) -> tuple[float, float]:
    """Khoảng tin cậy Wilson 95% cho một tỉ lệ."""
    p, d = k / n, 1 + z * z / n
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    mid = (p + z * z / (2 * n)) / d
    return mid - half, mid + half


def recall_interval(
    kept: np.ndarray, dropped: np.ndarray, n_kept: int, n_dropped: int, seed: int
) -> tuple[float, float, float]:
    """Recall trong tập ứng viên, suy từ hai mẫu phân tầng; khoảng tin cậy bằng bootstrap."""
    rng = np.random.default_rng(seed)

    def value(a: np.ndarray, b: np.ndarray) -> float:
        found, missed = a.mean() * n_kept, b.mean() * n_dropped
        return found / (found + missed)

    boot = [
        value(rng.choice(kept, len(kept)), rng.choice(dropped, len(dropped))) for _ in range(4000)
    ]
    return value(kept, dropped), *np.quantile(boot, [0.025, 0.975])


def run_sample(name: str, seed: int) -> None:
    cfg = load_config()
    pool = load_pool(cfg)
    used = pl.read_csv(ROOT / cfg["topic"]["labels"])["id"]
    ids = pool.select("id", "kept").filter(~pl.col("id").is_in(used.implode())).collect().sort("id")
    pick = pl.concat(
        [
            ids.filter(pl.col("kept")).sample(N_KEPT, seed=seed),
            ids.filter(~pl.col("kept")).sample(N_DROPPED, seed=seed),
        ]
    )
    rows = pool.filter(pl.col("id").is_in(pick["id"].implode())).collect().sort("id")
    write_batches(rows, cfg["paths"]["interim"] / "s2_labels" / name, 50, seed)
    print(ids.group_by("kept").len())


def run_report() -> None:
    """Đọc nhãn cuối ở `topic.eval_labels` (id, kept, claude, agy, y)."""
    cfg = load_config()
    lab = pl.read_csv(ROOT / cfg["topic"]["eval_labels"])
    n = dict(load_pool(cfg).group_by("kept").len().collect().iter_rows())
    kept = lab.filter(pl.col("kept") == 1)["y"].to_numpy()
    dropped = lab.filter(pl.col("kept") == 0)["y"].to_numpy()
    lo, hi = wilson(kept.sum(), len(kept))
    r, rlo, rhi = recall_interval(kept, dropped, n[True], n[False], cfg["seed"])
    text = "# S2 — Chất lượng bộ lọc chủ đề\n\nSinh tự động bởi `narrativecast.data.topic_eval`. "
    text += "Giai đoạn 04/2023–06/2025, sau kỳ gán nhãn huấn luyện.\n\n"
    text += "| Đại lượng | Giá trị | KTC 95% |\n|---|---|---|\n"
    text += f"| Precision ({len(kept)} bài được giữ) | {kept.mean():.3f} | {lo:.3f}–{hi:.3f} |\n"
    text += f"| Recall trong tập ứng viên | {r:.3f} | {rlo:.3f}–{rhi:.3f} |\n"
    both = lab.filter(pl.col("claude").is_not_null() & pl.col("agy").is_not_null())
    agree = (both["claude"] == both["agy"]).mean()
    a, b = both["claude"].mean(), both["agy"].mean()
    kappa = (agree - (e := a * b + (1 - a) * (1 - b))) / (1 - e)
    text += f"| Đồng thuận Claude–Gemini ({len(both)} bài) | {agree:.3f}, kappa {kappa:.3f} | |\n"
    for rater in ("claude", "agy"):
        only = lab.filter(pl.col("kept") == 1)[rater].mean()
        text += f"| Precision nếu chỉ theo {rater} | {only:.3f} | |\n"
    (cfg["paths"]["tables"] / "s2_topic_filter.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    if sys.argv[1] == "sample":
        run_sample(sys.argv[2], int(sys.argv[3]))
    else:
        run_report()
