"""Bản ghi: gộp nhãn các đợt đầu; eval1 chỉ giữ bài Gemini và Claude trùng nhau (477/500)."""
# ruff: noqa
import polars as pl
from pathlib import Path
from narrativecast.data.labeling import read_labels
F=Path("data/interim/s2_labels")
base=pl.read_csv("configs/topic_labels.csv").filter(pl.col("batch").str.starts_with("train"))
P=[base]
for k in("p1","p2","p3","p4"):
    x=pl.read_parquet(F/k/"sample.parquet").join(read_labels(F/k,"agy"),on="i"); print(k,len(x),round(x["agy"].mean(),3))
    P.append(x.select("id",y=pl.col("agy").cast(pl.Int64),weight=pl.col("weight").round(3),batch=pl.lit(k)))
e=pl.read_parquet(F/"eval1/sample.parquet").join(read_labels(F/"eval1","agy"),on="i").join(read_labels(F/"eval1","claude"),on="i").filter(pl.col("agy")==pl.col("claude"))
P.append(e.select("id",y=pl.col("agy").cast(pl.Int64),weight=pl.when("kept").then(66956/200).otherwise(350302/300).round(3),batch=pl.lit("eval1")))
pl.concat(P).unique("id",keep="first").sort("id").write_csv("configs/topic_labels.csv")
