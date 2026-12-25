"""Mô phỏng null có phụ thuộc theo thread (docs/05_design.md §3, §8)."""

from __future__ import annotations

import numpy as np

from narrativecast.forecast.labels import View, label


def segments(v: View) -> tuple[np.ndarray, np.ndarray]:
    """Mỗi thread, tách ở T, là một đơn vị không chia nhỏ; trả về mã đơn vị và số bài."""
    _, seg = np.unique(np.stack([v.root, v.t >= v.T]), axis=1, return_inverse=True)
    seg = seg.ravel()
    return seg, np.bincount(seg)


def upto(size: np.ndarray, need: int) -> np.ndarray:
    """Lấy lần lượt tới khi đủ `need` bài; đơn vị ở ranh giới được lấy nếu quá nửa còn trong mức.

    Nhờ vậy lượng bài không lệch có hệ thống về phía nào.
    """
    return np.cumsum(size) - size / 2 < need


def permuted(v: View, h: int, rule: dict, rng: np.random.Generator) -> dict:
    """Xáo thời điểm của cả thread, chạy lại khâu chọn ứng viên."""
    seg, size = segments(v)
    order = rng.permutation(len(size))
    late = np.empty(len(size), dtype=bool)
    late[order] = upto(size[order], int((v.t >= v.T).sum()))
    return label(v, h, rule, future=late[seg])


def forward(v: View, h: int, rule: dict, rng: np.random.Generator) -> dict:
    """Giữ quá khứ và ứng viên; tương lai là thread rút lại từ 28 ngày trước, cùng số bài."""
    old = v.cut(v.t < v.T)
    seg, size = segments(old)
    need = int((v.t >= v.T).sum())
    pick = rng.integers(0, len(size), 4 * len(size) + 10)
    pick = pick[upto(size[pick], need)]
    order = np.argsort(seg, kind="stable")
    start = np.r_[0, np.cumsum(size)]
    rows = [order[start[s] : start[s + 1]] for s in pick]
    copy = np.repeat(np.arange(len(pick)), size[pick])
    at = np.concatenate(rows)
    n = len(old.t)
    # Thread rút hai lần là hai thread khác nhau; tác giả giữ nguyên.
    root = np.r_[np.unique(old.root, return_inverse=True)[1], n + copy]
    both = View(
        v.T,
        v.ids,
        v.born,
        np.r_[old.t, np.full(len(at), v.T)],
        np.r_[old.author, old.author[at]],
        root,
        np.r_[old.k, old.k[at]],
        np.r_[old.near, old.near[at]],
    )
    return label(both, h, rule, future=np.arange(len(both.t)) >= n)
