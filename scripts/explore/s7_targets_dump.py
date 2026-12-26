"""Thăm dò (train, validation): lưu dự báo từ nửa tác giả A và số đếm của nửa B, để thử các cách đặt câu hỏi."""

import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import polars as pl

sys.path.insert(0, "scripts")
from s7_halves import H, KEY, views

from narrativecast.config import load_config
from narrativecast.direction import model, table
from narrativecast.forecast import panel


def one(seed):
    cfg = load_config()
    rows, alive = panel.load(cfg, "val")
    people = np.sort(rows["author"].unique().to_numpy())
    half = people[np.random.default_rng(seed).random(len(people)) < 0.5]
    inside, limit = pl.col("author").is_in(half.tolist()), panel.limit_of(cfg, "val")
    a, b = views(rows, alive, inside), views(rows, alive, ~inside)
    d = table.build(a, cfg["forecast"]).with_columns(
        hard_long=(4 * pl.col("ema64")).log1p(), **{c: pl.lit(0.0) for c in model.SEMANTIC})  # fmt: skip
    got = model.run(d.join(table.target(a, H, limit), on=KEY, how="left"), H, seed, every=4)
    o = table.build(b, cfg["forecast"])
    keep = [c for c in o.columns if c.startswith("ema") or c == "n28"]
    o = o.select(*KEY, *[pl.col(c).alias(c + "_b") for c in keep])
    o = o.join(table.target(b, H, limit).select(*KEY, cb="count"), on=KEY)
    ea = d.select(*KEY, *[pl.col(c).alias(c + "_a") for c in keep if c != "n28"])
    out = got.join(o, on=KEY).join(ea, on=KEY).with_columns(split=pl.lit(seed))
    out = out.with_columns(val=pl.col("T") >= cfg["data"]["dev_end_epoch"])
    return out


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as pool:
        out = pl.concat(pool.map(one, range(4)))
    out.write_parquet("data/interim/s7/targets_val.parquet")
    print(out.shape, out.columns, out["model"].unique().to_list())
    print(out.filter(pl.col("model") == "trộn").group_by("val").agg(pl.col("T").n_unique(), pl.len()))
