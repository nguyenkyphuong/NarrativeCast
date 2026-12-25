"""Độ nhạy của bảng chính: không dùng tổng tương lai → reports/tables/s7_level.md

Ba cách đặt mức: tổng tuần thật (bản chính), hệ số học từ 8 origin gần nhất đã chín, và để nguyên.
"""

import numpy as np
import polars as pl
from s7_main import NAMES, cfg, epoch, intensity, scaled, score, table

from narrativecast.narratives.space import DAY


def matured(week, count, guess, h, last=8):
    """Nhân dự báo tại T với tổng thật / tổng đoán của `last` origin gần nhất có nhãn đã chín."""
    out, times = np.full(len(count), np.nan), np.unique(week)
    for T in times:
        z = np.isin(week, times[times + h * DAY <= T][-last:])
        if z.any():
            out[week == T] = guess[week == T] * count[z].sum() / guess[z].sum()
    return out


def main():
    dev, val = cfg["data"]["dev_end_epoch"], epoch(cfg["forecast"]["val_end"])
    first = epoch(cfg["forecast"]["test_first"])
    lines = ["# S7 — Mức chung của tuần đặt thế nào thì kết quả đổi ra sao", "",
             "Giảm độ lệch Poisson, KTC 95% khối 8. Test là lần xem thêm, chỉ mô tả.", "",
             "| h | Giai đoạn | So sánh | Tổng thật | Hệ số đã chín | Để nguyên |", "|---|---|---|---|---|---|"]  # fmt: skip
    for h in cfg["forecast"]["horizons"][::-1]:
        d = table(h).drop_nulls("trộn")
        w, c = d["T"].to_numpy(), d["count"].to_numpy().astype(float)
        guess = {"giữ nguyên": d["n28"].to_numpy() * h / 28 + 0.1} | {
            m: d[m].to_numpy() for m in ("trộn", *NAMES)
        }
        ways = [
            lambda v: scaled(w, c, v),
            lambda v, h=h: matured(w, c, v, h),
            lambda v: v,
        ]
        e = [{m: intensity.deviance(c, f(v)) for m, v in guess.items()} for f in ways]
        ok = ~np.isnan(e[1]["trộn"])
        parts = {
            "train": w + h * DAY <= dev,
            "validation": (w >= dev) & (w + h * DAY <= val),
            "test": w >= first,
        }
        for part, z in parts.items():
            z = z & ok
            for a, b in (("V3", "trộn"), ("C336", "trộn"), ("V3", "giữ nguyên"), ("V3", "C336")):
                cells = []
                for k in e:
                    f = lambda i, x=k[a][z], y=k[b][z]: 1 - x[i].sum() / y[i].sum()  # noqa: E731
                    lo, hi = score.interval(f, w[z], 8, 1000, 0)
                    cells.append(f"{f(slice(None)):+.1%} ({lo:+.1%} đến {hi:+.1%})")
                lines.append(f"| {h} | {part} | {a} so với {b} | " + " | ".join(cells) + " |")
    open("reports/tables/s7_level.md", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines[4:]))


if __name__ == "__main__":
    main()
