"""Bản ghi: đúng đoạn mã đã rút đợt p7. Không chạy lại được trên tập ứng viên hiện tại, vì khung
mẫu là ứng viên và điểm lọc của ngày đó (điểm cũ: data/interim/topic_scores_m0, _v1). Xem README.md."""
# ruff: noqa
import numpy as np,polars as pl
from pathlib import Path
from narrativecast.config import load_config
from narrativecast.data.candidates import month_epoch
from narrativecast.data.labeling import write_batches
from narrativecast.data.topic import Tfidf,load_training,predict_tfidf
if __name__=='__main__':
    cfg=load_config(); I=Path(cfg['paths']['interim']); E=[month_epoch(m) for m in ('2023-01','2023-04','2023-07','2024-01','2024-07','2025-01','2025-07','2026-01')]
    lab=load_training(cfg); hold=pl.concat([pl.read_csv(f'configs/{f}.csv')['id'] for f in('topic_labels','topic_eval_labels','topic_eval3_labels','topic_outside_labels')])
    old=pl.scan_parquet(I/'candidates_v2/*.parquet').select('id'); out=[]
    new=pl.scan_parquet(I/'candidates/*.parquet').filter(pl.col('t')<E[-1]).join(old,on='id',how='anti').filter(~pl.col('id').is_in(hold.implode())).collect().sort('id')
    print('ứng viên mới trước 2026:',len(new))
    for k,(a,b) in enumerate(zip(E,E[1:])):
        part=new.filter(pl.col('t').is_between(a,b,closed='left')); past=lab.filter(pl.col('t')<b); m=Tfidf(cfg['topic']['tfidf']).fit(past,np.ones(len(past)))
        s=predict_tfidf(m,part); cut=np.quantile(s,.9); part=part.with_columns(top=pl.Series(s>cut))
        for top in(True,False):
            q=part.filter(pl.col('top')==top); n=360; out.append(q.sample(n,seed=700+k).with_columns(weight=pl.lit(len(q)/n)))
        print(k,len(part),flush=True)
    d=pl.concat(out); write_batches(d,I/'s2_labels/p7',50,7); print(len(d))
