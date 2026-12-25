"""H6 chấm bằng bộ gán thứ hai (docs/s6b_log.md). Dùng: s7_h6_second.py [main = thử mã bằng nhãn chính]"""

import sys
from pathlib import Path

import numpy as np
import polars as pl
from scipy.stats import spearmanr

from narrativecast.config import load_config
from narrativecast.forecast import intensity, labels, panel, score
from narrativecast.forecast.second_opinion import attach
from narrativecast.narratives.space import DAY, epoch

cfg, K, OUT = load_config(), ["T", "narrative"], Path("data/interim/s6b")
rows, alive = panel.load(cfg, "test")
rows = rows.filter(
    (pl.col("T") >= epoch(cfg["forecast"]["test_first"])) & (pl.col("t") >= pl.col("T"))
)
alive = alive.with_columns(age=(pl.col("T") - pl.col("born")) / DAY)
if sys.argv[1:] == ["main"]:
    rows = rows.with_columns(second=pl.col("narrative"))
else:
    cache = OUT / "second_panel.parquet"
    if not cache.exists():
        rows.pipe(lambda d: attach(cfg, d)).write_parquet(cache)
    rows = pl.read_parquet(cache)
    a, b = rows["narrative"].to_numpy(), rows["second"].to_numpy()
    print(
        f"gán: chính {(a >= 0).mean():.3f}, thứ hai {(b >= 0).mean():.3f}; cùng narrative khi cả hai gán {(a == b)[(a >= 0) & (b >= 0)].mean():.3f}"
    )
lam = pl.concat(
    [
        pl.read_parquet(OUT / "mechanism.parquet"),
        pl.read_parquet(panel.file_of(cfg, "test", "intensity")).select(*K, "m", "model", "h"),
    ]
)
for h in (28, 14, 7):
    times = labels.origins_with_labels(sorted(rows["T"].unique()), h, panel.limit_of(cfg, "test"))
    n = rows.filter((pl.col("t") < pl.col("T") + h * DAY) & (pl.col("second") >= 0))
    n = n.group_by("T", narrative="second").agg(count=pl.col("author").n_unique())
    d = alive.filter(pl.col("T").is_in(times) & (pl.col("age") < 28)).select(K)
    d = d.join(lam.filter(pl.col("h") == h).pivot("model", index=K, values="m"), on=K)
    d = d.join(n, on=K, how="left").with_columns(pl.col("count").fill_null(0)).sort(K)
    w, c = d["T"].to_numpy(), d["count"].to_numpy().astype(float)
    print(
        f"== h={h}: {len(d)} hàng, {d['narrative'].n_unique()} narrative, TB {c.mean():.2f} tác giả"
    )

    def cut(i, a, b):
        def loss(m):
            p = d[m].to_numpy()[i]
            return intensity.deviance(c[i], p * c[i].sum() / p.sum()).sum()

        return 1 - loss(a) / loss(b)

    for a, b in (("V3", "C336"), ("M1", "C336"), ("M1", "M2")):
        r = [score.interval(lambda i, a=a, b=b: cut(i, a, b), w, k, 1000, 0) for k in (4, 8)]
        print(
            f"  {a} so với {b}: {cut(np.arange(len(d)), a, b):+.3f}  "
            + "  ".join(f"{x:+.3f}..{y:+.3f}" for x, y in r)
        )
    for m in ("C336", "M2", "M1", "V3"):
        s = [
            spearmanr(c[w == T], d[m].to_numpy()[w == T])[0]
            for T in np.unique(w)
            if len(set(c[w == T])) > 1
        ]
        print(f"  Spearman trong tuần {m}: {np.nanmean(s):.3f}")
