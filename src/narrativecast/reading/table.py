"""Bảng việc: mỗi dòng một (T, narrative) với các bài đã xác nhận trong 28 ngày trước T.

Chạy: python -m narrativecast.reading.table → data/interim/s7_read/todo.parquet
Chỉ gửi văn bản lên GPU; khóa (T, narrative) nằm ở keys.parquet trên máy.
"""

from __future__ import annotations

from pathlib import Path

import polars as pl

from narrativecast.config import load_config
from narrativecast.forecast import panel
from narrativecast.forecast.extra import registry
from narrativecast.narratives.build import texts
from narrativecast.narratives.space import DAY, epoch

FIRST = "2024-07-01"  # kiến thức của phi-4 dừng ở 06/2024
POSTS, CHARS = 12, 350
QUESTIONS = {
    "grow": "Over the next four weeks, will clearly more people make this claim than in the "
    "past four weeks?",
    "event": "Do these comments point to a specific upcoming event, release or deadline that "
    "could bring this claim up again soon?",
    "trigger": "Are these comments mostly reacting to one specific recent release, event or "
    "news story?",
    "dispute": "Do software developers strongly disagree with each other about this claim?",
    "broad": "Does this claim matter to the daily work of most software developers?",
}


def build(cfg: dict) -> pl.DataFrame:
    first = epoch(FIRST)
    d = pl.read_parquet(panel.file_of(cfg, "test", "panel")).filter(
        (pl.col("T") >= first) & (pl.col("t") < pl.col("T")) & (pl.col("narrative") >= 0)
        & (pl.col("t") >= pl.col("T") - 28 * DAY)
    )  # fmt: skip
    # Mỗi người một bài, mới nhất trước; đúng thông tin có tại T.
    d = d.sort("T", "narrative", "t", descending=[False, False, True])
    d = d.unique(["T", "narrative", "author"], keep="first", maintain_order=True)
    d = d.group_by("T", "narrative", maintain_order=True).agg(
        pl.col("post_id").head(POSTS), people=pl.len()
    )
    reg = registry(cfg, True)
    said = texts(cfg, {i for x in d["post_id"].to_list() for i in x}, cfg["data"]["end_epoch"])
    posts = [
        "\n".join(f"- {' '.join(said[i][1].split())[:CHARS]}" for i in x)
        for x in d["post_id"].to_list()
    ]
    return d.with_columns(
        title=pl.Series([reg.claims[i] for i in d["narrative"].to_list()]),
        post=pl.Series(posts),
        claims=pl.Series([list(QUESTIONS.values())] * len(d)),
    ).with_row_index("i")


if __name__ == "__main__":
    cfg = load_config()
    out = Path(cfg["paths"]["interim"]) / "s7_read"
    out.mkdir(parents=True, exist_ok=True)
    d = build(cfg)
    d.select("i", "T", "narrative", "people").write_parquet(out / "keys.parquet")
    d.select("i", "title", "post", "claims").write_parquet(out / "todo.parquet")
    print(len(d), "narrative-tuần; ký tự trung bình", round(d["post"].str.len_chars().mean()))
