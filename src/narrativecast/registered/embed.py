"""Vector cho bài mới, cùng hai mô hình và cách cắt với S3 (đơn vị: cả bài).

python -m narrativecast.registered.embed units <thư mục ra>   # chia đôi cho hai GPU
python -m narrativecast.registered.embed check              # so với kho cũ
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import polars as pl

from narrativecast.config import load_config
from narrativecast.embed.encode import known_vectors, spec_hash
from narrativecast.embed.units import text_hash
from narrativecast.registered.collect import HOME, month_of

CONTROL = 300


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
    """Văn bản chưa có vector, cộng CONTROL bài 01–20/12 đã có vector khóa để đo độ lệch máy."""
    cfg = load_config()
    have = set().union(*(known(cfg, role) for role in ("main", "leak_check")))
    table = units().unique("hash", maintain_order=True).filter(~pl.col("hash").is_in(list(have)))
    old = pl.read_parquet(cfg["paths"]["processed"] / "units/comment.parquet")
    old = old.filter(pl.col("month") == "2026-12").sample(CONTROL, seed=cfg["seed"])
    table = pl.concat([table, old.select(table.columns).cast(dict(table.schema))])
    for k in range(2):
        (out / f"units{k}").mkdir(parents=True)
        part = table.gather_every(2, k).drop("post_id")
        part.write_parquet(out / f"units{k}/comment.parquet")
    print("văn bản cần nhúng:", len(table))


def known(cfg: dict, role: str) -> dict[str, np.ndarray]:
    """Mã băm văn bản → vector đã nhúng ở data/registered/emb."""
    e, out = cfg["embedding"], {}
    name, kind = e["chosen"][role].split("/")
    mine = spec_hash(e["models"][name], e["max_length"])
    for folder in sorted((HOME / "emb").glob(f"*/{name}/{kind}")):
        for f in folder.glob("*.npy"):
            out |= known_vectors(f.with_suffix(""), mine)
    return out


def check() -> None:
    """Mô hình có cùng trọng số với kho cũ không, và vector của bài đối chứng lệch bao nhiêu."""
    cfg = load_config()
    for role in ("main", "leak_check"):
        name, kind = cfg["embedding"]["chosen"][role].split("/")
        old = cfg["paths"]["embeddings"] / name / kind / "2026-12"
        a = json.loads(old.with_suffix(".json").read_text())
        for f in (HOME / "emb").glob(f"*/{name}/{kind}/*.json"):
            b = json.loads(f.read_text())
            if a["weights_sha256"] != b["weights_sha256"]:
                raise ValueError(f"khác trọng số: {f}")
            print(name, "cùng trọng số;", b["device"], b["dtype"], "| cũ:", a["device"], a["dtype"])
        first, now = known_vectors(old, a["spec_hash"]), known(cfg, role)
        both = [h for h in now if h in first]
        if both:
            x, y = (np.stack([d[h] for h in both]).astype(np.float32) for d in (first, now))
            print(
                name, len(both), "đối chứng, cosine nhỏ nhất", round(float((x * y).sum(1).min()), 5)
            )


def vectors(posts: list[int], role: str) -> np.ndarray:
    """Vector float32 theo thứ tự `posts`; báo lỗi nếu mô hình khác bản đã khóa hoặc thiếu bài."""
    have, table = known(load_config(), role), units()
    row = dict(zip(table["post_id"], table["hash"], strict=True))
    return np.stack([have[row[p]] for p in posts]).astype(np.float32)


if __name__ == "__main__":
    if sys.argv[1] == "check":
        check()
    else:
        write(Path(sys.argv[2]))
