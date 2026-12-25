"""Thảo luận đi về hướng nào? Thăm dò trên train và validation (không đọc nhãn test).

Mỗi tuần: thị phần tác giả của từng narrative trong h ngày tới so với h ngày... 28 ngày qua.
Đo (a) hướng: narrative tăng hay giảm thị phần; (b) bức tranh chung: khoảng cách giữa phân bố dự báo và thật.
"""

import numpy as np
import polars as pl

from narrativecast.config import load_config
from narrativecast.forecast import intensity, labels, panel, score
from narrativecast.narratives.space import DAY

cfg, K = load_config(), ["T", "narrative"]
end, dev = panel.limit_of(cfg, "val"), cfg["data"]["dev_end_epoch"]
views = labels.Views(*panel.load(cfg, "val"))
x = pl.concat([intensity.everyone(views, T, cfg["forecast"]) for T in views.times if T < end])
sem = pl.read_parquet(panel.file_of(cfg, "test", "sem")).filter(pl.col("T") < end)
x = x.join(sem.select(*K, "hard_long"), on=K)
lam = pl.read_parquet("data/interim/s6b/intensity_val.parquet")
for h in (28, 14, 7):
    times = labels.origins_with_labels(views.times, h, end)
    y = pl.concat([intensity.outcomes(views, T, h) for T in times])
    d = (
        x.join(y, on=K)
        .join(lam.filter(pl.col("h") == h).pivot("model", index=K, values="m"), on=K)
        .sort(K)
    )
    w, n, c = (
        d["T"].to_numpy(),
        d["n28"].to_numpy().astype(float),
        d["count"].to_numpy().astype(float),
    )
    long = np.expm1(d["hard_long"].to_numpy())
    pred = {"giữ nguyên": n, "trung bình dài hạn": long, "nửa nọ nửa kia": (n + long) / 2}
    pred |= {m: d[m].to_numpy() for m in ("TX boosting", "C336", "V3", "V1")}

    def share(v):
        total = np.zeros(len(v))
        for T in np.unique(w):
            total[w == T] = max(v[w == T].sum(), 1e-9)
        return v / total

    now, true = share(n), share(c)
    s = {m: share(np.maximum(v, 1e-6)) for m, v in pred.items()}
    big = n >= 3
    up = (true > now).astype(int)
    for name, z in {"train": w + h * DAY <= dev, "val": w >= dev}.items():
        q = z & big
        print(
            f"== h={h} {name}: {len(np.unique(w[z]))} tuần, {q.sum()} narrative-tuần có ≥3 tác giả, tăng {up[q].mean():.2f}"
        )
        for m, v in s.items():
            gap = lambda i, v=v: np.abs(v[z][i] - true[z][i]).sum() / 2 / len(set(w[z][i]))  # noqa: E731
            base = lambda i: np.abs(now[z][i] - true[z][i]).sum() / 2 / len(set(w[z][i]))  # noqa: E731
            cut = lambda i, g=gap, b=base: 1 - g(i) / b(i)  # noqa: E731
            lo, hi = score.interval(cut, w[z], 8, 500, 0)
            text = f"  {m:20s} lệch bức tranh {gap(slice(None)):.3f}, tốt hơn giữ nguyên {cut(slice(None)):+.3f} ({lo:+.3f}..{hi:+.3f})"
            if m != "giữ nguyên":
                r = np.log(v + 1e-6) - np.log(now + 1e-6)
                acc = lambda i, r=r: ((r[q][i] > 0) == up[q][i]).mean()  # noqa: E731
                a, b = score.interval(acc, w[q], 8, 500, 0)
                text += f" | đúng hướng {acc(slice(None)):.2f} ({a:.2f}..{b:.2f}), AUC {score.auc(up[q], r[q]):.2f}"
            print(text)
