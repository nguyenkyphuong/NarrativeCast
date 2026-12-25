"""Đặc trưng tầng S (docs/06_design.md §2). Tại T chỉ nhận bài đăng trước T và kho đóng băng ở T.

Chạy: python -m narrativecast.forecast.semantic train
"""

from __future__ import annotations

import sys

import numpy as np
import polars as pl
from sklearn.isotonic import IsotonicRegression

from narrativecast.config import load_config
from narrativecast.forecast.extra import registry
from narrativecast.forecast.labels import distinct, position
from narrativecast.forecast.panel import file_of, limit_of
from narrativecast.narratives.build import pair_key
from narrativecast.narratives.feed import LoadedFeed
from narrativecast.narratives.space import DAY
from narrativecast.narratives.store import Batch, Snapshot

FAMILIES = {
    "S1": ["soft_extra", "soft_momentum"],
    "S2": ["fringe", "fringe_momentum"],
    "S3": ["retro", "retro_change", "retro_spread"],
    "S4": ["around", "around_momentum"],
    "S5": ["cohesion", "drift", "isolation"],
}
CONTROLS = {"đếm cứng 336 ngày": ["hard_long"], "S3 chỉ 84 ngày": ["retro84", "retro84_change"]}
BLOCKS = 12  # số khối 28 ngày chiếu ngược trước cửa sổ hiện tại
KAPPA = 10.0  # độ nhọn của trọng số láng giềng
L = np.log1p


def by_author(k: np.ndarray, author: np.ndarray, value: np.ndarray, size: int, how: str):
    """Gộp `value` theo tác giả ("max" hoặc "mean") rồi cộng theo narrative: mỗi người một phiếu."""
    ok = k >= 0
    if not ok.any():
        return np.zeros(size)
    pair, at = np.unique(np.stack([k[ok], author[ok]]), axis=1, return_inverse=True)
    at, top = at.ravel(), np.zeros(pair.shape[1])
    if how == "max":
        np.maximum.at(top, at, value[ok])
    else:
        top = np.bincount(at, value[ok]) / np.bincount(at)
    return np.bincount(pair[0], top, minlength=size)


def confirm_curve(odds: np.ndarray, confirmed: np.ndarray) -> IsotonicRegression:
    """π(o): xác suất bài được xác nhận khi biết log-odds của bộ kiểm; khớp trên bài trước T."""
    fit = IsotonicRegression(y_min=0, y_max=1, out_of_bounds="clip")
    return fit.fit(odds, confirmed.astype(float))


def at(T: int, snap: Snapshot, past: Batch, odds: np.ndarray, confirmed: np.ndarray, start: int):
    """Đặc trưng của mọi narrative trong kho tại T.

    `past`: mọi bài có nêu mệnh đề đăng trước T. `odds`, `confirmed`: chỉ cho bài trong 28 ngày
    cuối, theo thứ tự thời gian; bài không gần narrative nào có odds = nan.
    """
    if len(past) and past.t.max() >= T:
        raise ValueError("đặc trưng thấy bài từ T trở đi")
    order = np.argsort(snap.ids)
    ids, centers, size = snap.ids[order], snap.centers[order], len(snap.ids)
    now = past.take(past.t >= T - 28 * DAY)
    near = position(ids, snap.nearest(now.z, 1)[:, 0])
    recent = now.t >= T - 14 * DAY

    def halves(count):
        return L(count(recent)) - L(count(~recent))

    # S1: đếm mềm
    p, use = np.zeros(len(now)), near >= 0
    if use.any():
        p[use] = confirm_curve(odds[use], confirmed[use]).predict(odds[use])
    every, sure = np.ones(len(now), dtype=bool), np.where(confirmed, near, -1)
    vague = fringe(near, confirmed, now.author)

    def soft_in(m):
        return by_author(near[m], now.author[m], p[m], size, "max")

    def hard_in(m):
        return distinct(sure[m], now.author[m], size)

    def vague_in(m):
        return distinct(vague[m], now.author[m], size)

    hard, wide = hard_in(every), distinct(near, now.author, size)
    crowd = len(np.unique(now.author))
    counts, crowds = backcast(T, snap, ids, past, start)

    def projected(blocks):
        return L(crowd * counts[:blocks].sum(axis=0) / max(crowds[:blocks].sum(), 1))

    seen = int((crowds > 0).sum())
    close = centers @ centers.T
    np.fill_diagonal(close, -np.inf)
    weight = np.exp(KAPPA * (close - 1))
    weight = weight / np.maximum(weight.sum(axis=1, keepdims=True), 1e-12)
    cosine = np.where(use, (now.z * centers[near]).sum(axis=1), 0.0) if size else np.zeros(0)
    tight = by_author(near, now.author, cosine, size, "mean") / np.maximum(wide, 1)
    return pl.DataFrame(
        {
            "narrative": ids,
            "soft_extra": L(soft_in(every)) - L(hard),
            "soft_momentum": halves(soft_in) - halves(hard_in),
            "fringe": L(vague_in(every)),
            "fringe_momentum": halves(vague_in),
            "retro": projected(BLOCKS),
            "retro_change": L(wide) - projected(BLOCKS),
            "retro_spread": (counts[:seen] > 0).mean(axis=0) if seen else np.zeros(size),
            "retro84": projected(3),
            "retro84_change": L(wide) - projected(3),
            "around": weight @ L(hard),
            "around_momentum": weight @ halves(vague_in),
            "cohesion": np.where(wide > 0, tight, snap.radius),
            "isolation": 1 - close.max(axis=1) if size > 1 else np.ones(size),
        }
    )


