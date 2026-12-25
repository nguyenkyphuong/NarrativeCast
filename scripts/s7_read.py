"""H7: điểm đọc của LLM có giúp dự báo không (docs/07_ladder.md §4). Chỉ train và validation; test chưa mở.

Dùng: s7_read.py [tệp điểm] → reports/tables/s7_read.md
"""

import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

os.environ.setdefault("OMP_NUM_THREADS", "2")  # bốn tiến trình chạy song song

import numpy as np
import polars as pl

from narrativecast.config import load_config
from narrativecast.forecast import features, intensity, labels, panel, run, score
from narrativecast.forecast.semantic import FAMILIES
from narrativecast.narratives.space import DAY, epoch
from narrativecast.reading.table import FIRST, QUESTIONS

K, READ = ["T", "narrative"], list(QUESTIONS)
MIXED = [f"{c}_shuffled" for c in READ]


def points(cfg, path):
    d = pl.read_parquet("data/interim/s7_read/keys.parquet").join(pl.read_parquet(path), on="i")
    odds = np.array(d["odds"].to_list())
    d = d.select(*K, size=pl.col("people").log1p()).with_columns(
        **{c: pl.Series(odds[:, k]) for k, c in enumerate(READ)}
    )
    rng, out = np.random.default_rng(cfg["seed"]), []
    for _, g in d.sort(K).group_by("T", maintain_order=True):
        p = rng.permutation(len(g))
        out.append(g.with_columns(**{f"{c}_shuffled": g[c][p] for c in READ}))
    return pl.concat(out)


def main(path):
    cfg = load_config()
    first, end = epoch(FIRST), panel.limit_of(cfg, "val")
    dev, val = cfg["data"]["dev_end_epoch"], epoch(cfg["forecast"]["val_first"])
    views = labels.Views(*panel.load(cfg, "val"))
    times = [T for T in views.times if first <= T < end]
    sem = pl.read_parquet(panel.file_of(cfg, "test", "sem")).filter(pl.col("T") < end)
    read = points(cfg, path).filter(pl.col("T") < end)
    x = pl.concat([intensity.everyone(views, T, cfg["forecast"]) for T in times])
    # Chỉ các hàng có bài để đọc; mọi mô hình học và chấm trên đúng những hàng này.
    x = x.join(sem, on=K).join(read, on=K).sort(K)
    base = features.TIERS["TX"] + ["hard_long", *FAMILIES["S3"]]
    models = {
        "nền": base, "đọc": base + READ, "xáo": base + MIXED,
        "độ dài": [*base, "size"], "đọc + độ dài": [*base, "size", *READ],
    }  # fmt: skip
    jobs, truth = [], {}
    for h in cfg["forecast"]["horizons"]:
        ripe = labels.origins_with_labels(times, h, end)
        truth[h] = pl.concat([intensity.outcomes(views, T, h) for T in ripe])
        jobs += [(x, truth[h], h, c, "boosting", m, cfg["seed"]) for m, c in models.items()]
    with ProcessPoolExecutor(4) as pool:
        lam = pl.concat(pool.map(intensity.one, jobs))
    lines = ["# S7: LLM đọc rồi dự báo (H7), train và validation", ""]
    lines += ["Giảm độ lệch Poisson; ngoặc là KTC 95% khối 4 | khối 8 tuần.", ""]
    lines += ["| h | Giai đoạn | Hàng | So sánh | Giảm | KTC |", "|---|---|---|---|---|---|"]
    pairs = [("đọc", "nền"), ("xáo", "nền"), ("đọc", "xáo"), ("đọc + độ dài", "độ dài")]
    for h, y in truth.items():
        d = lam.filter(pl.col("h") == h).pivot("model", index=K, values="m").join(y, on=K).sort(K)
        w, c = d["T"].to_numpy(), d["count"].to_numpy()
        e = {m: intensity.deviance(c, d[m].to_numpy()) for m in models}
        for name, z in {"train": w + h * DAY <= dev, "val": w >= val}.items():
            for a, b in pairs:
                p, q, u = e[a][z], e[b][z], w[z]
                f = lambda i, p=p, q=q: 1 - p[i].sum() / q[i].sum()  # noqa: E731
                r = [score.interval(f, u, k, 2000, 0) for k in (4, 8)]
                span = " | ".join(f"{lo:+.3f}..{hi:+.3f}" for lo, hi in r)
                lines.append(
                    f"| {h} | {name} | {z.sum()} | {a} so với {b} | {f(slice(None)):+.3f} | {span} |"
                )
    lines += ["", "## Ứng viên, h = 28", "", "| Giai đoạn | Ứng viên | Nhãn | Dương | Điểm | AP |"]
    lines += ["|---|---|---|---|---|---|"]
    d = run.table(cfg, "val", 28).filter(pl.col("T") >= first).join(read, on=K).sort(K)
    c = json.loads(open(run.CHOICE).read())["logistic/T/28"]["setting"]
    cols, got = features.TIERS["T"], d.select(*K, "strict")
    for name, more in {
        "mô hình T": [],
        "mô hình T + tăng": ["grow"],
        "mô hình T + xáo": ["grow_shuffled"],
        "mô hình T + 5 câu": READ,
    }.items():
        s = run.forward(d, 28, 12, run.learner("logistic", c, cols + more, cfg["seed"]))
        got = got.join(s.select(*K, "y", s=pl.col("s")).rename({"s": name, "y": f"y {name}"}), on=K)
    got = got.join(d.select(*K, *READ), on=K)
    for name, z in {"train": pl.col("T") < dev, "val": pl.col("T") >= val}.items():
        g = got.filter(z)
        for label in ("y mô hình T", "strict"):
            y = g[label].to_numpy().astype(int)
            for m in (
                "mô hình T",
                "mô hình T + tăng",
                "mô hình T + xáo",
                "mô hình T + 5 câu",
                "grow",
            ):
                a = score.ap(y, g[m].to_numpy())
                lines.append(
                    f"| {name} | {len(g)} | {'nổi bật' if label == 'y mô hình T' else 'chặt'} | {y.sum()} | {m} | {a:.3f} |"
                )
    open("reports/tables/s7_read.md", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "data/interim/s7_read/out/phi-4.parquet")
