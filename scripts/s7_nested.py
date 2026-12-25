"""Ablation lồng nhau: C336 cộng ngữ nghĩa (docs/08_direction.md §10).

python scripts/s7_nested.py        train, validation → s7_nested.md
python scripts/s7_nested.py test   H8 → s7_nested_test.md
"""

import os
import sys

os.environ.setdefault("OMP_NUM_THREADS", "2")

from concurrent.futures import ProcessPoolExecutor

import numpy as np
import polars as pl
from s7_level import matured
from s7_main import K, cfg, epoch, intensity, scaled, score, second_counts

from narrativecast.forecast import features, labels, panel
from narrativecast.narratives.space import DAY

STAGE = "test" if sys.argv[1:] == ["test"] else "val"
SETS = {"C336": ["hard_long"], "C336+S": ["hard_long", *intensity.ALL]}


def run(job):
    h, name = job
    end, views = panel.limit_of(cfg, STAGE), labels.Views(*panel.load(cfg, STAGE))
    x = pl.concat([intensity.everyone(views, T, cfg["forecast"]) for T in views.times])
    sem = pl.read_parquet(panel.file_of(cfg, "test", "sem")).filter(pl.col("T") < end)
    x = x.join(sem, on=K).sort(K)
    if name == "giả dược":
        order = np.lexsort((np.random.default_rng(cfg["seed"]).random(len(x)), x["T"].to_numpy()))
        x = x.with_columns(x.select(intensity.ALL)[order])
    y = pl.concat(
        [intensity.outcomes(views, T, h) for T in labels.origins_with_labels(views.times, h, end)]
    )
    cols = features.TIERS["TX"] + SETS.get(name, SETS["C336+S"])
    m = intensity.rolling(x, y, h, cols, "boosting", intensity.PENALTY[-1], cfg["seed"])
    return h, name, m.join(y, on=K).sort(K)


def aligned(got):
    """Mọi mô hình của cùng h phải có cùng hàng, cùng thứ tự, cùng số đếm."""
    first = {}
    for (h, name), d in got.items():
        if not d.select(*K, "count").equals(first.setdefault(h, d.select(*K, "count"))):
            raise ValueError(f"hàng của {name}, h = {h} không khớp")
    return got


def main():
    dev = cfg["data"]["dev_end_epoch"]
    with ProcessPoolExecutor(3) as pool:
        jobs = [(h, n) for h in (28, 14, 7) for n in SETS]
        got = aligned({(h, n): d for h, n, d in pool.map(run, jobs)})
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


def test():
    first, names = epoch(cfg["forecast"]["test_first"]), ["C336", "C336+S", "giả dược"]
    with ProcessPoolExecutor(3) as pool:
        jobs = [(h, n) for h in (28, 14, 7) for n in names]
        got = aligned({(h, n): d for h, n, d in pool.map(run, jobs)})
    lines = ["# S7 — H8: thêm ngữ nghĩa vào C336 trên test", "",
             "Giảm độ lệch Poisson so với C336; KTC 95% khối 4 | 8. Tiêu chuẩn: `docs/08_direction.md`, H8.", "",
             "| h | Nhãn | Thêm vào C336 | Tổng thật | Hệ số đã chín |", "|---|---|---|---|---|"]  # fmt: skip
    for h in (28, 14, 7):
        d = got[h, "C336"].join(second_counts(h), on=K, how="left").sort(K)
        w = d["T"].to_numpy()
        z = w >= first
        for label, column in {"chính": "count", "thứ hai": "other"}.items():
            c = d[column].fill_null(0).to_numpy().astype(float)
            for name in names[1:]:
                cells = []
                for f in (lambda v, c=c: scaled(w, c, v), lambda v, c=c, h=h: matured(w, c, v, h)):
                    a, b = (
                        intensity.deviance(c, f(got[h, n]["m"].to_numpy()))[z]
                        for n in (name, "C336")
                    )
                    r = lambda i, a=a, b=b: 1 - a[i].sum() / b[i].sum()  # noqa: E731
                    span = [score.interval(r, w[z], k, 2000, 0) for k in (4, 8)]
                    cells.append(
                        f"{r(slice(None)):+.1%} ("
                        + " \\| ".join(f"{lo:+.1%} đến {hi:+.1%}" for lo, hi in span)
                        + ")"
                    )
                if column == "other":  # nhãn thứ hai không có trước test nên không tính được hệ số
                    cells[1] = "–"
                lines.append(f"| {h} | {label} | {name} | " + " | ".join(cells) + " |")
    open("reports/tables/s7_nested_test.md", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines[4:]))


if __name__ == "__main__":
    test() if STAGE == "test" else main()
