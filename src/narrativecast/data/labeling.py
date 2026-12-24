"""Lấy mẫu, đóng gói văn bản và gộp phiếu cho việc gán nhãn chủ đề."""

from __future__ import annotations

import json
from pathlib import Path

import polars as pl

RATERS = ("claude", "agy", "codex")  # ba họ mô hình: Anthropic, Google (agy), OpenAI


def guard(folder: Path, sample: pl.DataFrame) -> None:
    """Phiếu gán nối với bài qua số thứ tự i: đã có phiếu thì không được đổi mẫu bên dưới."""
    if not any(folder.glob("*_batch_*.csv")):
        return
    old = folder / "sample.parquet"
    if not old.exists() or not pl.read_parquet(old, columns=["i", "id"]).equals(
        sample.select("i", "id")
    ):
        raise ValueError(f"{folder} đã có phiếu của một mẫu khác: dùng thư mục mới")


def write_batches(sample: pl.DataFrame, folder: Path, size: int, seed: int) -> None:
    """Xáo trộn rồi ghi batch_*.jsonl; người gán nhãn chỉ thấy số thứ tự, không thấy tầng mẫu."""
    folder.mkdir(parents=True, exist_ok=True)
    sample = sample.sample(fraction=1, shuffle=True, seed=seed).with_row_index("i")
    guard(folder, sample)
    sample.write_parquet(folder / "sample.parquet")
    for start in range(0, len(sample), size):
        lines = [
            json.dumps(
                {
                    "i": r["i"],
                    "title": r["root_title"][:200],
                    "parent": r["parent_text"][:350],
                    "text": r["own"][:1200],
                },
                ensure_ascii=False,
            )
            for r in sample[start : start + size].iter_rows(named=True)
        ]
        path = folder / f"batch_{start // size:02d}.jsonl"
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def read_labels(folder: Path, rater: str) -> pl.DataFrame:
    """Gộp nhãn của một bên gán: cột i và cột mang tên bên đó."""
    files = [f for f in sorted(folder.glob(f"{rater}_batch_*.csv")) if f.stat().st_size]
    parts = [
        pl.read_csv(
            f, has_header=False, new_columns=["i", rater], schema_overrides=[pl.UInt32, pl.Int8]
        )
        for f in files
    ]
    votes = pl.concat(parts).unique().sort("i")
    if not votes[rater].is_in([0, 1]).all():
        raise ValueError(f"{folder}: {rater} có phiếu khác 0 và 1, hoặc bỏ trống")
    if votes["i"].is_duplicated().any():
        raise ValueError(f"{folder}: {rater} có hai phiếu trái nhau cho cùng một bài")
    return votes


def gather(folder: Path) -> pl.DataFrame:
    """Phiếu của cả ba bên cho mọi bài trong mẫu: i và ba cột phiếu; thiếu phiếu thì báo lỗi."""
    df = pl.read_parquet(folder / "sample.parquet", columns=["i"])
    for r in RATERS:
        votes = read_labels(folder, r)
        if n := len(votes.join(df, on="i", how="anti")):
            raise ValueError(f"{folder}: {r} có {n} phiếu cho bài không nằm trong mẫu")
        df = df.join(votes, on="i", how="left")
    if n := df.select(pl.any_horizontal(pl.col(r).is_null() for r in RATERS).sum()).item():
        raise ValueError(f"{folder}: {n} bài chưa đủ ba phiếu")
    return df


def majority(votes: pl.DataFrame) -> pl.Series:
    """Nhãn đa số của ba bên."""
    return votes.select((pl.sum_horizontal(RATERS) >= 2).cast(pl.Int8).alias("y")).to_series()
