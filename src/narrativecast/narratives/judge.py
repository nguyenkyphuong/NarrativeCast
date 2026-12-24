"""Viết mệnh đề và chấm chất lượng kho: chuẩn bị lô cho LLM, gộp phiếu, tính cổng G2.

LLM chỉ đọc kết quả của kho; không gì ở đây quay lại việc gán, gộp hay đếm.
"""

from __future__ import annotations

import json
from collections.abc import Sequence
from pathlib import Path

import numpy as np
import polars as pl

from narrativecast.narratives.space import DAY, read_rater, write_batches
from narrativecast.narratives.store import Batch, Snapshot


def evidence(snapshot: Snapshot, past: Batch, size: int) -> dict[int, np.ndarray]:
    """Vị trí trong `past` của các bài làm bằng chứng, gần tâm trước; chỉ bài đăng trước T.

    Mỗi tác giả một bài. Một nửa là các bài gần tâm nhất, nửa còn lại rải đều tới rìa, để câu mệnh
    đề đúng với cả nhóm chứ không chỉ với phần lõi.
    """
    if len(past) and int(past.t.max()) >= snapshot.T:
        raise ValueError("bằng chứng phải đăng trước T")
    at, out = snapshot.assign(past.z), {}
    for k, i in enumerate(snapshot.ids):
        rows = np.flatnonzero(at == i)
        rows = rows[np.argsort(-(past.z[rows] @ snapshot.centers[k]), kind="stable")]
        _, first = np.unique(past.author[rows], return_index=True)
        rows = rows[np.sort(first)]
        if len(rows) > size:
            core, rest = size // 2, size - size // 2
            spread = np.linspace(core, len(rows) - 1, rest).round().astype(int)
            rows = rows[np.r_[np.arange(core), spread]]
        out[int(i)] = rows
    return out


def write_groups(
    groups: Sequence[tuple[str, int, np.ndarray]], text: dict[int, str], out: Path, size: int = 10
) -> pl.DataFrame:
    """Lô để viết mệnh đề. `groups`: (nguồn, mã narrative, id các bài bằng chứng)."""
    rows = [
        {"i": i, "posts": [text[int(p)][:600] for p in posts]}
        for i, (_, _, posts) in enumerate(groups)
    ]
    write_batches(rows, out, size)
    table = pl.DataFrame(
        {
            "g": range(len(groups)),
            "source": [g[0] for g in groups],
            "narrative": [g[1] for g in groups],
            "evidence": [[int(p) for p in g[2]] for g in groups],
        }
    )
    table.write_parquet(out / "groups.parquet")
    return table


def read_lines(out: Path, prefix: str) -> dict[int, dict]:
    files = sorted(out.glob(f"{prefix}_batch_*.jsonl"))
    lines = [x for f in files for x in f.read_text().splitlines() if x.strip()]
    return {int(r["i"]): r for r in map(json.loads, lines)}


def best_claim(claims: Sequence[str], votes: Sequence[str]) -> tuple[str, float]:
    """Câu được nhiều bài bằng chứng khẳng định nhất (hòa: câu viết trước) và tỉ lệ bài đỡ nó."""
    share = [
        float(np.mean([len(v) > c and v[c] == "S" for v in votes])) if votes else 0.0
        for c in range(len(claims))
    ]
    best = int(np.argmax(share))
    return claims[best].strip(), share[best]


def read_support(out: Path) -> dict[int, tuple[str, float]]:
    claims, votes = read_lines(out, "claims"), read_lines(out, "support")
    if missing := sorted(set(claims) ^ set(votes)):
        raise ValueError(f"nhóm thiếu câu hoặc thiếu lượt chấm: {missing[:10]}")
    return {i: best_claim(claims[i]["claims"], votes[i]["votes"]) for i in claims}


def read_claims(out: Path) -> dict[int, str]:
    return {i: c for i, (c, _) in read_support(out).items()}


def sample_posts(
    snapshot: Snapshot,
    batch: Batch,
    used: set[int],
    n: int,
    rng: np.random.Generator,
    least: float | None = None,
) -> list[tuple[int, int, float, float]]:
    """(id bài, mã narrative, cosine, cách biệt) rút đều trên mọi lượt gán.

    `least` khác None: rút cả bài dưới bán kính, để vẽ độ đúng theo cosine khi chỉnh ngưỡng.
    """
    s = batch.z @ snapshot.centers.T
    order = np.argsort(-s, axis=1, kind="stable")
    top = s[np.arange(len(s)), order[:, 0]]
    gap = top - s[np.arange(len(s)), order[:, 1]]
    if least is None:
        ok = snapshot.assign(batch.z) >= 0
    else:
        ok = top >= least
    ok &= ~np.isin(batch.id, list(used))
    rows = np.flatnonzero(ok)
    rows = np.sort(rng.choice(rows, min(n, len(rows)), replace=False))
    ids = snapshot.ids[order[:, 0]]
    return [(int(batch.id[r]), int(ids[r]), float(top[r]), float(gap[r])) for r in rows]


def merge_votes(out: Path, raters: Sequence[str], tie: str | None = None) -> pl.DataFrame:
    """Nhãn cuối: hai bên đầu cùng ý; bất đồng thì theo đa số có thêm bên `tie`, không thì trống."""
    names = [*raters, *([tie] if tie else [])]
    table = read_rater(out, names[0])
    for r in names[1:]:
        table = table.join(read_rater(out, r), on="i", how="full", coalesce=True)
    label = []
    for row in table.select(names).iter_rows():
        votes = [v for v in row if v]
        best = max(sorted(set(votes)), key=votes.count) if votes else None
        label.append(best if votes.count(best) >= 2 else None)
    return table.with_columns(label=pl.Series(label, dtype=pl.String)).sort("i")


def cluster_ci(hit: np.ndarray, group: np.ndarray, seed: int = 0, draws: int = 2000):
    """Tỉ lệ và KTC 95% bootstrap theo narrative: bài cùng narrative phụ thuộc nhau."""
    _, g = np.unique(group, return_inverse=True)
    top, total = np.bincount(g, hit), np.bincount(g)
    pick = np.random.default_rng(seed).integers(len(total), size=(draws, len(total)))
    lo, hi = np.quantile(top[pick].sum(1) / total[pick].sum(1), [0.025, 0.975])
    return float(hit.mean()), float(lo), float(hi)


__all__ = ["DAY", "cluster_ci", "evidence", "merge_votes", "read_claims", "sample_posts"]
