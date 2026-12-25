"""Đếm thiếu có phải điểm nghẽn? (thăm dò). Phần 1: giữ ngẫu nhiên một phần tác giả rồi làm lại bài toán hướng trên
train và validation. Phần 2: bài đúng mà bộ chính bỏ sót bị rơi ở khâu nào (mẫu chấm mù)."""

import numpy as np
import polars as pl

from narrativecast.config import load_config
from narrativecast.forecast import intensity, labels, panel, score
from narrativecast.narratives.judge import merge_votes
from narrativecast.narratives.space import DAY, folder

cfg, K = load_config(), ["T", "narrative"]
end = panel.limit_of(cfg, "val")
rows, alive = panel.load(cfg, "val")
print(rows.columns)
full = labels.Views(rows, alive)
base = pl.concat(
    [
        intensity.everyone(full, T, cfg["forecast"]).select(*K, big="n28")
        for T in full.times
        if T < end
    ]
)
authors = rows["author"].unique().sort().to_numpy()
sem = pl.read_parquet(panel.file_of(cfg, "test", "sem")).select(*K, "hard_long")
for h in (28, 14, 7):
    for keep in (1.0, 0.75, 0.5, 0.25):
        aucs = []
        for seed in range(1 if keep == 1 else 4):
            rng = np.random.default_rng(seed)
            some = authors[rng.random(len(authors)) < keep]
            views = (
                labels.Views(rows.filter(pl.col("author").is_in(some)), alive) if keep < 1 else full
            )
            times = labels.origins_with_labels(views.times, h, end)
            d = pl.concat(
                [
                    intensity.everyone(views, T, cfg["forecast"])
                    .select(*K, "n28")
                    .join(intensity.outcomes(views, T, h), on=K)
                    for T in times
                ]
            )
            # Lịch sử dài lấy từ số đếm 28 ngày của mọi origin trước, cùng mẫu tác giả.
            d = d.sort("narrative", "T").with_columns(
                long=pl.col("n28").rolling_mean(48, min_samples=1).over("narrative")
            )
            d = d.join(base, on=K).sort(K)
            w, n, c, l = (d[k].to_numpy().astype(float) for k in ("T", "n28", "count", "long"))
            code = np.unique(w, return_inverse=True)[1]
            share = lambda v, code=code: v / np.maximum(np.bincount(code, v), 1e-9)[code]  # noqa: E731
            z = d["big"].to_numpy() >= 3  # cùng tập narrative cho mọi mức giữ
            up = (share(c) > share(n)).astype(int)
            s = np.log(share(l + 0.1)) - np.log(share(n + 0.1))
            aucs.append(score.auc(up[z], s[z]))
        print(
            f"h={h} giữ {keep:.0%} tác giả: AUC về trung bình {np.mean(aucs):.3f} (sd {np.std(aucs):.3f})"
        )

out = folder(cfg) / "audit_match"
d = (
    pl.read_parquet(out / "sample.parquet")
    .with_columns(pl.col("i").cast(pl.Int64))
    .join(merge_votes(out, ["codex", "claude"]), on="i")
)
d = d.drop_nulls(["codex", "claude"]).filter((pl.col("codex") == "S") & (pl.col("claude") == "S"))
p = pl.read_parquet("data/interim/s6b/second_panel.parquet").select(
    "T", "post_id", "near", got="narrative"
)
d = d.join(p, on=["T", "post_id"], how="left").filter(pl.col("part") == "chỉ thứ hai")
why = (
    pl.when(pl.col("near") < 0)
    .then(pl.lit("ngoài bán kính"))
    .when(pl.col("near") == pl.col("narrative"))
    .then(pl.lit("đúng narrative nhưng LLM loại"))
    .when(pl.col("got") >= 0)
    .then(pl.lit("đã gán narrative khác"))
    .otherwise(pl.lit("gần narrative khác, LLM loại"))
)
print(d.with_columns(why=why).group_by("why", "young").len().sort("why"))
