"""Đặc trưng tầng T và X tại mỗi origin. Chỉ nhận `Views.past`, tức bài đăng trước T."""

from __future__ import annotations

import numpy as np
import polars as pl

from narrativecast.forecast.labels import Views, ahead_of, candidates, distinct
from narrativecast.narratives.space import DAY

WEEKS = range(4)
TIME = [
    "level", "week0", "week1", "week2", "week3", "momentum", "accel", "volatility",
    "age", "rank", "gap", "recency", "long",
]  # fmt: skip
SOCIAL = ["threads", "posts_per_author", "top_thread", "new_authors", "crowd"]
TIERS = {"T": TIME, "TX": TIME + SOCIAL}


def history(views: Views, T: int, ids: np.ndarray, steps: int = 3) -> tuple[np.ndarray, list]:
    """Số tác giả của các khối 28 ngày kết thúc ở T−28, T−56..., mỗi khối đếm bằng kho lúc đó."""
    out, crowd = np.zeros((steps, len(ids))), []
    for s in range(steps):
        U = T - (s + 1) * 28 * DAY
        if U not in views.panel:
            break
        v = views.past(U)
        have = dict(zip(v.ids.tolist(), distinct(v.k, v.author, len(v.ids)).tolist(), strict=True))
        out[s] = [have.get(i, 0) for i in ids.tolist()]
        crowd.append(len(np.unique(v.author)))
    return out, crowd


def at(views: Views, T: int, rule: dict) -> pl.DataFrame:
    """Một hàng cho mỗi ứng viên của T."""
    v = views.past(T)
    if len(v.t) and v.t.max() >= T:
        raise ValueError("đặc trưng thấy bài từ T trở đi")
    size = len(v.ids)
    A, R = distinct(v.k, v.author, size), distinct(v.k, v.root, size)
    ago = (T - 1 - v.t) // DAY
    week = np.stack([distinct(v.k[ago // 7 == w], v.author[ago // 7 == w], size) for w in WEEKS])
    old, crowd = history(views, T, v.ids)
    c = np.flatnonzero(candidates(A, R, rule))
    # Mức cần vượt: số tác giả của hạng K (hòa thì cùng hạng).
    line = np.sort(A)[::-1][min(rule["top"], size) - 1] if size else 0
    here = v.k >= 0
    posts = np.bincount(v.k[here], minlength=size)
    last = np.full(size, 28.0)
    np.minimum.at(last, v.k[here], ago[here])
    half = distinct(v.k[ago < 14], v.author[ago < 14], size)
    pairs, n = np.unique(np.stack([v.k[here], v.root[here]]), axis=1, return_counts=True)
    biggest = np.zeros(size)
    np.maximum.at(biggest, pairs[0], n)
    earlier = distinct(v.k[ago >= 7], v.author[ago >= 7], size)
    L = np.log1p
    now = len(np.unique(v.author))
    cols = {
        "level": L(A),
        **{f"week{w}": L(week[w]) for w in WEEKS},
        "momentum": L(week[0]) - L(week[1:].mean(axis=0)),
        "accel": L(week[0]) - 2 * L(week[1]) + L(week[2]),
        "volatility": L(week).std(axis=0),
        "age": L((T - v.born) / (7 * DAY)),
        "rank": L(ahead_of(A)),
        "gap": L(line) - L(A),
        "recency": L(last),
        # Mức dài hạn, quy về số tác giả hiện nay của chủ đề, co về 0 khi chưa có lịch sử.
        "long": L(old.sum(axis=0) * now / max(sum(crowd), 1)),
        "threads": L(R),
        "posts_per_author": L(posts / np.maximum(A, 1)),
        "top_thread": biggest / np.maximum(posts, 1),
        "new_authors": (A - earlier) / np.maximum(A, 1),
        "crowd": np.full(size, L(now)),
        # Số đếm thô cho các baseline không học.
        "n7": week[0], "n14": half, "n28": A,
        "w0": week[0], "w1": week[1], "w2": week[2], "w3": week[3],
    }  # fmt: skip
    table = pl.DataFrame({k: np.asarray(x, dtype=float)[c] for k, x in cols.items()})
    return table.with_columns(T=pl.lit(T), narrative=pl.Series(v.ids[c]))


def daily(views: Views, T: int, ids: np.ndarray, blocks: int = 3) -> np.ndarray:
    """Chuỗi tác giả theo ngày (28 × blocks ngày, cũ trước), mỗi khối đếm bằng kho lúc đó."""
    out = np.zeros((len(ids), 28 * blocks))
    for s in range(blocks):
        U = T - s * 28 * DAY
        if U not in views.panel:
            continue
        v = views.past(U)
        day = (U - 1 - v.t) // DAY
        k = np.array([{i: j for j, i in enumerate(ids.tolist())}.get(i, -1) for i in v.ids])
        k = np.where(v.k >= 0, k[v.k], -1) if len(k) else v.k
        for d in range(28):
            out[:, 28 * (blocks - s) - 1 - d] = distinct(k[day == d], v.author[day == d], len(ids))
    return out
