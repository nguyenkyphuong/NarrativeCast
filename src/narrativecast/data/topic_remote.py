"""Đóng gói việc lọc chủ đề để chạy trên GPU thuê, rồi nhập kết quả về.

`export` thay id bài và id thread bằng số thứ tự (giữ nguyên thứ tự id và phần dư chia 4 của thread,
vì mã lọc dùng hai thứ đó), chỉ gửi các cột bộ lọc cần. `import` đổi số thứ tự về id thật.
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

import polars as pl

from narrativecast.config import ROOT, load_config
from narrativecast.data.topic import input_hash

COLUMNS = ["id", "t", "root", "own", "parent_text", "root_title"]


def id_map(folder: Path) -> pl.DataFrame:
    """Hai cột id, n; n tăng theo id."""
    ids = pl.scan_parquet(folder / "*.parquet").select("id").collect().sort("id")
    return ids.with_columns(n=pl.int_range(pl.len(), dtype=pl.Int64))


def renumber(df: pl.DataFrame, ids: pl.DataFrame, roots: pl.DataFrame | None = None):
    before = len(df)
    df = df.join(ids, on="id", maintain_order="left").with_columns(id="n").drop("n")
    if roots is not None:
        df = df.join(roots, on="root", maintain_order="left").with_columns(root="n").drop("n")
    if len(df) != before:
        raise ValueError(f"{before - len(df)} bài không có trong tập ứng viên")
    return df


def run_export(out: Path) -> None:
    cfg = load_config()
    interim = cfg["paths"]["interim"]
    ids = id_map(interim / "candidates")
    roots = pl.scan_parquet(interim / "candidates" / "*.parquet").select("root").unique()
    roots = roots.collect().sort("root")
    roots = roots.with_columns(n=pl.int_range(pl.len(), dtype=pl.Int64) * 4 + pl.col("root") % 4)
    (out / "data/interim/candidates").mkdir(parents=True)
    (out / "configs").mkdir()
    for f in sorted((interim / "candidates").glob("*.parquet")):
        df = pl.read_parquet(f, columns=COLUMNS)
        new = renumber(df, ids, roots)
        new.write_parquet(out / "data/interim/candidates" / f.name, compression_level=9)
    renumber(pl.read_csv(ROOT / cfg["topic"]["labels"]), ids).write_csv(
        out / cfg["topic"]["labels"]
    )
    for name in cfg["topic"]["eval_old"]:  # mẫu cũ có thể chứa bài không phải ứng viên
        old = pl.read_csv(ROOT / name).join(ids, on="id", how="semi")
        renumber(old, ids).write_csv(out / name)
    shutil.copy(ROOT / "configs/default.yaml", out / "configs")


def check_texts(folder: Path, back: pl.DataFrame) -> None:
    """Điểm phải gắn đúng bài: mã băm văn bản do máy thuê tính phải khớp với bài trên máy này."""
    for f in sorted((folder / "data/interim/topic_raw").glob("*.parquet")):
        got = pl.read_parquet(f, columns=["id", "h"]).join(back, on="id").select("h", id="real")
        texts = pl.read_parquet(load_config()["paths"]["interim"] / "candidates" / f.name)
        mine = texts.select("id", mine=input_hash(texts))
        both = got.join(mine, on="id")
        if len(both) != len(texts) or not both["h"].equals(both["mine"], check_names=False):
            raise ValueError(f"Tập ứng viên đã đổi từ lúc gửi đi: {f.name}")


def run_import(folder: Path) -> None:
    """Chép kết quả từ máy thuê vào data/interim, đổi về id thật."""
    interim = load_config()["paths"]["interim"]
    back = id_map(interim / "candidates").rename({"id": "real", "n": "id"})
    check_texts(folder, back)
    for name in ("topic_raw", "topic_scores"):
        shutil.rmtree(interim / name, ignore_errors=True)
    shutil.rmtree(interim / "topic_model", ignore_errors=True)
    for f in sorted((folder / "data/interim").rglob("*")):
        if f.is_dir():
            continue
        target = interim / f.relative_to(folder / "data/interim")
        target.parent.mkdir(parents=True, exist_ok=True)
        table = f.suffix in {".parquet", ".csv"}
        df = pl.read_parquet(f) if f.suffix == ".parquet" else pl.read_csv(f) if table else None
        if df is None or "id" not in df.columns:
            shutil.copy(f, target)
            continue
        new = df.join(back, on="id", maintain_order="left").with_columns(id="real").drop("real")
        if len(new) != len(df):
            raise ValueError(f"Số thứ tự lạ trong {f.name}")
        new.write_parquet(target) if f.suffix == ".parquet" else new.write_csv(target)
    for f in (folder / "reports/tables").glob("*.md"):
        shutil.copy(f, load_config()["paths"]["tables"] / f.name)


if __name__ == "__main__":
    {"export": run_export, "import": run_import}[sys.argv[1]](Path(sys.argv[2]))
