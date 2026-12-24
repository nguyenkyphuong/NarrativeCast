"""Đối chứng cho kho theo mật độ: gom lại rồi nối (A), k-means khởi động ấm (B), đồng thuận (B+).

Cả ba dùng chung không gian, bộ lọc mệnh đề và luật từ chối với kho chính; chỉ khác cách tìm và giữ
tâm. Số cụm `k(T)` do bên gọi đưa vào (bằng số phần tử đang hoạt động của kho chính tại T).
"""

from __future__ import annotations

from collections.abc import Callable

import numpy as np

from narrativecast.narratives.space import unit_rows
from narrativecast.narratives.store import Batch, Snapshot


def kmeans(z: np.ndarray, k: int, seed: int, start: np.ndarray | None = None) -> np.ndarray:
    """Tâm k-means trên mặt cầu (vector đã chuẩn hóa)."""
    from sklearn.cluster import KMeans

    k = min(k, len(z))
    init = "k-means++" if start is None else start
    return unit_rows(KMeans(k, init=init, n_init=1, random_state=seed).fit(z).cluster_centers_)


def consensus(z: np.ndarray, k: int, seed: int, runs: int, sample: int) -> np.ndarray:
    """Tâm từ đồng thuận: gom `runs` lần, đếm tần suất hai bài chung cụm, gom thứ bậc trên đó.

    Ma trận đồng thuận có n² ô nên chỉ dựng trên tối đa `sample` bài.
    """
    from sklearn.cluster import AgglomerativeClustering

    rng = np.random.default_rng(seed)
    z = z[np.sort(rng.choice(len(z), min(sample, len(z)), replace=False))]
    k = min(k, len(z))
    together = np.zeros((len(z), len(z)), dtype=np.float32)
    for _ in range(runs):
        label = (z @ kmeans(z, k, int(rng.integers(2**31))).T).argmax(axis=1)
        together += label[:, None] == label[None, :]
    tree = AgglomerativeClustering(k, metric="precomputed", linkage="average")
    label = tree.fit_predict(1 - together / runs)
    return unit_rows(np.stack([z[label == c].mean(axis=0) for c in range(k)]))


def link(old: np.ndarray, new: np.ndarray, z: np.ndarray, p: dict, flow: bool) -> dict[int, int]:
    """Nối cụm mới với cụm tuần trước, một–một, cặp giống nhau nhất trước.

    `flow`: đòi thêm độ phủ hai chiều trên cùng tập bài (BERTilda), không chỉ độ tương đồng.
    """
    s = new @ old.T
    a, b = (z @ new.T).argmax(axis=1), (z @ old.T).argmax(axis=1)
    table = np.zeros_like(s)
    np.add.at(table, (a, b), 1)
    out, used = {}, set()
    for flat in np.argsort(-s, axis=None, kind="stable"):
        i, j = divmod(int(flat), s.shape[1])
        if s[i, j] < p["link_similarity"]:
            break
        if i in out or j in used:
            continue
        inflow = table[i, j] / max(1, table[i].sum())
        outflow = table[i, j] / max(1, table[:, j].sum())
        if flow and min(inflow, outflow) < p["coverage"]:
            continue
        out[i] = j
        used.add(j)
    return out


class Recluster:
    """A: mỗi tuần gom lại từ đầu, rồi mang ID tuần trước sang theo `link`."""

    def __init__(self, p: dict, k: Callable[[int], int], seed: int, flow: bool = False):
        self.p, self.k, self.seed, self.flow = p, k, seed, flow
        self.last: Snapshot | None = None
        self.next_id, self.born = 0, {}

    def step(self, T: int, batch: Batch) -> Snapshot:
        if len(batch) and int(batch.t.max()) >= T:
            raise ValueError("cửa sổ chứa bài đăng từ T trở đi")
        centers = kmeans(batch.z, self.k(T), self.seed + T // 604_800)
        same = link(self.last.centers, centers, batch.z, self.p, self.flow) if self.last else {}
        ids = []
        for i in range(len(centers)):
            if i in same:
                ids.append(int(self.last.ids[same[i]]))
            else:
                ids.append(self.next_id)
                self.born[self.next_id] = T
                self.next_id += 1
        born = np.array([self.born[i] for i in ids], dtype=np.int64)
        ids = np.array(ids, dtype=np.int64)
        self.last = Snapshot(T, ids, born, centers, self.p["radius"], self.p["margin"])
        return self.last


class WarmStart:
    """B: tâm tuần này xuất phát từ tâm tuần trước. B+: tâm đầu tiên lấy từ đồng thuận."""

    def __init__(self, p: dict, k: Callable[[int], int], seed: int, agree: bool = False):
        self.p, self.k, self.seed, self.agree = p, k, seed, agree
        self.centers: np.ndarray | None = None
        self.ids, self.born, self.next_id = [], [], 0

    def step(self, T: int, batch: Batch) -> Snapshot:
        if len(batch) and int(batch.t.max()) >= T:
            raise ValueError("cửa sổ chứa bài đăng từ T trở đi")
        k = self.k(T)
        if self.centers is None and self.agree:
            runs, sample = self.p["consensus_runs"], self.p["consensus_sample"]
            self.centers = consensus(batch.z, k, self.seed, runs, sample)
        elif self.centers is None:
            self.centers = kmeans(batch.z, k, self.seed)
        elif k > len(self.centers):  # thêm tâm ở vùng xa các tâm cũ nhất
            far = np.argsort((batch.z @ self.centers.T).max(axis=1), kind="stable")
            pool = batch.z[far[: max(len(batch) // 4, k)]]
            fresh = kmeans(pool, k - len(self.centers), self.seed)
            self.centers = np.vstack([self.centers, fresh])
        while len(self.ids) < len(self.centers):
            self.ids.append(self.next_id)
            self.born.append(T)
            self.next_id += 1
        at = (batch.z @ self.centers.T).argmax(axis=1)
        rate, moved = self.p["rate"], self.centers.copy()
        for c in np.unique(at):
            moved[c] = (1 - rate) * moved[c] + rate * unit_rows(
                batch.z[at == c].mean(axis=0, keepdims=True)
            )[0]
        self.centers = unit_rows(moved)
        ids, born = np.array(self.ids, np.int64), np.array(self.born, np.int64)
        return Snapshot(T, ids, born, self.centers.copy(), self.p["radius"], self.p["margin"])
