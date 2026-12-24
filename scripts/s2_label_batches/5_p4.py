"""Bản ghi: đúng đoạn mã đã rút đợt p4. Không chạy lại được trên tập ứng viên hiện tại, vì khung
mẫu là ứng viên và điểm lọc của ngày đó (điểm cũ: data/interim/topic_scores_m0, _v1). Xem README.md."""
# ruff: noqa
import polars as pl
from pathlib import Path
from narrativecast.data.labeling import write_batches
F=Path("data/interim/s2_labels"); n=2000
fs=[f for f in sorted(Path("data/interim/candidates").glob("*.parquet")) if "2025-07"<=f.stem<="2025-12"]
s=pl.concat([pl.read_parquet(Path("data/interim/topic_scores")/f.name).select("id","topic_score") for f in fs]).with_columns(st=(pl.col("topic_score")>-3).cast(pl.Int8)+(pl.col("topic_score")>2).cast(pl.Int8))
pick=[]
for st,fr in((0,.3),(1,.3),(2,.4)):
    x=s.filter(pl.col("st")==st); q=int(n*fr); pick.append(x.sample(q,seed=61).with_columns(weight=pl.lit(len(x)/q)))
pick=pl.concat(pick); write_batches(pl.scan_parquet(fs).filter(pl.col("id").is_in(pick["id"].implode())).collect().join(pick,on="id"),F/"p4",50,61); print(len(s),len(pick))
