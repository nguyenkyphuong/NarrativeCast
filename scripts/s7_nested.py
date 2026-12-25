"""Ablation lồng nhau: C336 cộng ngữ nghĩa (docs/08_direction.md §10; train, validation)."""

import os

os.environ.setdefault("OMP_NUM_THREADS", "2")

from concurrent.futures import ProcessPoolExecutor

import polars as pl
from s7_level import matured
from s7_main import K, cfg, epoch, intensity, scaled, score

from narrativecast.forecast import features, labels, panel
from narrativecast.narratives.space import DAY

SETS = {"C336": ["hard_long"], "C336+S": ["hard_long", *intensity.ALL]}


def run(job):
    h, name = job
    end, views = panel.limit_of(cfg, "val"), labels.Views(*panel.load(cfg, "val"))
    x = pl.concat([intensity.everyone(views, T, cfg["forecast"]) for T in views.times])
    sem = pl.read_parquet(panel.file_of(cfg, "test", "sem")).filter(pl.col("T") < end)
    x = x.join(sem, on=K).sort(K)
    y = pl.concat(
        [intensity.outcomes(views, T, h) for T in labels.origins_with_labels(views.times, h, end)]
    )
    cols = features.TIERS["TX"] + SETS[name]
    m = intensity.rolling(x, y, h, cols, "boosting", intensity.PENALTY[-1], cfg["seed"])
    return h, name, m.join(y, on=K).sort(K)


def main():
    dev = cfg["data"]["dev_end_epoch"]
    with ProcessPoolExecutor(3) as pool:
        got = {(h, n): d for h, n, d in pool.map(run, [(h, n) for h in (28, 14, 7) for n in SETS])}
    lines = ["# S7 — Ablation lồng nhau: thêm ngữ nghĩa vào C336 (train, validation)", "",
             "Giảm độ lệch Poisson của C336+S so với C336; KTC 95% khối 8.", "",
             "| h | Giai đoạn | Tổng thật | Hệ số đã chín |", "|---|---|---|---|"]  # fmt: skip
    for h in (28, 14, 7):
        d = got[h, "C336"]
        w, c = d["T"].to_numpy(), d["count"].to_numpy().astype(float)
        m = {n: got[h, n]["m"].to_numpy() for n in SETS}
        for part, z in {"train": w + h * DAY <= dev, "validation": w >= dev}.items():
            cells = []
            for f in (lambda v: scaled(w, c, v), lambda v, h=h: matured(w, c, v, h)):
                g = {n: f(v) for n, v in m.items()}
                k = z & (g["C336"] == g["C336"])
                a, b = (intensity.deviance(c[k], g[n][k]) for n in ("C336+S", "C336"))
                r = lambda i, a=a, b=b: 1 - a[i].sum() / b[i].sum()  # noqa: E731
                lo, hi = score.interval(r, w[k], 8, 1000, 0)
                cells.append(f"{r(slice(None)):+.1%} ({lo:+.1%} đến {hi:+.1%})")
            lines.append(f"| {h} | {part} | " + " | ".join(cells) + " |")
    open("reports/tables/s7_nested.md", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines[4:]))


if __name__ == "__main__":
    main()
