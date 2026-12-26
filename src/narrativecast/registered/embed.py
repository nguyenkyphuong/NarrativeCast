"""Vector cho bài mới, cùng hai mô hình và cách cắt với S3 (đơn vị: cả bài).

python -m narrativecast.registered.embed units <thư mục ra>   # chia đôi cho hai GPU
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import polars as pl

from narrativecast.config import load_config
from narrativecast.embed.encode import known_vectors, spec_hash
from narrativecast.embed.units import text_hash
from narrativecast.registered.collect import HOME, month_of


def units() -> pl.DataFrame:
    """Mọi ứng viên: nhúng trước khi biết bài nào đúng chủ đề, để không phải chờ bộ lọc."""
    d = pl.read_parquet(HOME / "candidates.parquet", columns=["id", "t", "own"])
    text = [" ".join(x.split()) for x in d["own"].to_list()]
    return pl.DataFrame(
        {
            "post_id": d["id"],
            "month": [month_of(t) for t in d["t"].to_list()],
            "kind": "comment",
            "k": 0,
            "text": text,
            "hash": [text_hash(x) for x in text],
        }
    ).sort("month", "post_id")


def write(out: Path) -> None:
    table = units().unique("hash", maintain_order=True)
    for k in range(2):
        (out / f"units{k}").mkdir(parents=True)
        part = table.gather_every(2, k).drop("post_id")
        part.write_parquet(out / f"units{k}/comment.parquet")
    print("văn bản cần nhúng:", len(table))


def vectors(posts: list[int], role: str) -> np.ndarray:
    """Vector float32 theo thứ tự `posts`; báo lỗi nếu mô hình khác bản đã khóa hoặc thiếu bài."""
    cfg = load_config()
    e = cfg["embedding"]
    name, kind = e["chosen"][role].split("/")
    mine, known = spec_hash(e["models"][name], e["max_length"]), {}
    for folder in sorted((HOME / "emb").glob(f"*/{name}/{kind}")):
        for f in folder.glob("*.npy"):
            known |= known_vectors(f.with_suffix(""), mine)
    table = units()
    row = dict(zip(table["post_id"], table["hash"], strict=True))
    return np.stack([known[row[p]] for p in posts]).astype(np.float32)


if __name__ == "__main__":
    write(Path(sys.argv[2]))
