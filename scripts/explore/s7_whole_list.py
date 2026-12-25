"""Thăm dò train/val: dự báo trọn Top-5 của h ngày tới, kể cả narrative đang nổi bật."""

import sys

import numpy as np
import polars as pl

from narrativecast.config import load_config
from narrativecast.forecast import labels, panel, score
from narrativecast.narratives.space import DAY

cfg, stage = load_config(), sys.argv[1]
views, limit = labels.Views(*panel.load(cfg, stage)), panel.limit_of(cfg, stage)
file = (
    panel.file_of(cfg, stage, "intensity")
    if stage == "train"
    else "data/interim/s6b/intensity_val.parquet"
)
lam = pl.read_parquet(file).pivot("model", index=["T", "narrative", "h"], values="m")
for h in (28, 14, 7):
    d, rows = lam.filter(pl.col("h") == h), []
    for T in labels.origins_with_labels(views.times, h, limit):
        g = d.filter(pl.col("T") == T)
        if not len(g) or (stage == "val" and T < cfg["data"]["dev_end_epoch"]):
            continue
        v = views.full(T, h)
        new, was = v.t >= T, v.t < T
        a = labels.distinct(v.k[new], v.author[new], len(v.ids))
        r = labels.distinct(v.k[new], v.root[new], len(v.ids))
        now = labels.distinct(v.k[was], v.author[was], len(v.ids))
        hot = labels.prominent(a, r, 5, cfg["forecast"]["floors"][h])
        g = pl.DataFrame({"narrative": v.ids}).join(g, on="narrative", how="left").fill_null(0)
        noise = np.random.default_rng(T).random(len(a)) * 1e-6
        num = np.exp(
            np.mean(
                [
                    np.log(np.maximum(g[m].to_numpy(), 1e-3))
                    for m in ("TX boosting", "TX poisson", "C336")
                ],
                axis=0,
            )
        )
        systems = {
            "ngẫu nhiên": noise,
            "giữ nguyên 28 ngày qua": now + noise,
            "λ̂ số đếm": num,
            "λ̂ có ngữ nghĩa V3": g["V3"].to_numpy(),
        }
        rows.append(
            [T]
            + [hot[np.argsort(-s)[:5]].sum() / min(5, max(hot.sum(), 1)) for s in systems.values()]
        )
    x = np.array(rows, float)
    print(
        f"{stage} h={h}, {len(x)} tuần:",
        " | ".join(f"{n} {m:.2f}" for n, m in zip(systems, x[:, 1:].mean(0), strict=True)),
    )
    for a, b in ((3, 2), (4, 3)):
        c = [
            score.interval(lambda i, a=a, b=b: (x[i, a] - x[i, b]).mean(), x[:, 0], k, 1000, 0)
            for k in (4, 8)
        ]
        print(
            "   ",
            list(systems)[a - 1],
            "−",
            list(systems)[b - 1],
            f"{(x[:, a] - x[:, b]).mean():+.3f}",
            [f"{u:+.3f}..{w:+.3f}" for u, w in c],
        )