def fringe(near: np.ndarray, confirmed: np.ndarray, author: np.ndarray) -> np.ndarray:
    """Bài gần nghĩa của những người chưa có bài nào được xác nhận cho cùng narrative."""
    known = set(zip(near[confirmed].tolist(), author[confirmed].tolist(), strict=True))
    out = [
        k if (k, a) not in known else -1
        for k, a in zip(near.tolist(), author.tolist(), strict=True)
    ]
    return np.array(out, dtype=np.int64)


def backcast(T: int, snap: Snapshot, ids: np.ndarray, past: Batch, start: int):
    """(tác giả gần nghĩa của mỗi khối 28 ngày cũ, tổng tác giả của khối), đo bằng kho tại T."""
    counts, crowds = np.zeros((BLOCKS, len(ids))), np.zeros(BLOCKS)
    for b in range(BLOCKS):
        end = T - 28 * DAY * (b + 1)
        if end - 28 * DAY < start:
            break
        old = past.take((past.t >= end - 28 * DAY) & (past.t < end))
        k = position(ids, snap.nearest(old.z, 1)[:, 0])
        counts[b] = distinct(k, old.author, len(ids))
        crowds[b] = len(np.unique(old.author))
    return counts, crowds


def hard_history(reg, times: list[int]) -> dict[int, dict[int, int]]:
    """Số tác giả đã xác nhận trong 28 ngày trước mỗi origin, đếm bằng kho của origin đó."""
    out = {}
    for T in times:
        b = reg.feed.window(T - 28 * DAY, T)
        k = reg.label(T, b)
        ids = np.sort(reg.snapshots[T].ids)
        got = distinct(position(ids, k), b.author, len(ids))
        out[T] = dict(zip(ids.tolist(), got.tolist(), strict=True)) | {-1: len(np.unique(b.author))}
    return out


def origin_centers(reg) -> dict[int, np.ndarray]:
    """Tâm lúc sinh của mỗi narrative: tâm ở snapshot đầu tiên có nó."""
    first: dict[int, np.ndarray] = {}
    for T in sorted(reg.snapshots):
        s = reg.snapshots[T]
        for i, c in zip(s.ids.tolist(), s.centers, strict=True):
            first.setdefault(i, c)
    return first


def verdicts(reg, T: int, now: Batch) -> tuple[np.ndarray, np.ndarray]:
    """(log-odds của bộ kiểm cho narrative gần nhất, đã được xác nhận hay chưa)."""
    near = reg.snapshots[T].nearest(now.z, 1)[:, 0]
    odds = np.array(
        [
            reg.odds[pair_key(reg.claims[i], p)] if i >= 0 else np.nan
            for p, i in zip(now.id.tolist(), near.tolist(), strict=True)
        ]
    )
    return odds, reg.label(T, now) >= 0


def build(cfg: dict, stage: str) -> None:
    limit, reg = limit_of(cfg, stage), registry(cfg, stage != "train")
    start, times = cfg["data"]["start_epoch"], sorted(t for t in reg.snapshots if t < limit)
    feed = LoadedFeed(reg.feed.space, start, times[-1], stage != "train")
    reg.feed = feed
    born, out, history = origin_centers(reg), [], hard_history(reg, times)
    for T in times:
        snap, past = reg.snapshots[T], feed.window(start, T)
        now = past.take(past.t >= T - 28 * DAY)
        x = at(T, snap, past, *verdicts(reg, T, now), start)
        here = dict(zip(snap.ids.tolist(), snap.centers, strict=True))
        drift = [1 - float(here[i] @ born[i]) for i in x["narrative"].to_list()]
        old = [history[U] for b in range(1, BLOCKS + 1) if (U := T - 28 * DAY * b) in history]
        crowd = history[T][-1] / max(sum(o[-1] for o in old), 1)
        long = [L(crowd * sum(o.get(i, 0) for o in old)) for i in x["narrative"].to_list()]
        out.append(x.with_columns(T=pl.lit(T), drift=pl.Series(drift), hard_long=pl.Series(long)))
    pl.concat(out).write_parquet(file_of(cfg, stage, "sem"))
    print(stage, "origin:", len(times))


if __name__ == "__main__":
    build(load_config(), sys.argv[1])
