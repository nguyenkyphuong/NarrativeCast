"""S6b: dựng mọi λ̂ (số đếm và V1–V4) cho giai đoạn val bằng mã của S6 → data/interim/s6b/intensity_val.parquet"""

from concurrent.futures import ProcessPoolExecutor

import polars as pl

from narrativecast.config import load_config
from narrativecast.forecast import features, labels, panel
from narrativecast.forecast.intensity import MODELS, contents, everyone, one, outcomes

if __name__ == "__main__":
    cfg, stage = load_config(), "val"
    limit, rule = panel.limit_of(cfg, stage), cfg["forecast"]
    views = labels.Views(*panel.load(cfg, stage))
    sem = pl.read_parquet(panel.file_of(cfg, "test", "sem")).filter(pl.col("T") < limit)
    x = pl.concat([everyone(views, T, rule) for T in views.times if T < limit])
    x = x.join(sem, on=["T", "narrative"], how="inner")
    x = x.join(contents(cfg, stage), on=["T", "narrative"], how="inner").sort("T", "narrative")
    print(x["T"].n_unique(), "origin", len(x), "hàng", flush=True)
    tx, jobs = features.TIERS["TX"], []
    for h in rule["horizons"]:
        times = labels.origins_with_labels(views.times, h, limit)
        y = pl.concat([outcomes(views, T, h) for T in times])
        jobs += [(x, y, h, tx, k, f"TX {k}", cfg["seed"]) for k in ("poisson", "boosting")]
        jobs += [(x, y, h, tx + cols, kind, v, cfg["seed"]) for v, (kind, cols) in MODELS.items()]
    with ProcessPoolExecutor(4) as pool:
        got = pl.concat(pool.map(one, jobs))
    got.write_parquet("data/interim/s6b/intensity_val.parquet")
    old = pl.read_parquet(panel.file_of(cfg, "test", "intensity"))
    both = got.join(old, on=["T", "narrative", "model", "h"], suffix="_old")
    print("đối chiếu bản niêm phong:", len(both), (both["m"] - both["m_old"]).abs().max())
