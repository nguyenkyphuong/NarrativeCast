"""Đã đọc đủ để chấm chưa (luật §6.7)? Chỉ in số lô và n (tác giả TRƯỚC T), không tính c, hướng hay sai số."""

import sys
from collections import Counter

import numpy as np
import polars as pl
import s7_read_open as ro
from s7_arbiter import POOL, folder, tables
from s7_arbiter_report import KEY

stage = sys.argv[1] if len(sys.argv) > 1 else "test"
rows, alive = tables(stage)
rows = rows.filter(pl.col("t") < pl.col("T"))
pairs, seen = ro.reading(folder(stage), *POOL)
main = rows.filter(pl.col("narrative") >= 0).group_by(KEY).agg(m=pl.col("author").n_unique())
got = rows.select("T", "post_id", "author").join(pairs, on="post_id")
got = got.group_by(KEY).agg(n=pl.col("author").n_unique())
d = alive.select(KEY).join(main, on=KEY).filter(pl.col("m") >= 3).join(got, on=KEY, how="left").fill_null(0)
n = d["n"].to_numpy()
print(dict(Counter(f.name.split("__")[0] for f in ro.files(folder(stage), POOL))),
      f"| {len(seen)} bài | hàng {len(n)}, n trung vị {np.median(n):.0f}, trung bình {n.mean():.1f}, từ 3 trở lên {(n >= 3).sum()}")
