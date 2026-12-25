"""Giả dược cho E1+E2, đầu học khác loại và trần nhìn trộm (docs/09_forecast.md §8), chỉ train."""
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



from sklearn.ensemble import HistGradientBoostingClassifier

names = model.MEMBERS["đủ"]
extra = early.EARLY + early.WIDE
base = parts_with([])
m, r, P = forecast(base, names, {"khóa": base_cols})
raw = model.implied(w, m, r, total, model.ALPHA)


def both(tag):
    global P
    p = base | {"new": parts_with(extra)["resid_s"]}
    P |= forecast(p, names + ["new"], {tag: base_cols + extra})[2]


both("E1+E2 thật")
true_x, tags = w.x, []
for seed in range(3):  # giả dược: hoán vị cả hàng đặc trưng mới giữa các narrative cùng tuần
    order = np.lexsort((np.random.default_rng(seed).random(len(w.T)), w.T))
    w.x = true_x.with_columns(true_x.select(extra)[order])
    both(f"giả dược {seed}")
    tags.append(f"giả dược {seed}")
w.x = true_x

# Đầu học boosting phân lớp, cùng đầu vào với logistic
odds = np.log(raw)
X = np.column_stack([odds[:, 0] - odds[:, 1], odds[:, 2] - odds[:, 1], np.log1p(w.n), w.x.select(base_cols).to_numpy()])
use, tree, fit = ~np.isnan(X).any(1), np.full(raw.shape, np.nan), None
for j, T in enumerate(w.times):
    a, b = w.ripe(T) & use, (w.code == j) & use
    if (j % every == 0 or fit is None) and a.sum() >= model.SHOWN and len(set(label[a])) == 3:
        fit = HistGradientBoostingClassifier(max_depth=2, max_iter=40, learning_rate=0.05, min_samples_leaf=40, l2_regularization=5, early_stopping=False, random_state=0).fit(X[a], label[a])
    if fit is not None and b.any():
        tree[b] = fit.predict_proba(X[b])
P["boosting thay"] = (raw + tree) / 2
P["boosting thêm"] = (2 * P["khóa"] + tree) / 3

# Trần: nhìn trộm số tác giả của cửa sổ [T+h, T+2h), quy theo tổng tuần đó. Hàng thiếu thì bỏ.
look = {(t, i): c for t, i, c in zip(w.T.tolist(), w.x["narrative"].to_list(), w.c.tolist())}
nxt = np.array([look.get((t + h * 86400, i), np.nan) for t, i in zip(w.T.tolist(), w.x["narrative"].to_list())])
tot = {t: a for t, a in zip(w.times.tolist(), w.ahead.tolist())}
rel = np.log((nxt + 0.3) / np.array([tot.get(t + h * 86400, np.nan) for t in w.T.tolist()])) - np.log((w.n + 0.3) / w.now[w.code])
w.x = w.x.with_columns(peek=pl.Series(rel).fill_nan(0.0).fill_null(0.0))
peek = (raw + model.learned(w, raw, label, [*base_cols, "peek"], every)) / 2
P["NHÌN TRỘM"] = np.where(np.isfinite(rel)[:, None], peek, np.nan)

z = ~np.isnan(np.stack([v for k, v in P.items() if k != "NHÌN TRỘM"])).any((0, 2)) & ~np.isnan(w.c)
e = {k: run.rps(p, label) for k, p in P.items()}
e["giả dược TB"] = np.mean([e[t] for t in tags], 0)


def show(a, b, z=z):
    f = lambda i: 1 - e[a][z][i].sum() / e[b][z][i].sum()
    lo, hi = score.interval(f, w.T[z], 8, 1000, 0)
    print(f"  {a} so với {b}: {f(slice(None)):+.2%} ({lo:+.2%} đến {hi:+.2%})")


print(f"h={h} hàng={z.sum()}")
for a in ("E1+E2 thật", "giả dược TB", "boosting thay", "boosting thêm"):
    show(a, "khóa")
show("E1+E2 thật", "giả dược TB")
y = z & ~np.isnan(P["NHÌN TRỘM"]).any(1)
show("NHÌN TRỘM", "khóa", y)
for side, word in ((2, "tăng"), (0, "giảm")):
    k = (label[y] == side).sum()
    hit = {n: (label[y][np.argsort(-P[n][y][:, side])[:k]] == side).mean() for n in ("khóa", "NHÌN TRỘM")}
    print(f"  nói {word} {k} lần, đúng:", {n: f"{v:.0%}" for n, v in hit.items()})
