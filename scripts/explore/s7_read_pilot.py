"""Thử trọng tài đọc mở trên TRAIN: mẫu nghiệm thu lần 2 của S4 (có nhãn) và bài ngẫu nhiên."""
import json, sys
from pathlib import Path
import numpy as np, polars as pl
sys.path.insert(0, "scripts")
import s7_read_open as ro
from narrativecast.config import load_config
from narrativecast.forecast.extra import registry
from narrativecast.narratives.build import texts
from narrativecast.narratives.gate import votes
cfg, out = load_config(), Path("data/interim/s7/pilot")
reg = registry(cfg, False)
S = Path("data/interim/s4/accept2_match")
def gold():
    lines=[json.loads(x) for f in sorted(S.glob("batch_*.jsonl")) for x in f.read_text().splitlines()]
    shown=pl.DataFrame(lines).select("i","claim")
    d=pl.read_parquet(S/"sample.parquet").with_columns(pl.col("i").cast(pl.Int64)).join(shown,on="i").join(votes(S)[0].select("i","label"),on="i")
    return d.drop_nulls("label")
if __name__=="__main__":
    d=gold(); print(d.columns, len(d), d["label"].value_counts())
    p=pl.read_parquet("data/processed/forecast/panel_train.parquet")
    a=pl.read_parquet("data/processed/forecast/alive_train.parquet")
    T=sorted(p["T"].unique())[-6]
    claims={i:reg.claims[i] for i in a.filter(pl.col("T")==T)["narrative"].to_list()}
    back={c:i for i,c in reg.claims.items()}
    d=d.with_columns(narrative=pl.col("claim").replace_strict(back,default=-1,return_dtype=pl.Int64))
    d=d.filter(pl.col("narrative").is_in(list(claims)))
    q=p.filter(pl.col("T")==T); rnd=q.sample(240,seed=1)["post_id"].to_list()
    g=d.sample(min(240,len(d)),seed=1)
    ids=list(dict.fromkeys(rnd+g["post_id"].to_list()))
    t=texts(cfg,set(ids),cfg["data"]["dev_end_epoch"])
    print("mệnh đề",len(claims),"bài",len(ids),"cặp vàng dùng được",len(g), g["label"].value_counts())
    ro.write(out,[(i,*t[i]) for i in ids],claims,40,7)
    g.select("post_id","narrative","label").write_parquet(out/"gold.parquet")
    q.filter(pl.col("post_id").is_in(rnd)).write_parquet(out/"random.parquet")
    print(len(list(out.glob("batch_*.json"))),"lô", len(json.loads((out/"batch_0000.json").read_text())["prompt"]))
