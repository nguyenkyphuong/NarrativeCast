"""Kiểm M2 có phải đối thủ hình nộm, và bootstrap theo narrative (thăm dò)."""

import numpy as np
import polars as pl
from scipy.stats import spearmanr

from narrativecast.config import load_config
from narrativecast.forecast import intensity, panel
from narrativecast.narratives.space import DAY

cfg, K, OUT = load_config(), ["T", "narrative"], "data/interim/s6b/"
sem = pl.read_parquet(panel.file_of(cfg, "test", "sem")).join(
    pl.read_parquet(OUT + "lexical.parquet"), on=K
)
sem = sem.join(pl.read_parquet(panel.file_of(cfg, "test", "alive")), on=K)
sem = sem.with_columns(age=(pl.col("T") - pl.col("born")) / DAY)
old = sem.filter(pl.col("age") >= 364)  # narrative già: đếm cứng là lịch sử thật để đối chiếu
print(
    "narrative già",
    len(old),
    "Spearman với đếm cứng: embedding %.2f, khớp từ %.2f"
    % (spearmanr(old["retro"], old["hard_long"])[0], spearmanr(old["lex"], old["hard_long"])[0]),
)
rng = np.random.default_rng(0)
lam = pl.concat(
    [
        pl.read_parquet(OUT + "mechanism.parquet"),
        pl.read_parquet(panel.file_of(cfg, "test", "intensity")).select(
            "T", "narrative", "m", "model", "h"
        ),
    ]
)
for h in (28, 14, 7):
    d = (
        lam.filter(pl.col("h") == h)
        .pivot("model", index=K, values="m")
        .join(pl.read_parquet(OUT + f"outcomes_{h}.parquet"), on=K)
    )
    d = d.join(
        sem.select(
            *K,
            "age",
            "retro",
            "lex",
            "level"
            if "level" in sem.columns
            else "age_right"
            if "age_right" in sem.columns
            else "hard_long",
        ),
        on=K,
    ).filter(pl.col("age") < 28)
    c = d["count"].to_numpy()
    print(
        f"h={h} mới sinh, Spearman với số tác giả tương lai: embedding {spearmanr(d['retro'], c)[0]:.2f}, khớp từ {spearmanr(d['lex'], c)[0]:.2f}"
    )
    e = (
        d.select("narrative")
        .with_columns(
            **{
                m: pl.Series(intensity.deviance(c, d[m].to_numpy()))
                for m in ("C336", "V3", "M1", "M2")
            }
        )
        .group_by("narrative")
        .sum()
        .sort("narrative")
    )
    w = rng.multinomial(len(e), np.full(len(e), 1 / len(e)), size=10000)
    for a, b in (("V3", "C336"), ("M1", "C336"), ("M1", "M2")):
        r = 1 - (w @ e[a].to_numpy()) / (w @ e[b].to_numpy())
        g = (e[b] - e[a]).to_numpy()
        print(
            f"   {a} so với {b}, {len(e)} narrative: {1 - e[a].sum() / e[b].sum():+.3f} ({np.quantile(r, 0.025):+.3f}..{np.quantile(r, 0.975):+.3f}), được lợi {np.mean(g > 0):.2f}"
        )
