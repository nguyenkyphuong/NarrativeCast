"""Bộ gán hai tự đoán đợt tăng của chính nó được tới đâu (test, h = 28, nhãn cùng thước)?

Điểm là −n (n nhỏ thì dễ tăng). Con số được dẫn ở docs/09_forecast.md.
"""

import polars as pl
from sklearn.metrics import roc_auc_score

from narrativecast.config import load_config
from narrativecast.narratives.space import epoch
from narrativecast.registered import score

cfg = load_config()
rows = score.old_rows(cfg)
done = score.forecasts().filter((pl.col("model") == "đủ") & (pl.col("label") >= 0))
second = pl.read_parquet(cfg["paths"]["interim"] / "s6b/second_panel.parquet")["T"].unique()
first = epoch(cfg["forecast"]["test_first"])
times = [t for t in sorted(done["T"].unique()) if t >= first and t in set(second)]
d = pl.concat([score.outcomes(cfg, t, rows.filter(pl.col("T") == t), rows) for t in times])
d = d.filter((pl.col("n28") >= 3) & (pl.col("n2") >= 3) & (pl.col("y2") >= 0))
up = roc_auc_score(d["y2"] == 2, -d["n2"])
print(f"{len(d)} hàng, AUC tăng {up:.2f}, AUC giảm {roc_auc_score(d['y2'] == 0, d['n2']):.2f}")
