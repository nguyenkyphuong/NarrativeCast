"""Khi hệ thống nói tăng/giảm thì đúng bao nhiêu lần → reports/tables/s6b_calls.md

Mô tả, nghĩ ra sau khi validation đã mở. Mỗi mô hình được nói đúng cùng một số lần (bằng số ca
tăng/giảm thật của giai đoạn), chọn các ca nó tin nhất, để so công bằng. α = 0,2.
"""

import sys

import numpy as np
import polars as pl

from narrativecast.config import load_config
from narrativecast.forecast import score
from narrativecast.narratives.space import DAY, epoch

cfg = load_config()
V, STAGES = ("_v2", sys.argv[2:]) if "v2" in sys.argv[1:2] else ("", ["train", "val"])
dev = cfg["data"]["dev_end_epoch"]
WHO = ["đủ", "không ngữ nghĩa", "trộn + đặc trưng", "trộn", "giữ nguyên"]
out = [
    "| Giai đoạn | h | Nói | Mô hình | Số lần nói | Đúng rõ | Ngược hẳn | Tỉ lệ nền | Hơn trộn + đặc trưng (KTC khối 8) |",
    "|---|---|---|---|---|---|---|---|---|",
]
arg = [
    "",
    "Chỉ nói khi lớp đó có xác suất cao nhất:",
    "",
    "| Giai đoạn | h | Mô hình | Nói tăng: đúng/số lần | Nói giảm: đúng/số lần |",
    "|---|---|---|---|---|",
]
for part in STAGES:
    d = pl.read_parquet(f"data/processed/direction/forecast{V}_{part}.parquet").filter(
        (pl.col("alpha") == 0.2) & (pl.col("label") >= 0)
    )
    d = d.filter(
        pl.col("T") + pl.col("h") * DAY <= dev
        if part == "train"
        else pl.col("T") >= (dev if part == "val" else epoch(cfg["forecast"]["test_first"]))
    )
    for h in (28, 14, 7):
        g = {
            k[0]: v.sort("T", "narrative") for k, v in d.filter(pl.col("h") == h).group_by("model")
        }
        P = {k: v.select("p0", "p1", "p2").to_numpy() for k, v in g.items()}
        z = ~np.isnan(np.stack(list(P.values()))).any((0, 2))
        y, w = g["đủ"]["label"].to_numpy()[z], g["đủ"]["T"].to_numpy()[z]
        for side, word in ((2, "tăng"), (0, "giảm")):
            k = int((y == side).sum())
            pick = {}
            for m in WHO:
                pick[m] = np.zeros(len(y), bool)
                pick[m][np.argsort(-P[m][z][:, side], kind="stable")[:k]] = True
            for m in WHO:
                b, r = pick["trộn + đặc trưng"], pick[m]
                f = lambda i, r=r, b=b: (y[i][r[i]] == side).mean() - (y[i][b[i]] == side).mean()
                lo, hi = score.interval(f, w, 8, 1000, 0)
                gain = (
                    ""
                    if m == "trộn + đặc trưng"
                    else f"{100 * f(slice(None)):+.0f} điểm ({100 * lo:+.0f} đến {100 * hi:+.0f})"
                )
                out.append(
                    f"| {part} | {h} | {word} | {m} | {k} | {(y[r] == side).mean():.0%} | {(y[r] == 2 - side).mean():.0%} | {(y == side).mean():.0%} | {gain} |"
                )
        for m in WHO:
            a = P[m][z].argmax(1)
            arg.append(
                f"| {part} | {h} | {m} | "
                + " | ".join(f"{((a == s) & (y == s)).sum()}/{(a == s).sum()}" for s in (2, 0))
                + " |"
            )
text = (
    "# S6b — Khi hệ thống nói tăng hoặc giảm\n\n"
    + __doc__.split("\n\n")[1]
    + "\n"
    + "\n".join(out + arg)
    + "\n"
)
open(f"reports/tables/s6b_calls{V}.md", "w").write(text)
print(text)
