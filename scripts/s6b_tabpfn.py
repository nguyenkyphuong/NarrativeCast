"""E3: TabPFN làm đầu học hướng (docs/09_forecast.md §8), chỉ train."""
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

import os
os.environ.setdefault("TABPFN_DISABLE_TELEMETRY", "1")
from tabpfn import TabPFNClassifier
from tabpfn.constants import ModelVersion

make = lambda: TabPFNClassifier.create_default_for_version(ModelVersion.V2, device="mps", n_estimators=4, random_state=cfg["seed"])
P["TabPFN riêng"] = rolling(np.column_stack([small, w.x.select(base_cols).to_numpy()]), make, 8)
P["TabPFN thay"] = (raw + P["TabPFN riêng"]) / 2
P["TabPFN thêm"] = (2 * P["khóa"] + P["TabPFN riêng"]) / 3
z = ~np.isnan(np.stack(list(P.values()))).any((0, 2)) & ~np.isnan(w.c)
print(f"h={h} hàng={z.sum()}")
for a in ("TabPFN riêng", "TabPFN thay", "TabPFN thêm"):
    show(a, "khóa", z)
hits(P, z)
