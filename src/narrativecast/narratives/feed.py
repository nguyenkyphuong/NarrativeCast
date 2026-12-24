"""Cấp cho kho đúng phần dữ liệu được phép thấy tại T, và chạy kho qua các origin."""

from __future__ import annotations

from collections.abc import Callable, Iterable

import numpy as np
import polars as pl

from narrativecast.narratives.space import DAY, Space
from narrativecast.narratives.store import Batch, Snapshot, Store, drop_authors


def as_batch(units: pl.DataFrame, z: np.ndarray) -> Batch:
    """Bài có nêu mệnh đề; tác giả đổi thành số nguyên không phụ thuộc phần dữ liệu đang nạp."""
    keep = units["claim"].to_numpy()
    part = units.filter(pl.col("claim"))
    author = np.array([int(a[:15], 16) for a in part["author"]], dtype=np.int64)
    order = np.lexsort((part["post_id"].to_numpy(), part["t"].to_numpy()))
    return Batch(
        part["post_id"].to_numpy(), part["t"].to_numpy(), author, part["root"].to_numpy(), z[keep]
    ).take(order)


class Feed:
    """Nguồn dữ liệu của mô phỏng thật: mỗi lần gọi đọc lại từ đĩa đúng khoảng được hỏi."""

    def __init__(self, space: Space, after_dev: bool = False):
        self.space, self.after_dev = space, after_dev

    def window(self, start: int, end: int) -> Batch:
        return as_batch(*self.space.window(start, end, self.after_dev))


class LoadedFeed:
    """Giữ sẵn một khoảng dài trong bộ nhớ để thử nhiều cấu hình; vẫn cắt theo thời gian."""

    def __init__(self, space: Space, start: int, end: int, after_dev: bool = False):
        self.start, self.end = start, end
        self.all = as_batch(*space.window(start, end, after_dev))

    def window(self, start: int, end: int) -> Batch:
        if start < self.start or end > self.end:
            raise ValueError("ngoài khoảng đã nạp")
        a, b = np.searchsorted(self.all.t, [start, end], side="left")
        return self.all.take(np.arange(a, b))


def run_store(
    feed: Feed | LoadedFeed,
    times: Iterable[int],
    params: dict,
    start: int,
    seed: int | None = None,
    make: Callable[[dict], Store] = Store,
) -> list[Snapshot]:
    """Kho tính tiến qua các origin. Origin đầu thấy cả giai đoạn khởi động từ `start`.

    `seed` khác None: bỏ ngẫu nhiên một phần tác giả khỏi việc học (phép thử độ ổn định).
    """
    store, out = make(params), []
    for k, T in enumerate(times):
        batch = feed.window(start if k == 0 else T - params["window_days"] * DAY, T)
        if seed is not None:
            batch = batch.take(drop_authors(batch.author, seed, params["drop_share"]))
        out.append(store.step(T, batch))
    return out


def stability(a: np.ndarray, b: np.ndarray) -> dict[str, float]:
    """ARI trên bài cả hai cùng gán, ARI khi 'chưa khớp' là một cụm, và mức cùng gán."""
    from sklearn.metrics import adjusted_rand_score

    both, either = (a >= 0) & (b >= 0), (a >= 0) | (b >= 0)
    return {
        "ari": float(adjusted_rand_score(a[both], b[both])) if both.any() else 0.0,
        "ari_all": float(adjusted_rand_score(a, b)),
        "shared": float(both.sum() / max(1, either.sum())),
        "rate_a": float((a >= 0).mean()),
        "rate_b": float((b >= 0).mean()),
    }
