"""Đọc ba case: câu mệnh đề, số tác giả mỗi tuần, thread lớn trước và sau T (chỉ để đọc; không in tên người dùng)."""

import json
from pathlib import Path

import numpy as np
import polars as pl

from narrativecast.config import load_config
from narrativecast.forecast import panel
from narrativecast.forecast.extra import registry
from narrativecast.narratives.space import DAY

cfg = load_config()
cases = json.load(open("data/interim/s6b/cases.json"))
p = panel.load(cfg, "test")[0]
reg = registry(cfg, True)
posts = pl.scan_parquet(sorted(Path("data/interim/clean").glob("202[56]-*.parquet")))
for name, (T, k) in cases.items():
    d = p.filter((pl.col("T") == T) & (pl.col("narrative") == k))
    week = ((d["t"] - T) // (7 * DAY)).alias("tuần")
    print(f"\n#### {name} | {np.datetime64(T, 's').astype('datetime64[D]')} | {k}: {reg.claims[k]}")
    g = d.with_columns(week).group_by("tuần").agg(pl.col("author").n_unique()).sort("tuần")
    print("tác giả theo tuần (0 = tuần đầu sau T):", dict(g.iter_rows()))
    for side, part in {"trước": d.filter(pl.col("t") < T), "sau": d.filter(pl.col("t") >= T)}.items():
        top = part.group_by("root").agg(n=pl.col("author").n_unique(), t=pl.col("t").min()).sort("n", descending=True).head(5)
        title = posts.filter(pl.col("id").is_in(top["root"].implode())).select(root="id", title="title").collect()
        for r in top.join(title, on="root", how="left").sort("n", descending=True).iter_rows(named=True):
            print(f"  {side}: {r['n']} người, {np.datetime64(r['t'], 's').astype('datetime64[D]')}, {(r['title'] or '(không có tiêu đề)')[:110]}")
    late = d.filter(pl.col("t") >= T).sample(min(4, d.filter(pl.col("t") >= T).height), seed=0)["post_id"]
    for t in posts.filter(pl.col("id").is_in(late.implode())).select("text").collect()["text"]:
        print("   ví dụ:", (t or "")[:220].replace("\n", " "))
