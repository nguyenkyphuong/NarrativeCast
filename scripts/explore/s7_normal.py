"""Thăm dò: 28 ngày tới narrative ở trên hay dưới mức bình thường (trung bình mũ 32 tuần)? Chấm bằng nửa tác giả B."""

import sys

import numpy as np
import polars as pl
from scipy.stats import spearmanr
from sklearn.linear_model import LogisticRegression

from narrativecast.config import load_config
from narrativecast.forecast import panel
from narrativecast.narratives.space import DAY

BASE = sys.argv[1] if len(sys.argv) > 1 else "ema32"
d = pl.read_parquet("data/interim/s7/targets_val.parquet").filter(pl.col("m").is_not_nan())
K = ["split", "T", "narrative"]
w = d.filter(pl.col("model") == "trộn")
for name, k in (("không ngữ nghĩa", "sys"), ("giữ nguyên", "keep")):
    w = w.join(d.filter(pl.col("model") == name).select(*K, pl.col("m").alias(k)), on=K)
born = pl.read_parquet(panel.file_of(load_config(), "val", "alive")).select("T", "narrative", "born")
w = w.rename({"m": "mix"}).drop_nulls("cb").join(born, on=["T", "narrative"]).sort(K)
w = w.with_columns(na=4 * pl.col(BASE + "_a"), nb=4 * pl.col(BASE + "_b"), age=(pl.col("T") - pl.col("born")) / DAY)
g = ["split", "T"]
w = w.with_columns(
    real=((pl.col("cb") + 0.5) / (pl.col("nb") + 0.5)).log() - (pl.col("cb").sum().over(g) / pl.col("nb").sum().over(g)).log(),
    **{f"s_{k}": ((pl.col(k) + 0.5) / (pl.col("na") + 0.5)).log() - (pl.col(k).sum().over(g) / pl.col("na").sum().over(g)).log()
       for k in ("sys", "mix", "keep")})  # fmt: skip
w = w.filter((pl.col("na") >= 2) & (pl.col("nb") >= 2))
rng = np.random.default_rng(0)
start = w.filter("val")["T"].min()
for label, part in (("mọi tuổi", w), ("từ 32 tuần tuổi", w.filter(pl.col("age") >= 224))):
    tr, te = part.filter(pl.col("T") + 28 * DAY <= start), part.filter("val")
    y0, y = (tr["real"] > 0).to_numpy(), (te["real"] > 0).to_numpy()
    loss = {"hằng số": (y - y0.mean()) ** 2, "hằng số tốt nhất": (y - y.mean()) ** 2}
    size = lambda x: np.log(x["na"].to_numpy())  # noqa: E731
    fits = {"chỉ cỡ": None, "hệ thống": "s_sys", "trộn": "s_mix", "giữ nguyên": "s_keep"}
    prob = {}
    for k, c in fits.items():
        f = lambda x: np.c_[size(x)] if c is None else np.c_[size(x), x[c], x[c] * size(x)]  # noqa: E731
        prob[k] = LogisticRegression(C=1.0, max_iter=500).fit(f(tr), y0).predict_proba(f(te))[:, 1]
        loss[k] = (y - prob[k]) ** 2
    print(f"\n== {BASE}, {label}: validation {len(te)} hàng (4 lần chia), trên mức: {y.mean():.0%}")
    for unit in ("T", "narrative"):
        code = np.unique(te[unit].to_numpy(), return_inverse=True)[1]
        n = code.max() + 1
        draw = rng.integers(0, n, (1000, n))
        for b in ("hằng số tốt nhất", "chỉ cỡ", "trộn", "giữ nguyên"):
            a0, b0 = (np.bincount(code, loss[k], n) for k in ("hệ thống", b))
            boot = 1 - a0[draw].sum(1) / b0[draw].sum(1)
            print(f"  Brier theo {unit:9s} hệ thống so với {b:17s} {1 - a0.sum() / b0.sum():+.1%} ({np.quantile(boot, .025):+.1%} đến {np.quantile(boot, .975):+.1%})")
    for k in ("sys", "mix", "keep"):
        rows = [spearmanr(x[f"s_{k}"], x["real"])[0] for _, x in te.group_by(g) if len(x) > 9]
        print(f"  Spearman {k}: {np.mean(rows):.2f}", end="")
    q = prob["hệ thống"]
    print("\n  Khi nói chắc:", end="")
    for lo, hi, name in ((0.7, 1.1, "trên ≥70%"), (0.6, 0.7, "trên 60–70%"), (0.3, 0.4, "dưới 60–70%"), (-0.1, 0.3, "dưới ≥70%")):
        z = (q >= lo) & (q < hi)
        print(f"  {name}: {z.sum()} hàng, thật trên mức {y[z].mean() if z.any() else float('nan'):.0%};", end="")
    print()
