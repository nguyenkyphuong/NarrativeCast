"""Thăm dò (train, validation): mỗi cách đặt câu hỏi, chấm bằng nửa tác giả B, hơn đối thủ đơn giản bao nhiêu."""

import numpy as np
import polars as pl
from scipy.stats import rankdata, spearmanr

d = pl.read_parquet("data/interim/s7/targets_val.parquet").filter(pl.col("m").is_not_nan())
K = ["split", "T", "narrative"]
w = d.filter(pl.col("model") == "trộn")
for name, k in (("không ngữ nghĩa", "sys"), ("giữ nguyên", "keep")):
    w = w.join(d.filter(pl.col("model") == name).select(*K, pl.col("m").alias(k)), on=K)
w = w.rename({"m": "mix"}).drop_nulls("cb").sort(K)


def auc(s, y):
    if y.min() == y.max():
        return np.nan
    r = rankdata(s)
    p = y.sum()
    return (r[y].sum() - p * (p + 1) / 2) / (p * (len(y) - p))


for val in (False, True):
    g = [x for _, x in w.filter(pl.col("val") == val).group_by("split", "T")]
    print("\n==", "validation" if val else "train", len(g), "lần chia × tuần")
    out = {}
    for x in g:
        c = x["cb"].to_numpy().astype(float)
        if c.sum() < 20:
            continue
        P = {k: x[v].to_numpy() for k, v in (("hệ thống", "sys"), ("trộn", "mix"), ("giữ nguyên", "keep"), ("tb 16 tuần", "ema16_a"))}
        top = rankdata(-c, "min") <= 10
        for k, v in P.items():
            out.setdefault(("A. top 10 tương lai, P@10", k), []).append(top[np.argsort(-v, kind="stable")[:10]].mean())
            out.setdefault(("A. thứ hạng, Spearman", k), []).append(spearmanr(v, c)[0])
        for base in ("ema8", "ema16", "ema32"):
            nb, na = 4 * x[base + "_b"].to_numpy(), 4 * x[base + "_a"].to_numpy()
            z = (nb >= 2) & (na >= 2)
            if z.sum() < 10:
                continue
            real = np.log((c + 0.5) / (nb + 0.5))[z]
            for k, v in P.items():
                s = np.log((v + 0.5) / (na + 0.5))[z]
                out.setdefault((f"B. lệch so với mức {base}: Spearman", k), []).append(spearmanr(s, real)[0] if s.std() else 0)
            y = real > np.quantile(real, 0.75)
            for k, v in P.items():
                out.setdefault((f"B. {base}: AUC nhóm tăng mạnh nhất 25%", k), []).append(auc(np.log((v + 0.5) / (na + 0.5))[z], y))
            half = np.log((x["count"].to_numpy() + 0.5) / (na + 0.5))[z]
            out.setdefault((f"B. lệch so với mức {base}: Spearman", "trần (chính nửa A tương lai)"), []).append(spearmanr(half, real)[0])
    last = None
    for (q, k), v in out.items():
        if q != last:
            print("-", q)
            last = q
        print(f"    {k:32s}{np.nanmean(v):.3f}")
