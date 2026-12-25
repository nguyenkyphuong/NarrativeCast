import sys, json
from pathlib import Path
import polars as pl, numpy as np
sys.path.insert(0,"scripts")
import s7_read_open as ro
out=Path("data/interim/s7/pilot"); g=pl.read_parquet(out/"gold.parquet"); r=pl.read_parquet(out/"random.parquet")
M=[m for m in ["claude-opus-5-6","claude-sonnet-5-6","claude-haiku-5-5","gpt-6.2-astra","gemini-4-neon-medium","claude-sonnet-5-5-low","claude-opus-5-5-low"] if list(out.glob(m.replace(".","-")+"__*"))]
R={m:ro.reading(out,m) for m in M}; rnd=r["post_id"].to_list()
S={m:set(d.iter_rows()) for m,(d,_) in R.items()}
main=set(r.filter(pl.col("narrative")>=0).select("post_id","narrative").iter_rows())
near=set(r.select("post_id","near").iter_rows())
print("bộ chính trên bài ngẫu nhiên:",len(main),"/",len(rnd))
for m in M:
    s=S[m]; q=[(a,b) in s for a,b in g.select("post_id","narrative").iter_rows()]; y=(g["label"]=="S").to_numpy(); q=np.array(q)
    x={p for p in s if p[0] in set(rnd)}
    usd=sum(json.loads(f.read_text()).get("usd",0) for f in out.glob(m.replace(".","-")+"__*"))
    print(f"{m}: giữ S {q[y].mean():.2f}, nhận nhầm D {q[~y].mean():.2f} (n={sum(~y)}); ngẫu nhiên: bài có >=1 {len({p for p,_ in x})/len(rnd):.2f}, cặp/bài {len(x)/len(rnd):.2f}; giữ cặp bộ chính {len(main&x)/len(main):.2f}; cặp là 'near' {len(x&near)/len(x):.2f}; ${usd:.2f}")
print("Jaccard và F1 cặp trên bài ngẫu nhiên")
for i,a in enumerate(M):
    for b in M[i+1:]:
        x,y=({p for p in S[k] if p[0] in set(rnd)} for k in (a,b)); print(a,b,f"J {len(x&y)/len(x|y):.2f} F1 {2*len(x&y)/(len(x)+len(y)):.2f}")
