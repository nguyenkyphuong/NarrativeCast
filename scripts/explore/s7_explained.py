"""Dự báo giải thích được bao nhiêu phần có thể giải thích? (thăm dò, train và validation).

Độ lệch Poisson của số tác giả tương lai; sàn = độ lệch của người biết đúng cường độ (chỉ còn may rủi đếm).
0% = mọi narrative trong tuần như nhau; 100% = chạm sàn.
"""

import numpy as np
import polars as pl

from narrativecast.config import load_config
from narrativecast.forecast import intensity, labels, panel, score
from narrativecast.narratives.space import DAY

cfg, K = load_config(), ["T", "narrative"]
end, dev = panel.limit_of(cfg, "val"), cfg["data"]["dev_end_epoch"]
views, rng = labels.Views(*panel.load(cfg, "val")), np.random.default_rng(0)
x = pl.concat([intensity.everyone(views, T, cfg["forecast"]) for T in views.times if T < end])
sem = pl.read_parquet(panel.file_of(cfg, "test", "sem")).select(*K, "hard_long", "retro")
x = x.join(sem, on=K)
lam = pl.read_parquet("data/interim/s6b/intensity_val.parquet")
for h in (28, 14, 7):
    y = pl.concat(
        [intensity.outcomes(views, T, h) for T in labels.origins_with_labels(views.times, h, end)]
    )
    d = (
        x.join(y, on=K)
        .join(lam.filter(pl.col("h") == h).pivot("model", index=K, values="m"), on=K)
        .sort(K)
    )
    w, c, n = (
        d["T"].to_numpy(),
        d["count"].to_numpy().astype(float),
        d["n28"].to_numpy().astype(float),
    )
    code = np.unique(w, return_inverse=True)[1]
    total = np.bincount(code, c)[code]
    fit = lambda v: v * total / np.bincount(code, v)[code]  # noqa: E731  # cùng tổng tuần: chỉ chấm cách chia
    long = np.expm1(d["hard_long"].to_numpy())
    p = {
        "đều nhau": np.ones(len(c)),
        "giữ nguyên": n + 0.25,
        "dài hạn": long + 0.25,
        "nửa nọ nửa kia": (n + long) / 2 + 0.25,
    }
    p |= {m: d[m].to_numpy() for m in ("TX boosting", "C336", "V3", "V1")}
    p = {k: fit(v) for k, v in p.items()}
    m = p["C336"]
    k = (m**2).sum() / max(((c - m) ** 2 - m).sum(), 1e-9)
    floor = np.mean(
        [
            intensity.deviance(rng.poisson(t).astype(float), t)
            for t in (rng.gamma(c + k, 1 / (1 + k / m)) for _ in range(100))
        ],
        axis=0,
    )
    e = {name: intensity.deviance(c, v) for name, v in p.items()}
    for part, z in {"train": w + h * DAY <= dev, "val": w >= dev}.items():
        print(
            f"== h={h} {part}: {z.sum()} hàng; sàn {floor[z].mean():.2f}, đều nhau {e['đều nhau'][z].mean():.2f}"
        )
        for name in list(p)[1:]:
            f = lambda i, q=e[name]: (
                (e["đều nhau"][z][i].sum() - q[z][i].sum())
                / (e["đều nhau"][z][i].sum() - floor[z][i].sum())
            )  # noqa: E731
            g = lambda i, q=e[name]: 1 - q[z][i].sum() / e["nửa nọ nửa kia"][z][i].sum()  # noqa: E731
            lo, hi = score.interval(g, w[z], 8, 500, 0)
            print(
                f"  {name:15s} giải thích {f(slice(None)):.0%} | giảm so với nửa nọ nửa kia {g(slice(None)):+.3f} ({lo:+.3f}..{hi:+.3f})"
            )
