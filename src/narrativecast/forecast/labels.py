"""Nổi bật, ứng viên, nhãn chính, nhãn chặt và burst (docs/05_design.md §2, §8)."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import polars as pl
from scipy.stats import betabinom

from narrativecast.narratives.space import DAY


@dataclass
class View:
    """Các bài nhìn từ T: `k` là vị trí narrative trong `ids` (−1 nếu chưa khớp)."""

    T: int
    ids: np.ndarray
    born: np.ndarray
    t: np.ndarray
    author: np.ndarray
    root: np.ndarray
    k: np.ndarray
    near: np.ndarray

    def cut(self, keep: np.ndarray) -> View:
        cols = (self.t, self.author, self.root, self.k, self.near)
        return View(self.T, self.ids, self.born, *[c[keep] for c in cols])


def position(ids: np.ndarray, values: np.ndarray) -> np.ndarray:
    if not len(ids):
        return np.full(len(values), -1)
    at = np.searchsorted(ids, values).clip(0, len(ids) - 1)
    return np.where(ids[at] == values, at, -1)


class Views:
    def __init__(self, panel: pl.DataFrame, alive: pl.DataFrame):
        self.panel = {k[0]: g for k, g in panel.group_by("T", maintain_order=True)}
        self.alive = {k[0]: g.sort("narrative") for k, g in alive.group_by("T")}
        self.times = sorted(self.panel)

    def _view(self, T: int, d: pl.DataFrame) -> View:
        a = self.alive[T]
        ids = a["narrative"].to_numpy()
        cols = [d[c].to_numpy() for c in ("t", "author", "root", "narrative", "near")]
        return View(
            T, ids, a["born"].to_numpy(), *cols[:3], position(ids, cols[3]), position(ids, cols[4])
        )

    def past(self, T: int) -> View:
        """Chỉ bài đăng trước T: thứ duy nhất đặc trưng và baseline được thấy."""
        return self._view(T, self.panel[T].filter(pl.col("t") < T))

    def full(self, T: int, h: int) -> View:
        """28 ngày trước và h ngày sau T, đếm trọn bằng kho đóng băng tại T."""
        if not 0 < h <= 28:
            raise ValueError("bài chỉ được chấm tới T+28")
        return self._view(T, self.panel[T].filter(pl.col("t") < T + h * DAY))


def distinct(k: np.ndarray, who: np.ndarray, size: int) -> np.ndarray:
    """Số giá trị `who` khác nhau của từng narrative."""
    ok = k >= 0
    if not ok.any():
        return np.zeros(size, dtype=int)
    _, w = np.unique(who[ok], return_inverse=True)
    pairs = np.unique(k[ok].astype(np.int64) * (w.max() + 1) + w)
    return np.bincount(pairs // (w.max() + 1), minlength=size)


def ahead_of(authors: np.ndarray) -> np.ndarray:
    """Số narrative có nhiều tác giả hơn hẳn; hòa nhau thì cùng hạng."""
    return (authors[None, :] > authors[:, None]).sum(axis=1)


def prominent(authors: np.ndarray, threads: np.ndarray, top: int, floor) -> np.ndarray:
    return (ahead_of(authors) < top) & (authors >= floor[0]) & (threads >= floor[1])


def candidates(authors: np.ndarray, threads: np.ndarray, rule: dict) -> np.ndarray:
    return (authors >= rule["candidate_authors"]) & ~prominent(
        authors, threads, rule["top"], rule["floors"][28]
    )


def slots(v: View, h: int) -> np.ndarray:
    """0 là h ngày ngay trước T, 1 là h ngày trước nữa...; −1 là tương lai hoặc phần lẻ."""
    s = (v.T - 1 - v.t) // (h * DAY)
    return np.where((v.t < v.T) & (s < 28 // h), s, -1)


def label(v: View, h: int, rule: dict, future: np.ndarray | None = None, back: int = 28) -> dict:
    """Mọi loại nhãn cho một origin. `future` thay cho mốc T khi mô phỏng null."""
    size, sim = len(v.ids), future is not None
    f = future if sim else v.t >= v.T
    past = ~f if sim else (~f & (v.t >= v.T - back * DAY))
    A, R = distinct(v.k[past], v.author[past], size), distinct(v.k[past], v.root[past], size)
    F, S = distinct(v.k[f], v.author[f], size), distinct(v.k[f], v.root[f], size)
    c = candidates(A, R, rule)
    y = c & prominent(F, S, rule["top"], rule["floors"][h])
    out = {"candidate": c, "y": y, "authors": A, "future": F}
    if sim:
        return out
    slot = slots(v, h)
    per = [slot == s for s in range(28 // h)]
    seen = sum(distinct(v.k[m], v.author[m], size) for m in per)
    crowd = sum(len(np.unique(v.author[m])) for m in per)
    ahead = len(np.unique(v.author[f]))
    share = (seen + 0.5) / (crowd + 1)
    tail = betabinom.sf(F - 1, ahead, seen + 0.5, crowd - seen + 0.5)
    return out | {
        "strict": y & (F >= rule["strict"] * share * ahead),
        "burst": c & (F >= 2) & (tail <= rule["burst"]),
        "climbed": y & (ahead_of(A) >= rule["top"]),
        "winners": int(prominent(F, S, rule["top"], rule["floors"][h]).sum()),
    }


def origins_with_labels(times: list[int], h: int, limit: int) -> list[int]:
    """Origin có nhãn chín trọn trong giai đoạn; phần còn lại bị bỏ, không thành nhãn 0 giả."""
    return [T for T in times if T + h * DAY <= limit]
