"""Thăm dò trên train (25/12/2026), chưa phải kết quả của đồ án; xem docs/external/s7_research/."""

import polars as pl

from narrativecast.config import load_config
from narrativecast.forecast import final, intensity, panel

cfg = load_config()
p = panel.file_of(cfg, "train", "panel") if False else "data/processed/forecast/panel_train.parquet"
pan = pl.read_parquet(p)
alive = pl.read_parquet("data/processed/forecast/alive_train.parquet")
unit = 1 if pan["t"].max() < 1e11 else 1000
now = pan.filter((pl.col("t") < pl.col("T")) & pl.col("narrative").is_not_null())
n28 = (
    now.filter(pl.col("t") >= pl.col("T") - 28 * 86400 * unit)
    .group_by("T", "narrative")
    .agg(n=pl.col("author").n_unique())
)
first = now.group_by("T", "narrative").agg(f=pl.col("t").min())
T0 = pl.read_parquet("data/processed/forecast/intensity_train.parquet")["T"].min()
for against in ("", intensity.CONTROL):
    d = final.excess(cfg, "train", 28, "V3", T0, against)
    d = (
        d.join(alive, on=["T", "narrative"], how="left")
        .join(n28, on=["T", "narrative"], how="left")
        .join(first, on=["T", "narrative"], how="left")
        .with_columns(pl.col("n").fill_null(0), age=(pl.col("T") - pl.col("born")) / 86400 / unit)
    )
    print("so với", against or "T+X", len(d), d["age"].null_count())
    cuts = {
        "tuổi kho <28 ngày": pl.col("age") < 28,
        "28-84": pl.col("age").is_between(28, 84, closed="left"),
        "84-182": pl.col("age").is_between(84, 182, closed="left"),
        ">=182": pl.col("age") >= 182,
        "0-2 tác giả/28 ngày": pl.col("n") <= 2,
        "3-9": pl.col("n").is_between(3, 9),
        ">=10": pl.col("n") >= 10,
    }
    for k, c in cuts.items():
        e = d.filter(c)
        if len(e) < 50:
            print(k, len(e))
            continue
        r = [final.reduction(cfg, e, b) for b in (4, 8)]
        print(
            f"{k:24s} n={len(e):5d} độ lệch={e['a'].sum():8.0f} giảm {r[0][0]:+.3f} khối4 {r[0][1]:+.3f}..{r[0][2]:+.3f} khối8 {r[1][1]:+.3f}..{r[1][2]:+.3f}"
        )
