"""Ghép ứng viên với điểm chủ đề thành tập văn bản cuối `data/processed/topic.parquet`."""

from __future__ import annotations

from pathlib import Path

import polars as pl

from narrativecast.config import load_config
from narrativecast.data.topic import load_threshold

COLUMNS = [
    "id",
    "type",
    "t",
    "author",
    "root",
    "parent",
    "root_title",
    "text",
    "quote",
    "topic_score",
]


def drop_repeats(df: pl.DataFrame, min_chars: int = 40) -> pl.DataFrame:
    """Bỏ bản lặp nguyên văn của cùng tác giả, giữ bản đăng đầu tiên.

    Chỉ nhìn về quá khứ: một bài bị bỏ khi đã có bản giống hệt đăng trước đó. Bản giống nhau của
    tác giả khác được giữ, vì đó là bằng chứng nhiều người cùng nói.
    """
    norm = pl.col("text").str.to_lowercase().str.replace_all(r"\s+", " ")
    df = df.sort("t", "id").with_columns(_n=norm)
    first = pl.col("id").cum_count().over("author", "_n") == 1
    return df.filter(first | (pl.col("_n").str.len_chars() < min_chars)).drop("_n")


def build(cand: pl.DataFrame, scores: pl.DataFrame, threshold: float) -> pl.DataFrame:
    df = cand.join(scores, on="id").filter(pl.col("topic_score") >= threshold)
    return drop_repeats(df.rename({"own": "text"})).select(COLUMNS)


def run() -> None:
    cfg = load_config()
    interim = Path(cfg["paths"]["interim"])
    cand = pl.scan_parquet(interim / "candidates" / "*.parquet").drop("parent_text")
    scores = pl.scan_parquet(interim / "topic_scores" / "*.parquet")
    keep = scores.filter(pl.col("topic_score") >= load_threshold(cfg)).collect().unique("id")
    df = build(
        cand.filter(pl.col("id").is_in(keep["id"].implode())).collect().unique("id"),
        keep,
        load_threshold(cfg),
    )
    out = Path(cfg["paths"]["processed"])
    out.mkdir(parents=True, exist_ok=True)
    df.write_parquet(out / "topic.parquet")
    print(
        "văn bản:",
        len(df),
        "| tác giả:",
        df["author"].n_unique(),
        "| thread:",
        df["root"].n_unique(),
    )


if __name__ == "__main__":
    run()
