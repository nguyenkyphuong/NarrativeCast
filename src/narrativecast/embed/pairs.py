"""Bộ kiểm tra S3: cặp bình luận cùng mệnh đề, trái lập trường, khác mệnh đề.

Chỉ dùng bài từ 04/2023 đến 06/2025. Thứ tự chạy:
  sample  rút tập bài, ghi bảng đơn vị vào data/interim/s3_eval/units (sau đó nhúng bằng encode)
  build   gộp cặp ứng viên từ mọi phương án, ghi các lô cho người gán
  dispute ghi các cặp hai bên bất đồng cho người gán thứ ba
  merge   gộp nhãn của các bên thành configs/embedding_pairs.csv (chỉ có id và nhãn)
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import polars as pl

from narrativecast.config import ROOT, load_config
from narrativecast.data.dataset import COLUMNS
from narrativecast.embed.encode import load_embeddings
from narrativecast.embed.units import KINDS, build_units

FIRST, LAST = "2023-04", "2025-06"
POSTS = ROOT / "configs" / "embedding_posts.csv"
PAIRS = ROOT / "configs" / "embedding_pairs.csv"
LABELS = ["S", "O", "D", "M"]  # cùng, trái, khác, vừa cùng vừa trái


def folder(cfg: dict) -> Path:
    return Path(cfg["paths"]["interim"]) / cfg["embedding"]["eval"].get("folder", "s3_eval")


def sample_posts(posts: pl.DataFrame, n: int, max_chars: int, seed: int) -> pl.DataFrame:
    """Rút số bình luận bằng nhau cho mỗi tháng phát triển."""
    month = pl.from_epoch("t").dt.strftime("%Y-%m")
    words = pl.col("text").str.split(" ").list.len()
    chars = pl.col("text").str.len_chars()
    df = posts.with_columns(month=month).filter(
        pl.col("month").is_between(pl.lit(FIRST), pl.lit(LAST)),
        pl.col("type") == 2,
        words >= 8,
        chars <= max_chars,
    )
    per_month = n // df["month"].n_unique() + 1
    parts = [
        p.sample(min(per_month, len(p)), seed=seed)
        for p in df.sort("t", "id").partition_by("month", maintain_order=True)
    ]
    return pl.concat(parts).sort("t", "id")


def locked_posts(cfg: dict, ids: pl.Series) -> pl.DataFrame:
    """Bài theo danh sách id đã khóa, lấy từ tập ứng viên và thêm cột tháng."""
    posts = pl.scan_parquet(Path(cfg["paths"]["interim"]) / "candidates" / "*.parquet")
    posts = posts.filter(pl.col("id").is_in(ids.implode())).rename({"own": "text"}).collect()
    if len(posts) != len(ids):
        raise ValueError(f"thiếu {len(ids) - len(posts)} bài của bộ kiểm tra S3")
    return posts.with_columns(pl.from_epoch("t").dt.strftime("%Y-%m").alias("month"))


def run_sample(cfg: dict) -> None:
    """Dựng lại đúng tập bài đã gán nhãn: danh sách id được khóa, không phụ thuộc bộ lọc chủ đề.

    Danh sách ban đầu do `sample_posts` rút từ tập bài của bộ lọc trước (189.691 bài).
    """
    interim = Path(cfg["paths"]["interim"])
    chosen = locked_posts(cfg, pl.read_csv(POSTS)["id"]).select(*COLUMNS, "month").sort("t", "id")
    out = folder(cfg) / "units"
    out.mkdir(parents=True, exist_ok=True)
    chosen.write_parquet(folder(cfg) / "posts.parquet")
    vocabulary = json.loads((interim / "vocabulary.json").read_text())
    for (kind,), units in (
        build_units(chosen, vocabulary).partition_by("kind", as_dict=True).items()
    ):
        units.write_parquet(out / f"{kind}.parquet")
        print(kind, len(units))


def segment_max(values: np.ndarray, starts: np.ndarray) -> np.ndarray:
    """Giá trị lớn nhất theo từng bài; `starts` là vị trí đơn vị đầu tiên của mỗi bài."""
    return np.maximum.reduceat(values, starts, axis=-1)


def load_eval(cfg: dict, model: str, kind: str, units: pl.DataFrame) -> np.ndarray:
    """Vector của tập đánh giá, đã đối chiếu với cấu hình mô hình."""
    e = cfg["embedding"]
    path = folder(cfg) / "emb" / model / kind
    return load_embeddings(path, units, e["models"][model], e["max_length"]).astype(np.float32)


class System:
    """Một phương án: mô hình × đơn vị. Điểm của hai bài là cosine lớn nhất giữa các đơn vị."""

    def __init__(self, cfg: dict, model: str, kind: str, post_ids: list[int], dim: int = 0):
        units = pl.read_parquet(folder(cfg) / "units" / f"{kind}.parquet")
        x = load_eval(cfg, model, kind, units)
        if dim:
            x = x[:, :dim]
        self.x = x / np.linalg.norm(x, axis=1, keepdims=True)
        owner = units["post_id"].to_numpy()
        self.starts = np.flatnonzero(np.r_[True, owner[1:] != owner[:-1]])
        if owner[self.starts].tolist() != post_ids:
            raise ValueError("thứ tự bài trong bảng đơn vị lệch với posts.parquet")
        self.ends = np.r_[self.starts[1:], len(owner)]

    def rows(self, i: int) -> slice:
        return slice(self.starts[i], self.ends[i])

    def unit_scores(self, i: int, j: int) -> np.ndarray:
        return self.x[self.rows(i)] @ self.x[self.rows(j)].T

    def against_all(self, i: int) -> np.ndarray:
        return segment_max((self.x[self.rows(i)] @ self.x.T).max(axis=0), self.starts)


def pool_pairs(
    scores: dict[str, np.ndarray], allowed: np.ndarray, polarity: np.ndarray, i: int, rng
) -> dict[int, str]:
    """Bài cần gán nhãn cùng bài neo i, kèm lý do được chọn (người gán không thấy lý do)."""
    picked: dict[int, str] = {}
    ranked = {}
    for name, s in scores.items():
        s = np.where(allowed, s, -np.inf)
        ranked[name] = np.argsort(-s, kind="stable")[:200]
        picked.setdefault(int(ranked[name][0]), "top")
    # Gần nghĩa theo nhiều phương án nhưng NLI cho cực trái dấu: nguồn cặp trái lập trường.
    votes = np.zeros(len(allowed))
    for r in ranked.values():
        votes[r[:50]] += 1
    near = np.argsort(-votes, kind="stable")[:40]
    gap = np.abs(polarity[near] - polarity[i])
    for j in near[np.argsort(-gap, kind="stable")[:2]]:
        picked.setdefault(int(j), "polarity")
    names = sorted(ranked)
    picked.setdefault(int(rng.choice(ranked[names[rng.integers(len(names))]][20:])), "middle")
    picked.setdefault(int(rng.choice(np.flatnonzero(allowed))), "random")
    return picked


def load_polarity(cfg: dict, n_posts: int, starts: np.ndarray, units: pl.DataFrame) -> np.ndarray:
    """Cực của bài: hiệu xác suất (ủng hộ − phản đối) của đơn vị có hiệu lớn nhất về độ lớn."""
    p = load_eval(cfg, "polarity", "opinion", units)
    d = p[:, 0] - p[:, 1]
    hi, lo = np.maximum.reduceat(d, starts), np.minimum.reduceat(d, starts)
    assert len(hi) == n_posts
    return np.where(hi > -lo, hi, lo)


def pick_anchors(posts: pl.DataFrame, n: int, rng, exclude: set[int] = frozenset()) -> list[int]:
    """Bài neo dài 80–800 ký tự, rải đều theo tháng; `exclude` là id đã dùng ở vòng trước."""
    length = posts["text"].str.len_chars().to_numpy()
    fresh = ~posts["id"].is_in(list(exclude)).to_numpy()
    eligible = np.flatnonzero((length >= 80) & (length <= 800) & fresh)
    months = posts["month"].to_numpy()
    by_month = [rng.permutation(eligible[months[eligible] == m]) for m in np.unique(months)]
    return [int(q[k]) for k in range(max(map(len, by_month))) for q in by_month if k < len(q)][:n]


def run_build(cfg: dict, size: int = 20) -> None:
    ev, base = cfg["embedding"]["eval"], folder(cfg)
    posts = pl.read_parquet(base / "posts.parquet")
    ids = posts["id"].to_list()
    rng = np.random.default_rng(cfg["seed"])
    anchors = pick_anchors(posts, ev["anchors"], rng)
    scores: dict[int, dict[str, np.ndarray]] = {i: {} for i in anchors}
    for model in ev["round1"]:
        for kind in KINDS:
            system = System(cfg, model, kind, ids)
            for i in anchors:
                scores[i][f"{model}/{kind}"] = system.against_all(i)
            if kind == "opinion":
                starts = system.starts
    units = pl.read_parquet(base / "units" / "opinion.parquet")
    polarity = load_polarity(cfg, len(ids), starts, units)
    author, root = posts["author"].to_numpy(), posts["root"].to_numpy()
    rows, seen = [], set()
    for a, i in enumerate(anchors):
        allowed = (author != author[i]) & (root != root[i])
        for j, why in pool_pairs(scores[i], allowed, polarity, i, rng).items():
            if frozenset((i, j)) not in seen:
                seen.add(frozenset((i, j)))
                rows.append((a, ids[i], ids[j], why))
    pairs = pl.DataFrame(rows, schema=["anchor", "a", "b", "source"], orient="row")
    pairs = pairs.sample(fraction=1, shuffle=True, seed=cfg["seed"]).with_row_index("i")
    out = base / "labels"
    out.mkdir(exist_ok=True)
    pairs.write_parquet(base / "pairs.parquet")
    write_batches(pairs, posts, out, size)
    print("cặp:", len(pairs), pairs["source"].value_counts(sort=True).to_dicts())


def write_batches(
    pairs: pl.DataFrame, posts: pl.DataFrame, out: Path, size: int, prefix: str = "batch"
) -> None:
    """Người gán chỉ thấy số thứ tự và hai văn bản kèm tiêu đề thread."""
    text = dict(zip(posts["id"], posts["text"], strict=True))
    title = dict(zip(posts["id"], posts["root_title"], strict=True))
    for start in range(0, len(pairs), size):
        lines = []
        for r in pairs[start : start + size].iter_rows(named=True):
            a, b = r["a"], r["b"]
            item = {"i": r["i"], "title_a": title[a], "a": text[a], "title_b": title[b]}
            lines.append(json.dumps(item | {"b": text[b]}, ensure_ascii=False))
        (out / f"{prefix}_{start // size:02d}.jsonl").write_text("\n".join(lines) + "\n")


def read_rater(path: Path, rater: str) -> pl.DataFrame:
    frames = [
        pl.read_csv(
            f, has_header=False, new_columns=["i", rater], schema_overrides=[pl.UInt32, pl.String]
        )
        for f in sorted(path.glob(f"{rater}_batch_*.csv"))
        if f.stat().st_size
    ]
    return pl.concat(frames).unique("i", keep="first")


def majority(votes: list[str | None]) -> str | None:
    """Nhãn có ít nhất hai phiếu; không đủ thì None."""
    votes = [v for v in votes if v]
    best = max(LABELS, key=votes.count)
    return best if votes.count(best) >= 2 else None


def run_dispute(cfg: dict, size: int = 60) -> None:
    """Ghi các cặp Codex và Gemini bất đồng thành lô cho Claude; không cho biết hai nhãn kia."""
    base = folder(cfg)
    pairs = pl.read_parquet(base / "pairs.parquet")
    for r in ("codex", "agy"):
        pairs = pairs.join(read_rater(base / "labels", r), on="i", how="left")
    open_ = pairs.filter(~pl.col("codex").eq_missing(pl.col("agy")))
    out = base / "disputes"
    out.mkdir(exist_ok=True)
    write_batches(open_, pl.read_parquet(base / "posts.parquet"), out, size)
    print("bất đồng:", len(open_), "/", len(pairs))


def run_merge(cfg: dict) -> None:
    base = folder(cfg)
    pairs = pl.read_parquet(base / "pairs.parquet")
    raters = ["codex", "agy", "claude"]
    for r in raters:
        where = base / ("disputes" if r == "claude" else "labels")
        if list(where.glob(f"{r}_batch_*.csv")):
            pairs = pairs.join(read_rater(where, r), on="i", how="left")
        else:
            pairs = pairs.with_columns(pl.lit(None, pl.String).alias(r))
    label = [majority([row[r] for r in raters]) for row in pairs.iter_rows(named=True)]
    pairs = pairs.with_columns(label=pl.Series(label, dtype=pl.String))
    pairs.sort("i").write_csv(PAIRS)
    print(pairs.group_by("label").len().sort("label"))
    both = pairs.drop_nulls(["codex", "agy"])
    print("codex = agy:", (both["codex"] == both["agy"]).mean(), "trên", len(both))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["sample", "build", "dispute", "merge"])
    step = ap.parse_args().step
    steps = {"sample": run_sample, "build": run_build, "dispute": run_dispute, "merge": run_merge}
    steps[step](load_config())
