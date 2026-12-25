"""Ngữ nghĩa giúp khi nào? Độ lệch Poisson giảm được của V3 so với C336 theo tuổi và số tác giả. train|val|test (test: H6, mở một lần, docs/s6b_log.md)"""

import json
import sys

import numpy as np
import polars as pl

from narrativecast.config import load_config
from narrativecast.forecast import final, intensity, labels, panel, score
from narrativecast.narratives.space import DAY, epoch

cfg, stage, K = load_config(), sys.argv[1], ["T", "narrative"]
views, limit = labels.Views(*panel.load(cfg, stage)), panel.limit_of(cfg, stage)
file = "data/interim/s6b/intensity_val.parquet"
if stage != "val":
    file = panel.file_of(cfg, stage, "intensity")
if stage == "test" and final.digest(file) != json.loads(final.TICKET.read_text())["intensity"]:
    raise SystemExit("λ̂ khác bản đã niêm phong")
lam = pl.read_parquet(file)
now = []
for T in views.times:
    v = views.past(T)
    f = v.t >= T - 28 * DAY
    n = labels.distinct(v.k[f], v.author[f], len(v.ids))
    now.append(pl.DataFrame({"T": T, "narrative": v.ids, "age": (T - v.born) / DAY, "n": n}))
now = pl.concat(now)
for h in (28, 14, 7):
    first = {"train": 0, "val": cfg["data"]["dev_end_epoch"]}
    first = first.get(stage, epoch(cfg["forecast"]["test_first"]))
    times = [T for T in labels.origins_with_labels(views.times, h, limit) if T >= first]
    y = pl.concat([intensity.outcomes(views, T, h) for T in times])
    d = lam.filter(pl.col("h") == h).pivot("model", index=K, values="m")
    d = y.join(d, on=K).join(now, on=K).sort(K)
    dev = {m: intensity.deviance(d["count"].to_numpy(), d[m].to_numpy()) for m in ("C336", "V3")}
    w, age, n = d["T"].to_numpy(), d["age"].to_numpy(), d["n"].to_numpy()
    young, aged = (age >= 28) & (age < 84), age >= 182
    groups = {"mọi": age >= 0, "<28 ngày": age < 28, "28–84": young, "84–182": (age >= 84) & (age < 182),
              "≥182": aged, "0–2 tác giả": n <= 2, "≥3 tác giả": n >= 3}  # fmt: skip

    def cut(i, g):
        i = np.arange(len(w))[i]
        i = i[g[i]]
        return 1 - dev["V3"][i].sum() / dev["C336"][i].sum()

    print(f"== {stage} h={h}")
    for name, g in groups.items():
        r = [score.interval(lambda i, g=g: cut(i, g), w, k, 1000, 0) for k in (4, 8)]
        print(
            f"{name:12s} {g.sum():5d} hàng  giảm {cut(slice(None), g):+.3f}  "
            + "  ".join(f"{a:+.3f}..{b:+.3f}" for a, b in r)
        )
    r = [score.interval(lambda i: cut(i, young) - cut(i, aged), w, k, 1000, 0) for k in (4, 8)]
    print(
        f"TRẺ − GIÀ {cut(slice(None), young) - cut(slice(None), aged):+.3f}  "
        + "  ".join(f"{a:+.3f}..{b:+.3f}" for a, b in r)
    )
