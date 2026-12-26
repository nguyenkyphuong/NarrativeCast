"""Bảng Top-5 cho báo cáo: hệ thống và đối thủ trúng mấy trên năm (test 2026, dự báo đã lưu).

Cùng luật với demo/build.py `record`; không khớp lại gì. KTC: bootstrap ghép cặp theo khối 8 tuần.
Dùng: python scripts/s9_top5.py > reports/tables/s9_top5.md
"""

import numpy as np
import polars as pl

from narrativecast.config import load_config
from narrativecast.narratives.space import epoch

NAMES, TOP, BLOCK, TIMES = ("đủ", "giữ nguyên", "trộn"), 5, 8, 2000


def main() -> None:
    cfg = load_config()
    floor = {h: x[0] for h, x in cfg["forecast"]["floors"].items()}
    d = pl.read_parquet("data/processed/direction/forecast_v2_test.parquet").cast({"T": pl.Int64})
    d = d.filter((pl.col("T") >= epoch(cfg["forecast"]["test_first"])) & (pl.col("label") >= 0))
    print("# S9 — Top-5 của hệ thống so với chép lại 28 ngày trước (test 2026)\n")
    print("Số narrative được chọn thật sự vào Top-5 và đạt sàn số người, trung bình trên 5.")
    print("Sinh bởi `scripts/s9_top5.py` từ dự báo đã lưu; chênh kèm KTC 95% khối 8 tuần. Mô tả.\n")
    print("| h | Tuần | Hệ thống | Chép lại 28 ngày trước | Trộn | Hệ thống trừ chép lại |")
    print("|---|---|---|---|---|---|")
    rng = np.random.default_rng(cfg["seed"])
    for h in (7, 14, 28):
        hits = {}
        for name in NAMES:
            by = []
            g = d.filter((pl.col("h") == h) & (pl.col("model") == name)).sort("T", "narrative")
            for _, x in g.group_by("T", maintain_order=True):
                c, m = x["count"].to_numpy(), x["m"].to_numpy()
                top = np.argsort(-m, kind="stable")[:TOP]
                by.append((c[top] >= max(np.sort(c)[-TOP], floor[h])).sum())
            hits[name] = np.array(by, float)
        gap, n = hits["đủ"] - hits["giữ nguyên"], len(hits["đủ"])
        at = rng.integers(0, n - BLOCK + 1, (TIMES, -(-n // BLOCK)))[:, :, None] + np.arange(BLOCK)
        low, high = np.percentile(gap[at.reshape(TIMES, -1)[:, :n]].mean(1), [2.5, 97.5])
        a, b, c = (f"{hits[k].mean():.2f}" for k in NAMES)
        print(f"| {h} | {n} | {a} | {b} | {c} | {gap.mean():+.2f} ({low:+.2f} đến {high:+.2f}) |")


if __name__ == "__main__":
    main()
