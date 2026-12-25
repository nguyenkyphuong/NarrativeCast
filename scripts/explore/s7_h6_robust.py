"""H6: độ bền, thăm dò sau khi mở (docs/s6b_log.md)."""

import numpy as np
import polars as pl

from narrativecast.config import load_config
from narrativecast.forecast import final, panel
from narrativecast.narratives.space import DAY, epoch

cfg = load_config()
st = epoch(cfg["forecast"]["test_first"])
al = pl.read_parquet(panel.file_of(cfg, "test", "alive"))
for against in ("C336", ""):
    for h in (28, 14, 7):
        d = (
            final.excess(cfg, "test", h, "V3", st, against)
            .join(al, on=["T", "narrative"])
            .filter((pl.col("T") - pl.col("born")) / DAY < 28)
        )
        g = (
            d.group_by("narrative")
            .agg((pl.col("a") - pl.col("b")).sum().alias("g"))
            .sort("g", descending=True)
        )
        ids = g["narrative"].to_list()
        red = lambda e: 1 - e["b"].sum() / e["a"].sum()
        print(
            "so với",
            against or "T+X",
            "h",
            h,
            "hàng",
            len(d),
            "narrative",
            len(ids),
            f"giảm {red(d):+.3f}",
            "được lợi",
            (g["g"] > 0).mean().__round__(2),
            "bỏ 5 lợi nhất %+.3f" % red(d.filter(~pl.col("narrative").is_in(ids[:5]))),
            "bỏ 5 thiệt nhất %+.3f" % red(d.filter(~pl.col("narrative").is_in(ids[-5:]))),
            "bỏ cả hai %+.3f" % red(d.filter(~pl.col("narrative").is_in(ids[:5] + ids[-5:]))),
        )
        t = d["T"].to_numpy()
        mid = np.median(np.unique(t))
        print(
            "   nửa đầu %+.3f nửa sau %+.3f"
            % (red(d.filter(pl.col("T") < mid)), red(d.filter(pl.col("T") >= mid)))
        )
sc = (
    pl.read_parquet("data/processed/forecast/scored_test.parquet")
    .filter(pl.col("h") == 28)
    .join(al, on=["T", "narrative"])
)
e = sc.filter((pl.col("T") - pl.col("born")) / DAY < 28)
k = "method" if "method" in e.columns else "name"
print(
    "ứng viên trẻ:",
    e.filter(pl.col(k) == "logistic T")["y"].sum(),
    "dương /",
    len(e.filter(pl.col(k) == "logistic T")),
)
rng = np.random.default_rng(0)
for against in ("C336", ""):
    for h in (28, 14, 7):
        d = (
            final.excess(cfg, "test", h, "V3", st, against)
            .join(al, on=["T", "narrative"])
            .filter((pl.col("T") - pl.col("born")) / DAY < 28)
        )
        g = d.group_by("narrative").agg(pl.col("a").sum(), pl.col("b").sum())
        a, b = g["a"].to_numpy(), g["b"].to_numpy()
        w = rng.multinomial(len(a), np.full(len(a), 1 / len(a)), size=10000)
        r = 1 - (w @ b) / (w @ a)
        print(
            "BOOT theo narrative",
            against or "T+X",
            h,
            "%+.3f..%+.3f" % tuple(np.quantile(r, [0.025, 0.975])),
        )
