"""D1 (docs/08_direction.md): học trực tiếp hướng tăng/giảm thị phần. Chỉ train và validation."""

import os

os.environ.setdefault("OMP_NUM_THREADS", "2")
import json
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import polars as pl

from narrativecast.config import load_config
from narrativecast.forecast import features, intensity, labels, panel, run, score
from narrativecast.forecast.semantic import FAMILIES
from narrativecast.narratives.space import DAY

cfg, K = load_config(), ["T", "narrative"]
SEM = [c for v in FAMILIES.values() for c in v]
SETS = {
    "2 số": ("logistic", ["level2", "hard_long"]),
    "T+dài": ("logistic", [*features.TIERS["T"], "hard_long"]),
    "TX+dài": ("logistic", [*features.TIERS["TX"], "hard_long"]),
    "TX+dài+S": ("logistic", [*features.TIERS["TX"], "hard_long", *SEM]),
    "TX+dài boosting": ("boosting", [*features.TIERS["TX"], "hard_long"]),
    "TX+dài+S boosting": ("boosting", [*features.TIERS["TX"], "hard_long", *SEM]),
}


def job(a):
    d, h, name, setting = a
    kind, cols = SETS[name]
    got = run.forward(d, h, cfg["forecast"]["warm"], run.learner(kind, setting, cols, cfg["seed"]))
    return h, name, got


def main():
    end, dev = panel.limit_of(cfg, "val"), cfg["data"]["dev_end_epoch"]
    views = labels.Views(*panel.load(cfg, "val"))
    x = pl.concat([intensity.everyone(views, T, cfg["forecast"]) for T in views.times if T < end])
    sem = pl.read_parquet(panel.file_of(cfg, "test", "sem")).filter(pl.col("T") < end)
    x = x.join(sem, on=K).with_columns(level2=pl.col("n28").log1p())
    choice, jobs, data = json.loads(open(run.CHOICE).read()), [], {}
    for h in (28, 14, 7):
        y = pl.concat(
            [
                intensity.outcomes(views, T, h)
                for T in labels.origins_with_labels(views.times, h, end)
            ]
        )
        d = x.join(y, on=K).with_columns(
            now=pl.col("n28") / pl.col("n28").sum().over("T"),
            then=pl.col("count") / pl.col("count").sum().over("T"),
        )
        d = d.with_columns(y=pl.col("then") > pl.col("now")).filter(pl.col("n28") >= 3).sort(K)
        data[h] = d
        jobs += [(d, h, n, choice[f"{k}/TX/{h}"]["setting"]) for n, (k, _) in SETS.items()]
    with ProcessPoolExecutor(4) as pool:
        done = list(pool.map(job, jobs))
    for h, d in data.items():
        t = d.select(*K, reversion=pl.col("hard_long") - pl.col("level2"))
        for hh, name, got in done:
            if hh == h:
                t = t.join(got.select(*K, "y", s="s").rename({"s": name, "y": f"y {name}"}), on=K)
        t = t.sort(K)
        w, y = t["T"].to_numpy(), t["y 2 số"].to_numpy().astype(int)
        for part, z in {"train": w + h * DAY <= dev, "val": w >= dev}.items():
            print(
                f"== h={h} {part}: {z.sum()} hàng, {t.filter(pl.Series(z))['T'].n_unique()} tuần, tăng {y[z].mean():.2f}"
            )
            v = {n: t[n].to_numpy()[z] for n in ("reversion", *SETS)}
            print("  AUC " + "  ".join(f"{n} {score.auc(y[z], s):.3f}" for n, s in v.items()))
            print(
                "  đúng hướng: luôn giảm %.3f  " % (1 - y[z].mean())
                + "  ".join(f"{n} {((v[n] > 0.5) == y[z]).mean():.3f}" for n in SETS)
            )
            for a, b in (
                ("TX+dài", "reversion"),
                ("TX+dài+S", "reversion"),
                ("TX+dài boosting", "reversion"),
                ("TX+dài", "2 số"),
                ("T+dài", "2 số"),
                ("TX+dài boosting", "2 số"),
                ("TX+dài+S", "TX+dài"),
                ("TX+dài+S boosting", "TX+dài boosting"),
            ):
                f = lambda i, a=v[a], b=v[b], q=y[z]: score.auc(q[i], a[i]) - score.auc(q[i], b[i])  # noqa: E731
                r = [score.interval(f, w[z], k, 1000, 0) for k in (4, 8)]
                print(
                    f"  {a} − {b}: {f(slice(None)):+.3f}  "
                    + "  ".join(f"{lo:+.3f}..{hi:+.3f}" for lo, hi in r)
                )


if __name__ == "__main__":
    main()
