"""Lấy mẫu và đóng gói văn bản cho việc gán nhãn chủ đề."""

from __future__ import annotations

import json
from pathlib import Path

import polars as pl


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
    files = sorted(folder.glob(f"{rater}_batch_*.csv"))
    parts = [
        pl.read_csv(
            f, has_header=False, new_columns=["i", rater], schema_overrides=[pl.UInt32, pl.Int8]
        )
        for f in files
    ]
    votes = pl.concat(parts).unique().sort("i")
    if votes["i"].is_duplicated().any():
        raise ValueError(f"{folder}: {rater} có hai phiếu trái nhau cho cùng một bài")
    return votes
