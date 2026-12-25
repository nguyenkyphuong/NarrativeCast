"""Nhãn hướng nhiễu tới đâu? Chia đôi tác giả của cùng bộ gán chính (validation, h = 28).

→ reports/tables/s7_noise.md. Không đụng test.
"""

import sys

import numpy as np
import polars as pl
from sklearn.metrics import cohen_kappa_score

sys.path.insert(0, "scripts")
from s7_arbiter_report import KEY, counts, measure, rho

from narrativecast.config import load_config
from narrativecast.forecast import panel
from narrativecast.narratives.space import DAY, epoch

cfg = load_config()
rows, alive = panel.load(cfg, "val")
keep = (pl.col("T") >= cfg["data"]["dev_end_epoch"]) & (
    pl.col("T") + 28 * DAY <= epoch(cfg["forecast"]["val_end"])
)
rows, alive = rows.filter(keep & (pl.col("narrative") >= 0)), alive.filter(keep)
rows = rows.select(*KEY, "author", "t")
n, _, label = measure(counts(rows, alive))
people, code = np.unique(rows["author"].to_numpy(), return_inverse=True)
rng, out = np.random.default_rng(0), {3: [], 10: []}
for _ in range(20):
    side = rng.random(len(people))[code] < 0.5
    a, b = (measure(counts(rows.filter(pl.Series(s)), alive)) for s in (side, ~side))
    for least, got in out.items():
        z = n >= least
        got.append([cohen_kappa_score(a[2][z], b[2][z]), rho(a[1][z], b[1][z])])
lines = ["# S7 — Nhãn hướng nhiễu tới đâu (validation, bộ gán chính, h = 28)", "",
         "Chia ngẫu nhiên tác giả làm hai nửa, 20 lần, rồi so hướng đo từ hai nửa.", "",
         "| Hàng | κ nhãn hai nửa | Spearman Δ hai nửa |", "|---|---|---|"]  # fmt: skip
for least, got in out.items():
    k, r = np.mean(got, 0)
    lines.append(f"| n ≥ {least} ({(n >= least).sum()}) | {k:.2f} | {r:.2f} |")
open("reports/tables/s7_noise.md", "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
