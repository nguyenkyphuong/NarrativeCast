"""Thử E1, E2 trên train (docs/09_forecast.md §8). Chạy: s6b_early.py <h> [every]"""
import os
import sys

import numpy as np
import polars as pl
from sklearn.metrics import average_precision_score as ap

from narrativecast.config import load_config
from narrativecast.direction import early, model, run, table
from narrativecast.forecast import panel, score

h, every = int(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 4
cfg = load_config()
x, views = run.inputs(cfg, "train")
limit = cfg["data"]["dev_end_epoch"]
more = early.build(views, early.topic_posts(cfg, limit))
d = x.join(table.target(views, h, limit), on=table.KEY, how="left").join(more, on=table.KEY).sort(table.KEY)
assert len(d) == len(x) and d.select(early.EARLY + early.WIDE).to_numpy().dtype == float
w = model.Weeks(d, h)
total = model.level(w)
label = model.direction(np.nan_to_num(w.c), w.n, np.nan_to_num(w.ahead / w.now)[w.code])
base_cols = model.PLAIN + model.SEMANTIC


def parts_with(extra):
    keep = model.SEMANTIC
    model.SEMANTIC = keep + extra
    try:
        return model.shares(w, cfg["seed"], every)
    finally:
        model.SEMANTIC = keep


def forecast(parts, names, cols):
    m = np.maximum(model.pooled(w, parts, names) * total[w.code], 1e-3)
    r = model.dispersion(w, m)
    raw = model.implied(w, m, r, total, model.ALPHA)
    return m, r, {k: (raw + model.learned(w, raw, label, c, every)) / 2 for k, c in cols.items()}


sets = {"E1": early.EARLY, "E2": early.WIDE, "E1+E2": early.EARLY + early.WIDE}
base = parts_with([])
names = model.MEMBERS["đủ"]
m0, r0, got = forecast(base, names, {"khóa": base_cols} | {f"{k} đầu học": base_cols + v for k, v in sets.items()})
P, C = dict(got), {"khóa": (m0, r0)}
for k, v in sets.items():
    p = base | {"new": parts_with(v)["resid_s"]}
    m, r, g = forecast(p, names + ["new"], {f"{k} chia": base_cols, f"{k} cả hai": base_cols + v})
    P |= g
    C[f"{k} chia"] = (m, r)
z = ~np.isnan(np.stack(list(P.values()))).any((0, 2)) & ~np.isnan(w.c)
e = {k: run.rps(p, label) for k, p in P.items()}
print(f"h={h} hàng={z.sum()}")
for k in P:
    f = lambda i, a=e[k][z], b=e["khóa"][z]: 1 - a[i].sum() / b[i].sum()
    lo, hi = score.interval(f, w.T[z], 8, 500, 0)
    print(f"  hướng {k:14s} {f(slice(None)):+.2%} ({lo:+.2%} đến {hi:+.2%}) AP tăng {ap(label[z] == 2, P[k][z][:, 2]):.3f} giảm {ap(label[z] == 0, P[k][z][:, 0]):.3f}")
q = np.all([~np.isnan(r) for _, r in C.values()], 0) & ~np.isnan(w.c)
s = {k: run.crps(m[q], r[q], w.c[q]) for k, (m, r) in C.items()}
for k in s:
    f = lambda i, a=s[k], b=s["khóa"]: 1 - a[i].sum() / b[i].sum()
    lo, hi = score.interval(f, w.T[q], 8, 500, 0)
    print(f"  số người {k:11s} {f(slice(None)):+.2%} ({lo:+.2%} đến {hi:+.2%})")
