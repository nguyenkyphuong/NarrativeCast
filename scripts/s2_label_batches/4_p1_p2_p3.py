"""Bản ghi: đúng đoạn mã đã rút các đợt p1, p2, p3. Không chạy lại được trên tập ứng viên hiện tại, vì khung
mẫu là ứng viên và điểm lọc của ngày đó (điểm cũ: data/interim/topic_scores_m0, _v1). Xem README.md."""
# ruff: noqa
import polars as pl
from pathlib import Path
from narrativecast.config import load_config
from narrativecast.data.labeling import read_labels,write_batches
F=Path("data/interim/s2_labels"); e=pl.read_parquet(F/"eval1/sample.parquet").join(read_labels(F/"eval1","agy"),on="i").join(read_labels(F/"eval1","claude"),on="i")
print(e.filter("kept").group_by(pl.from_epoch("t").dt.year().alias("y")).agg(pl.len(),pl.col("agy").mean(),pl.col("claude").mean()).sort("y").rows())
o=read_labels(F/"outside","agy"); print("outside",len(o),o["agy"].sum())
P={"p1":("2023-04","2023-12",1500),"p2":("2024-01","2024-12",2000),"p3":("2025-01","2025-06",2000)}
ids=e["id"].implode()
for k,(a,b,n) in P.items():
    fs=[f for f in sorted(Path("data/interim/candidates").glob("*.parquet")) if a<=f.stem<=b]
    s=pl.concat([pl.read_parquet(Path("data/interim/topic_scores")/f.name) for f in fs]).with_columns(st=(pl.col("topic_score")>-3).cast(pl.Int8)+(pl.col("topic_score")>2).cast(pl.Int8))
    pick=[]
    for st,fr in((0,.3),(1,.3),(2,.4)):
        x=s.filter(pl.col("st")==st); m=len(x); x=x.filter(~pl.col("id").is_in(ids)); q=int(n*fr); pick.append(x.sample(q,seed=61).with_columns(weight=pl.lit(m/q)))
    pick=pl.concat(pick); d=pl.scan_parquet(fs).filter(pl.col("id").is_in(pick["id"].implode())).collect().join(pick,on="id")
    write_batches(d,F/k,50,61); print(k,len(s),s["st"].value_counts().rows(),len(d))
