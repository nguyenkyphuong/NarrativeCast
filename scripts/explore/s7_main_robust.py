"""Bảng chính có dựa vào vài narrative không? (mô tả, test)."""

import sys

import numpy as np
import polars as pl

sys.path.insert(0, "scripts")
from s7_main import cfg, epoch, intensity, scaled, table

rng = np.random.default_rng(0)
for h in (28, 14, 7):
    d = table(h).filter(pl.col("T") >= epoch(cfg["forecast"]["test_first"])).drop_nulls("trộn")
    w = d["T"].to_numpy()
    for name, target in {"nhãn chính": "count", "nhãn thứ hai": "other"}.items():
        c = d[target].fill_null(0).to_numpy().astype(float)
        guess = {m: d[m].to_numpy() for m in ("trộn", "V3", "C336")} | {
            "giữ nguyên": d["n28"].to_numpy() + 0.25
        }
        e = {m: intensity.deviance(c, scaled(w, c, v)) for m, v in guess.items()}
        ids, code = np.unique(d["narrative"].to_numpy(), return_inverse=True)
        s = {m: np.bincount(code, v) for m, v in e.items()}
        size = np.bincount(code, c)
        draws = rng.multinomial(len(ids), np.full(len(ids), 1 / len(ids)), size=5000)
        for a, b in (("V3", "trộn"), ("C336", "trộn"), ("V3", "giữ nguyên"), ("V3", "C336")):
            r = 1 - (draws @ s[a]) / (draws @ s[b])
            small = np.argsort(-size)[5:]
            gain = np.argsort(-(s[b] - s[a]))[5:]
            cut = lambda k, a=a, b=b: 1 - s[a][k].sum() / s[b][k].sum()  # noqa: E731
            print(
                f"h={h} {name}: {a} so với {b} {cut(slice(None)):+.1%} | theo narrative {np.quantile(r, 0.025):+.1%}..{np.quantile(r, 0.975):+.1%} | bỏ 5 lớn nhất {cut(small):+.1%} | bỏ 5 lợi nhất {cut(gain):+.1%} | {len(ids)} narrative, được lợi {np.mean(s[b] > s[a]):.0%}"
            )
