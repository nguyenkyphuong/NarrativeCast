"""Bản ghi: đúng đoạn mã đã rút đợt p6. Không chạy lại được trên tập ứng viên hiện tại, vì khung
mẫu là ứng viên và điểm lọc của ngày đó (điểm cũ: data/interim/topic_scores_m0, _v1). Xem README.md."""
# ruff: noqa
import polars as pl
from narrativecast.config import load_config
from narrativecast.data.topic import month_epoch
from narrativecast.data.labeling import write_batches
cfg=load_config(); I=cfg['paths']['interim']; P=cfg['topic']['periods']; used=pl.concat([pl.read_csv('configs/topic_labels.csv')['id'],pl.read_csv('configs/topic_eval_labels.csv')['id'],pl.read_parquet(I/'s2_labels/p5/labels.parquet')['id']])
pool=pl.scan_parquet(I/'topic_scores/*.parquet').select('id','topic_score').join(pl.scan_parquet(I/'candidates/*.parquet').select('id','t'),on='id').collect().filter(~pl.col('id').is_in(used.implode()))
cut=[0.05,0.3,0.752]; n=[150,320,380,150]; out=[]
for a,b in zip(P[:6],P[1:7]):
    x=pool.filter(pl.col('t').is_between(month_epoch(a),month_epoch(b),closed='left')).with_columns(g=sum((pl.col('topic_score')>=c).cast(pl.Int8) for c in cut)).sort('id')
    for g in range(4):
        y=x.filter(pl.col('g')==g); out.append(y.sample(n[g],seed=12).with_columns(weight=pl.lit(len(y)/n[g]),period=pl.lit(a)))
s=pl.concat(out); full=pl.scan_parquet(I/'candidates/*.parquet').filter(pl.col('id').is_in(s['id'].implode())).collect().join(s.select('id','weight','period','topic_score'),on='id')
write_batches(full,I/'s2_labels'/'p6',50,6); print(len(full))
