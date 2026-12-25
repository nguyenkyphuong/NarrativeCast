"""Thăm dò trên train (25/12/2026), chưa phải kết quả của đồ án; xem docs/external/s7_research/."""

import numpy as np
import polars as pl

from narrativecast.config import load_config
from narrativecast.forecast import final, score

cfg = load_config()
P = "data/processed/forecast/"
rng = np.random.default_rng(0)
I = pl.read_parquet(P + "intensity_train.parquet")
y = pl.read_parquet(P + "y_train.parquet")
s = pl.read_parquet(P + "s_learn_train.parquet")
pl_ = pl.read_parquet(P + "s_plain_train.parquet")
print(I["model"].unique().to_list())
print(s["method"].unique().to_list(), pl_["method"].unique().to_list())
print(y["winners"].dtype, y["winners"].head(2).to_list())
T0 = I["T"].min()
W = 86400 * 7
import sys

h = int(sys.argv[1])
rng = np.random.default_rng(int(sys.argv[2]))


def sims(h, m, B=2000):
    d = (
        final.excess(cfg, "train", h, "V3", T0)
        .select("T", "narrative", "count")
        .join(
            I.filter((pl.col("h") == h) & (pl.col("model") == m)).select("T", "narrative", "m"),
            on=["T", "narrative"],
        )
        .sort("T")
    )
    out = []
    for (T,), g in d.group_by("T", maintain_order=True):
        past = d.filter(pl.col("T") <= T - h * 86400)  # chỉ kỳ đã chín
        if past["T"].n_unique() < 12:
            continue
        mu, c = past["m"].to_numpy(), past["count"].to_numpy()
        a = max(1e-3, ((c - mu) ** 2 - mu).sum() / (mu**2).sum())  # phương sai NB: mu+a mu²
        lam = np.maximum(g["m"].to_numpy(), 1e-3)
        x = rng.poisson(lam * rng.gamma(1 / a, a, (B, len(lam))))
        top = -np.sort(-x, axis=1)[:, 4]
        out.append(
            g.select("T", "narrative").with_columns(
                p=pl.Series(((x >= 5) & (x >= top[:, None])).mean(0)), mm=pl.Series(lam)
            )
        )
    return pl.concat(out)


M = ["TX boosting", "TX poisson", "C336", "V3"]
k = ["T", "narrative"]
d = y.filter(pl.col("h") == h).select(*k, "y", "strict")
for m in M:
    d = d.join(sims(h, m).select(*k, pl.col("p").alias("sim " + m)), on=k)
b = (
    pl.concat([s, pl_.select(s.columns)])
    .filter(
        (pl.col("h") == h)
        & pl.col("method").is_in(["logistic T", "logistic TX", "Quay về trung bình"])
    )
    .pivot("method", index=k, values="s")
)
d = d.join(b, on=k).sort(k)
w = d["T"].to_numpy()
A = {c: d[c].to_numpy() for c in d.columns}
pairs = [
    ("sim TX boosting", "logistic T"),
    ("sim TX boosting", "logistic TX"),
    ("sim TX boosting", "Quay về trung bình"),
    ("sim TX poisson", "logistic T"),
    ("sim C336", "sim TX boosting"),
    ("sim V3", "sim TX boosting"),
    ("sim V3", "sim C336"),
    ("sim V3", "logistic T"),
]
print("h", h, "seed", sys.argv[2], len(d), "dương", d["y"].sum())
for lab in ("y", "strict"):
    for a, c in pairs:
        f = lambda i: score.ap(A[lab][i], A[a][i]) - score.ap(A[lab][i], A[c][i])
        r = [score.interval(f, w, bl, 1000, cfg["seed"]) for bl in (4, 8)]
        print(
            f"{lab:6s} {a:16s} trừ {c:20s} {f(slice(None)):+.3f}  khối4 {r[0][0]:+.3f}..{r[0][1]:+.3f}  khối8 {r[1][0]:+.3f}..{r[1][1]:+.3f}"
        )
u = np.unique(w)
mid = u[len(u) // 2]
for n, z in (("nửa đầu", w < mid), ("nửa sau", w >= mid)):
    print(
        n,
        int(A["y"][z].sum()),
        {
            c: round(float(score.ap(A["y"][z], A[c][z])), 3)
            for c in ("logistic T", "logistic TX", "sim TX boosting", "sim C336", "sim V3")
        },
    )
