"""Lấy mẫu, đóng gói văn bản và gộp phiếu cho việc gán nhãn chủ đề.

  python -m narrativecast.data.labeling tie <thư mục>

ghi tie.jsonl: các bài hai bên đầu trái nhau mà bên thứ ba chưa gán. Khi hai bên đã trùng nhau thì
phiếu thứ ba không đổi được đa số, nên chỉ cần hỏi phần này."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import polars as pl

RATERS = ("claude", "agy", "codex")  # codex: họ GPT; phiếu phân xử nằm ở codex_batch_tie.csv
TIE = "codex_batch_tie.csv"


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
    if votes["i"].is_duplicated().any():
        raise ValueError(f"{folder}: {rater} có hai phiếu trái nhau cho cùng một bài")
    return votes


def gather(folder: Path) -> pl.DataFrame:
    """Mọi phiếu của ba bên: i, ba cột phiếu, `tie` = phiếu codex chỉ được hỏi để phân xử."""
    df = pl.read_parquet(folder / "sample.parquet", columns=["i"])
    empty = pl.DataFrame(schema={"i": pl.UInt32, "codex": pl.Int8})
    for r in RATERS:
        has = any(f.stat().st_size for f in folder.glob(f"{r}_batch_*.csv"))
        df = df.join(read_labels(folder, r) if has or r != "codex" else empty, on="i", how="left")
    asked = []
    if (folder / TIE).exists():
        asked = [int(r.split(",")[0]) for r in (folder / TIE).read_text().split()]
    return df.with_columns(tie=pl.col("i").is_in(asked))


def majority(votes: pl.DataFrame) -> pl.Series:
    """Nhãn đa số của ba bên; hai phiếu trùng nhau là đủ, còn lại thì báo lỗi."""
    ones = votes.select(pl.sum_horizontal(RATERS)).to_series()
    cast = votes.select(pl.sum_horizontal(pl.col(r).is_not_null() for r in RATERS)).to_series()
    settled = (ones >= 2) | (cast - ones >= 2)
    if not settled.all():
        raise ValueError(f"{(~settled).sum()} bài chưa đủ phiếu để có đa số")
    return (ones >= 2).cast(pl.Int8).alias("y")


def independent(votes: pl.DataFrame, a: str, b: str) -> pl.DataFrame:
    """Bài dùng để tính đồng thuận a–b: bỏ phiếu phân xử, vì chúng chỉ gồm bài khó."""
    known = votes.filter(pl.col(a).is_not_null() & pl.col(b).is_not_null())
    return known.filter(~pl.col("tie")) if "codex" in (a, b) else known


def write_tie(folder: Path, seed: int = 42) -> None:
    """Bài cần phân xử, trộn thêm số bài tương đương mà hai bên đã trùng nhau làm đối chứng."""
    votes = gather(folder).filter(pl.col("codex").is_null())
    if votes.null_count().select("claude", "agy").sum_horizontal().item():
        raise ValueError("claude và agy phải gán xong trước")
    split = votes.filter(pl.col("claude") != pl.col("agy"))
    same = votes.filter(pl.col("claude") == pl.col("agy"))
    # Đối chứng chia đều hai nhãn để người phân xử không thấy một phía lấn át.
    half = [same.filter(pl.col("claude") == v) for v in (0, 1)]
    controls = [h.sample(min(len(h), (len(split) + 1) // 2), seed=seed) for h in half]
    pick = pl.concat([split, *controls])["i"].sample(fraction=1, shuffle=True, seed=seed)
    lines = {}
    for f in sorted(folder.glob("batch_*.jsonl")):
        for line in f.read_text(encoding="utf-8").splitlines():
            lines[json.loads(line)["i"]] = line
    (folder / "tie.jsonl").write_text("\n".join(lines[i] for i in pick) + "\n", encoding="utf-8")
    print(f"{len(split)} bài cần phân xử, {len(pick) - len(split)} bài đối chứng")


if __name__ == "__main__":
    write_tie(Path(sys.argv[2]))
