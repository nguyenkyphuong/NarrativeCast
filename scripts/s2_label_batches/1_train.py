"""Bản ghi: đúng đoạn mã đã rút đợt train. Không chạy lại được trên tập ứng viên hiện tại, vì khung
mẫu là ứng viên và điểm lọc của ngày đó (điểm cũ: data/interim/topic_scores_m0, _v1). Xem README.md."""
# ruff: noqa
import polars as pl
from pathlib import Path
from narrativecast.data.candidates import AI,CODE
from narrativecast.data.labeling import write_batches
d=pl.concat([pl.read_parquet(f"data/interim/candidates/2023-0{i}.parquet") for i in (1,2,3)]).filter(pl.col("t")<1680307200)
d=d.with_columns(stratum=pl.concat_str(pl.col("own").str.contains(AI).cast(pl.Int8),pl.col("own").str.contains(CODE).cast(pl.Int8)))
S=[]
for s,n in {"11":500,"01":400,"10":300,"00":300}.items():
    x=d.filter(pl.col("stratum")==s); S.append(x.sample(n,seed=42).with_columns(weight=pl.lit(len(x)/n)))
write_batches(pl.concat(S),Path("data/interim/s2_labels/train"),100,42)
