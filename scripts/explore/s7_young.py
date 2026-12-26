"""Thăm dò: narrative dưới 32 tuần tuổi sắp ở trên hay dưới mức bình thường? Mọi đối thủ đều được biết tuổi và cỡ."""

import warnings

import numpy as np
import polars as pl
from sklearn.linear_model import LogisticRegression

from narrativecast.config import load_config
from narrativecast.forecast import panel
from narrativecast.narratives.space import DAY

warnings.filterwarnings("ignore")
d = pl.read_parquet("data/interim/s7/targets_val.parquet").filter(pl.col("m").is_not_nan())
K, g = ["split", "T", "narrative"], ["split", "T"]
w = d.filter(pl.col("model") == "trộn")
for name, k in (("không ngữ nghĩa", "sys"), ("giữ nguyên", "keep")):
    w = w.join(d.filter(pl.col("model") == name).select(*K, pl.col("m").alias(k)), on=K)
born = pl.read_parquet(panel.file_of(load_config(), "val", "alive")).select("T", "narrative", "born")
w = w.rename({"m": "mix"}).drop_nulls("cb").join(born, on=["T", "narrative"]).sort(K)
w = w.with_columns(na=4 * pl.col("ema32_a"), nb=4 * pl.col("ema32_b"), age=(pl.col("T") - pl.col("born")) / DAY)
rel = lambda a, b: ((pl.col(a) + 0.5) / (pl.col(b) + 0.5)).log() - (pl.col(a).sum().over(g) / pl.col(b).sum().over(g)).log()  # noqa: E731
w = w.with_columns(real=rel("cb", "nb"), s_sys=rel("sys", "na"), s_mix=rel("mix", "na"), s_keep=rel("keep", "na"))
w = w.filter((pl.col("na") >= 2) & (pl.col("nb") >= 2))
start, rng = w.filter("val")["T"].min(), np.random.default_rng(0)
for lo, hi in ((0, 224), (0, 84), (84, 224)):
    p = w.filter((pl.col("age") >= lo) & (pl.col("age") < hi))
    tr, te = p.filter(pl.col("T") + 28 * DAY <= start), p.filter("val")
    y0, y = (tr["real"] > 0).to_numpy(), (te["real"] > 0).to_numpy()
    loss, prob = {"hằng số tốt nhất": (y - y.mean()) ** 2}, {}
    for k, c in {"tuổi + cỡ": None, "hệ thống": "s_sys", "trộn": "s_mix", "giữ nguyên": "s_keep"}.items():
        def f(x):
            z = [np.log(x["na"].to_numpy()), np.log1p(x["age"].to_numpy())]
            return np.c_[tuple(z + ([x[c].to_numpy()] if c else []))]
        prob[k] = LogisticRegression(max_iter=500).fit(f(tr), y0).predict_proba(f(te))[:, 1]
        loss[k] = (y - prob[k]) ** 2
    print(f"\n== tuổi {lo}–{hi} ngày: train {len(tr)}, validation {len(te)} hàng, {te['narrative'].n_unique()} narrative, trên mức {y.mean():.0%}")
    for b in ("hằng số tốt nhất", "tuổi + cỡ", "trộn", "giữ nguyên"):
        line = f"  so với {b:17s}{1 - loss['hệ thống'].sum() / loss[b].sum():+.1%}"
        for unit in ("T", "narrative"):
            code = np.unique(te[unit].to_numpy(), return_inverse=True)[1]
            n = code.max() + 1
            draw = rng.integers(0, n, (1000, n))
            a0, b0 = (np.bincount(code, loss[k], n) for k in ("hệ thống", b))
            boot = 1 - a0[draw].sum(1) / b0[draw].sum(1)
            line += f" | {unit} {np.quantile(boot, .025):+.1%} đến {np.quantile(boot, .975):+.1%}"
        print(line)
