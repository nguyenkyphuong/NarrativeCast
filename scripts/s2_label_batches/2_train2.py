"""Bản ghi: đúng đoạn mã đã rút đợt train2. Không chạy lại được trên tập ứng viên hiện tại, vì khung
mẫu là ứng viên và điểm lọc của ngày đó (điểm cũ: data/interim/topic_scores_m0, _v1). Xem README.md."""
# ruff: noqa
import polars as pl
from pathlib import Path
from narrativecast.data.candidates import AI,CODE
from narrativecast.data.labeling import write_batches
d=pl.concat([pl.read_parquet(f"data/interim/candidates/2023-0{i}.parquet") for i in (1,2,3)]).filter(pl.col("t")<1680307200)
old=pl.read_parquet("data/interim/s2_labels/train/sample.parquet")["id"]
d=d.with_columns(stratum=pl.concat_str(pl.col("own").str.contains(AI).cast(pl.Int8),pl.col("own").str.contains(CODE).cast(pl.Int8)))
S=[]
for s,n in {"11":1500,"01":1300,"10":700,"00":1000}.items():
    x=d.filter(pl.col("stratum")==s); m=len(x); x=x.filter(~pl.col("id").is_in(old.implode())); S.append(x.sample(n,seed=43).with_columns(weight=pl.lit(m/n)))
write_batches(pl.concat(S),Path("data/interim/s2_labels/train2"),100,43)
