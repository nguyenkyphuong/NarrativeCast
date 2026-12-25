"""Trần nhìn trộm: biết cửa sổ [T+h, T+2h) thì đoán hướng tốt tới đâu (chẩn đoán, chỉ train)."""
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



from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

m, r, P = forecast(parts_with([]), model.MEMBERS["đủ"], {"khóa": base_cols})
raw = model.implied(w, m, r, total, model.ALPHA)
odds = np.log(raw)
small = np.column_stack([odds[:, 0] - odds[:, 1], odds[:, 2] - odds[:, 1], np.log1p(w.n)])


def rolling(X, make, step):
    use, out, fit = ~np.isnan(X).any(1), np.full(raw.shape, np.nan), None
    for j, T in enumerate(w.times):
        a, b = w.ripe(T) & use, (w.code == j) & use
        if (j % step == 0 or fit is None) and a.sum() >= model.SHOWN and len(set(label[a])) == 3:
            fit = make().fit(X[a], label[a])
        if fit is not None and b.any():
            out[b] = fit.predict_proba(X[b])
    return out


def show(a, b, z):
    ea, eb = run.rps(P[a], label)[z], run.rps(P[b], label)[z]
    f = lambda i: 1 - ea[i].sum() / eb[i].sum()
    lo, hi = score.interval(f, w.T[z], 8, 1000, 0)
    print(f"  {a} so với {b}: {f(slice(None)):+.2%} ({lo:+.2%} đến {hi:+.2%})")


def hits(names, z):
    for side, word in ((2, "tăng"), (0, "giảm")):
        k = (label[z] == side).sum()
        print(f"  nói {word} {k} lần, đúng:", {n: f"{(label[z][np.argsort(-P[n][z][:, side])[:k]] == side).mean():.0%}" for n in names})

ids = w.x["narrative"].to_list()
now = np.log((w.n + 0.3) / w.now[w.code])
past = {(t, i): v for t, i, v in zip(w.T.tolist(), ids, w.c.tolist())}
tot = dict(zip(w.times.tolist(), w.ahead.tolist()))
def ahead(k):
    t2 = [t + k * h * 86400 for t in w.T.tolist()]
    return np.log((np.array([past.get((t, i), np.nan) for t, i in zip(t2, ids)]) + 0.3) / np.array([tot.get(t, np.nan) for t in t2])) - now
line = lambda: make_pipeline(StandardScaler(), LogisticRegression(alpha=1, max_iter=500))
a1, a0 = ahead(1), ahead(0)
z0 = np.isfinite(a1)
P["ít cột"] = rolling(small, line, every)
P["biết cửa sổ sau"] = rolling(np.column_stack([small, np.where(z0, a1, np.nan)]), line, every)
P["biết đáp án (kiểm phép đo)"] = rolling(np.column_stack([small, np.where(z0, a0, np.nan)]), line, every)
z = z0 & ~np.isnan(np.stack(list(P.values()))).any((0, 2)) & ~np.isnan(w.c)
print(f"h={h} hàng={z.sum()} tuần={len(set(w.T[z]))}")
show("khóa", "ít cột", z)
show("biết cửa sổ sau", "ít cột", z)
show("biết cửa sổ sau", "khóa", z)
show("biết đáp án (kiểm phép đo)", "khóa", z)
hits(P, z)
