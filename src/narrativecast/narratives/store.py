"""Kho narrative bền vững: đỉnh mật độ tính bằng số tác giả, bán kính cố định, cập nhật hằng tuần.

Mỗi bước tại origin T chỉ nhận bài đăng trước T (hàm gọi cắt sẵn). Không có bước ngẫu nhiên nào:
cùng đầu vào thì kho giống nhau từng bit. Thiết kế và lý do: docs/04_design.md.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
from scipy import sparse


@dataclass
class Batch:
    """Bài có nêu mệnh đề của một cửa sổ, đã sắp theo thời gian; `author`, `root` là số nguyên."""

    id: np.ndarray
    t: np.ndarray
    author: np.ndarray
    root: np.ndarray
    z: np.ndarray

    def __len__(self) -> int:
        return len(self.id)

    def take(self, keep: np.ndarray) -> Batch:
        return Batch(self.id[keep], self.t[keep], self.author[keep], self.root[keep], self.z[keep])


def author_mean(z: np.ndarray, author: np.ndarray) -> np.ndarray:
    """Hướng trung bình, mỗi tác giả một phiếu (người viết nhiều không kéo được tâm)."""
    _, who, count = np.unique(author, return_inverse=True, return_counts=True)
    c = (z / count[who][:, None]).sum(axis=0)
    return c / max(float(np.linalg.norm(c)), 1e-12)


def assign(z: np.ndarray, centers: np.ndarray, radius: float, margin: float) -> np.ndarray:
    """Vị trí tâm được gán cho từng bài, −1 nếu chưa khớp."""
    if not len(centers) or not len(z):
        return np.full(len(z), -1)
    s = z @ centers.T
    best = s.argmax(axis=1)
    top = s[np.arange(len(z)), best]
    ok = top >= radius
    if len(centers) > 1:
        ok &= top - np.partition(s, -2, axis=1)[:, -2] >= margin
    return np.where(ok, best, -1)


def neighbours(z: np.ndarray, radius: float, block: int = 2000) -> sparse.csr_matrix:
    """Ma trận thưa bài × bài: 1 nếu cosine ≥ radius."""
    rows = [
        sparse.csr_matrix((z[i : i + block] @ z.T) >= radius, dtype=np.int32)
        for i in range(0, len(z), block)
    ]
    return sparse.vstack(rows, format="csr") if rows else sparse.csr_matrix((0, 0), dtype=np.int32)


def author_density(near: sparse.csr_matrix, author: np.ndarray) -> np.ndarray:
    """Số tác giả khác nhau quanh mỗi bài."""
    _, who = np.unique(author, return_inverse=True)
    n = len(author)
    onehot = sparse.csr_matrix((np.ones(n, np.int32), (np.arange(n), who)))
    return np.diff((near @ onehot).tocsr().indptr)


def support(batch: Batch, members: np.ndarray) -> tuple[int, int]:
    return len(np.unique(batch.author[members])), len(np.unique(batch.root[members]))


def peaks(near: sparse.csr_matrix, density: np.ndarray, least: int) -> np.ndarray:
    """Bài có mật độ cao nhất trong vùng lân cận của chính nó (hòa: bài đứng trước), dày trước."""
    order = np.argsort(-density, kind="stable")
    rank = np.empty(len(density), dtype=np.int64)
    rank[order] = np.arange(len(density))
    lowest = np.full(len(density), len(density))
    filled = np.diff(near.indptr) > 0
    lowest[filled] = np.minimum.reduceat(rank[near.indices], near.indptr[:-1][filled])
    return order[(lowest[order] >= rank[order]) & (density[order] >= least)]


def climb(batch: Batch, members: np.ndarray, p: dict) -> tuple[np.ndarray, np.ndarray]:
    """Mean-shift: dời tâm về trung bình các bài trong bán kính tới khi tập bài đứng yên."""
    c = author_mean(batch.z[members], batch.author[members])
    for _ in range(p["shift_steps"]):
        now = np.flatnonzero(batch.z @ c >= p["radius"])
        if not len(now) or np.array_equal(now, members):
            return c, now
        members, c = now, author_mean(batch.z[now], batch.author[now])
    return c, np.flatnonzero(batch.z @ c >= p["radius"])


def find_modes(batch: Batch, known: np.ndarray, p: dict, min_authors: int) -> list[np.ndarray]:
    """Tâm của các đỉnh mật độ mới, từ dày tới thưa.

    Mỗi vòng: tìm đỉnh cục bộ theo số tác giả, dời đỉnh tới khi đứng yên, bỏ đỉnh trùng với tâm đã
    có (cosine ≥ `separate`) hoặc quá ít người, rồi tìm tiếp trên các bài chưa thuộc đỉnh nào.
    """
    centers, found = list(known), []
    while len(batch):
        near = neighbours(batch.z, p["seed_radius"])
        taken, before = np.zeros(len(batch), dtype=bool), len(found)
        for i in peaks(near, author_density(near, batch.author), min_authors):
            c, members = climb(batch, near.indices[near.indptr[i] : near.indptr[i + 1]], p)
            authors, threads = support(batch, members)
            if authors < min_authors or threads < p["min_threads"]:
                continue
            if centers and float((np.stack(centers) @ c).max()) >= p["separate"]:
                continue
            centers.append(c)
            found.append(c)
            taken[members] = True
        if len(found) == before:
            break
        batch = batch.take(~taken)
    return found


@dataclass
class Narrative:
    id: int
    born: int
    center: np.ndarray
    origin_center: np.ndarray
    split_from: int | None = None
    merged_into: int | None = None
    ended: int | None = None


@dataclass
class Snapshot:
    """Kho đóng băng tại T: đủ để gán mọi bài về sau bằng đúng luật đã dùng tại T."""

    T: int
    ids: np.ndarray
    born: np.ndarray
    centers: np.ndarray
    radius: float
    margin: float
    events: list[tuple] = field(default_factory=list)

    def assign(self, z: np.ndarray) -> np.ndarray:
        """Mã narrative của từng bài, −1 nếu chưa khớp."""
        at = assign(z, self.centers, self.radius, self.margin)
        return np.where(at >= 0, self.ids[at], -1) if len(self.ids) else at

    def nearest(self, z: np.ndarray, m: int) -> np.ndarray:
        """Tối đa `m` narrative trong bán kính, gần trước; ô trống là −1."""
        if not len(self.ids) or not len(z):
            return np.full((len(z), m), -1)
        s = z @ self.centers.T
        order = np.argsort(-s, axis=1, kind="stable")[:, :m]
        out = np.where(np.take_along_axis(s, order, 1) >= self.radius, self.ids[order], -1)
        return np.pad(out, ((0, 0), (0, m - out.shape[1])), constant_values=-1)


class Store:
    def __init__(self, params: dict):
        self.p, self.items, self.next_id = params, [], 0
        self.last: Snapshot | None = None

    def alive(self) -> list[Narrative]:
        return [n for n in self.items if n.merged_into is None]

    def centers(self) -> np.ndarray:
        alive = self.alive()
        return np.stack([n.center for n in alive]) if alive else np.empty((0, 0), np.float32)

    def min_authors(self, batch: Batch) -> int:
        n = len(np.unique(batch.author))
        return max(self.p["min_authors"], int(np.ceil(self.p["min_author_share"] * n)))

    def step(self, T: int, batch: Batch) -> Snapshot:
        if len(batch) and int(batch.t.max()) >= T:
            raise ValueError("cửa sổ chứa bài đăng từ T trở đi")
        if self.last is not None and T <= self.last.T:
            raise ValueError("kho chỉ tính tiến theo thời gian")
        events: list[tuple] = []
        self._update(batch)
        self._merge(T, batch, events)
        self._birth(T, batch, events)
        alive = self.alive()
        self.last = Snapshot(
            T,
            np.array([n.id for n in alive], dtype=np.int64),
            np.array([n.born for n in alive], dtype=np.int64),
            self.centers().copy(),
            self.p["radius"],
            self.p["margin"],
            events,
        )
        return self.last

    def _label(self, batch: Batch) -> np.ndarray:
        return assign(batch.z, self.centers(), self.p["radius"], self.p["margin"])

    def _update(self, batch: Batch) -> None:
        at, rate = self._label(batch), self.p["rate"]
        for k, n in enumerate(self.alive()):
            members = np.flatnonzero(at == k)
            if len(np.unique(batch.author[members])) < self.p["update_authors"]:
                continue
            c = (1 - rate) * n.center + rate * author_mean(batch.z[members], batch.author[members])
            c = c / np.linalg.norm(c)
            if float(c @ n.origin_center) >= self.p["max_drift"]:
                n.center = c.astype(np.float32)

    def _merge(self, T: int, batch: Batch, events: list[tuple]) -> None:
        """Nhập cặp có tâm gần và phủ nhau hai chiều; ID già hơn sống tiếp."""
        alive = self.alive()
        if len(alive) < 2:
            return
        c = self.centers()
        inside = (batch.z @ c.T) >= self.p["radius"]
        close = c @ c.T
        pairs = np.argwhere(np.triu(close >= self.p["separate"], 1))
        for a, b in sorted(pairs.tolist(), key=lambda ab: -close[ab[0], ab[1]]):
            x, y = alive[a], alive[b]
            if x.merged_into is not None or y.merged_into is not None:
                continue
            both = int((inside[:, a] & inside[:, b]).sum())
            sizes = int(inside[:, a].sum()), int(inside[:, b].sum())
            if min(sizes) and both / max(sizes) < self.p["coverage"]:
                continue  # cả hai đều có bài nhưng ít chung: gần nhau mà vẫn là hai ý
            if not min(sizes) and close[a, b] < self.p["identical"]:
                continue  # một bên đang ngủ: không có bằng chứng phủ, chỉ nhập khi gần như trùng
            old, young = sorted((x, y), key=lambda n: (n.born, n.id))
            young.merged_into, young.ended = old.id, T
            events.append(("merge", young.id, old.id))

    def _birth(self, T: int, batch: Batch, events: list[tuple]) -> None:
        free = self._label(batch) < 0
        known = self.centers()
        # Bài nằm trong bán kính nhưng thiếu cách biệt thuộc vùng giáp ranh, không phải ý mới.
        if len(known):
            free &= (batch.z @ known.T).max(axis=1) < self.p["radius"]
        pool = batch.take(free)
        previous = self.last.assign(batch.z) if self.last is not None else None
        for c in find_modes(pool, known, self.p, self.min_authors(batch)):
            n = Narrative(self.next_id, T, c.astype(np.float32), c.astype(np.float32))
            self.next_id += 1
            if previous is not None and len(known):
                members = (batch.z @ c) >= self.p["radius"]
                came = previous[members]
                came = came[came >= 0]
                if len(came):
                    who, count = np.unique(came, return_counts=True)
                    if count.max() / members.sum() >= self.p["coverage"]:
                        n.split_from = int(who[count.argmax()])
            self.items.append(n)
            events.append(("birth", n.id, -1 if n.split_from is None else n.split_from))


def drop_authors(author: np.ndarray, seed: int, share: float) -> np.ndarray:
    """True cho tác giả được giữ khi học; cố định theo (tác giả, seed) suốt lịch sử."""
    if not share:
        return np.ones(len(author), dtype=bool)
    u, back = np.unique(author, return_inverse=True)
    draw = np.array([np.random.default_rng([seed, int(a)]).random() for a in u])
    return (draw >= share)[back]
