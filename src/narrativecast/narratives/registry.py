"""Cửa vào duy nhất của kho narrative cho các giai đoạn sau.

`Registry(cfg).assign(T, start, end)` gán bài trong [start, end) bằng kho đóng băng tại T: gần tâm
(hình học) và được mô hình kiểm xác nhận là khẳng định câu mệnh đề. Dùng cùng một hàm cho lịch sử
(end = T) và cho nhãn tương lai (start = T), nên hai phía được đo bằng cùng cây thước.
"""

from __future__ import annotations

import numpy as np
import polars as pl

from narrativecast.narratives.build import claims_of, load_run, odds_of, pair_key
from narrativecast.narratives.feed import Feed
from narrativecast.narratives.space import DAY, Space


class Registry:
    def __init__(self, cfg: dict, seed: int | None = None, after_dev: bool = False, feed=None):
        self.cfg, self.n = cfg, cfg["narratives"]
        self.snapshots, self.births = load_run(cfg, seed)
        self.odds = odds_of(cfg)
        self.claims = claims_of(cfg, self.births)
        self.feed = feed or Feed(Space(cfg), after_dev=after_dev)
        self.accept = self.n["verifier"]["accept"]

    def label(self, T: int, batch, verified: bool = True) -> np.ndarray:
        """Mã narrative của từng bài, −1 nếu chưa khớp; báo lỗi nếu cặp nào chưa được chấm.

        Trong tối đa `nearest` narrative có tâm trong bán kính, lấy narrative mà bài khẳng định rõ
        nhất (log-odds lớn nhất, hòa thì tâm gần hơn), với điều kiện đạt ngưỡng `accept`.
        """
        if not verified:
            return self.snapshots[T].assign(batch.z)
        out = np.full(len(batch), -1)
        near = self.snapshots[T].nearest(batch.z, self.n["verifier"]["nearest"])
        for k, (post, ids) in enumerate(zip(batch.id.tolist(), near.tolist(), strict=True)):
            best = self.accept
            for i in ids:
                if i < 0:
                    break
                p = self.odds.get(pair_key(self.claims[i], post))
                if p is None:
                    raise KeyError("có lượt gán chưa chấm: chạy build pairs rồi add-scores")
                if p > best or (p == best and out[k] < 0):
                    best, out[k] = p, i
        return out

    def assign(self, T: int, start: int, end: int) -> pl.DataFrame:
        batch = self.feed.window(start, end)
        return pl.DataFrame(
            {
                "post_id": batch.id,
                "t": batch.t,
                "author": batch.author,
                "root": batch.root,
                "narrative": self.label(T, batch),
            }
        )

    def strength(self, T: int, start: int, end: int) -> pl.DataFrame:
        """Số bài, tác giả, thread của mỗi narrative trong [start, end), theo kho tại T."""
        got = self.assign(T, start, end).filter(pl.col("narrative") >= 0)
        return got.group_by("narrative").agg(
            posts=pl.len(), authors=pl.col("author").n_unique(), threads=pl.col("root").n_unique()
        )

    def prominent(self, T: int, start: int, end: int) -> list[int]:
        """Narrative nổi bật trong [start, end) (01_problem.md §4); hòa: mức 28 ngày, rồi mã."""
        rule = self.n["prominent"]
        now = self.strength(T, start, end)
        past = self.strength(T, T - self.n["window_days"] * DAY, T)
        past = past.select("narrative", before="authors")
        rank = (
            now.join(past, on="narrative", how="left")
            .with_columns(pl.col("before").fill_null(0))
            .sort("authors", "before", "narrative", descending=[True, True, False])
            .head(rule["top"])
        )
        big = (pl.col("authors") >= rule["authors"]) & (pl.col("threads") >= rule["threads"])
        return rank.filter(big)["narrative"].to_list()

    def active(self, T: int) -> list[int]:
        """Phần tử đang là narrative: đủ tác giả độc lập khẳng định câu mệnh đề trong 28 ngày qua.

        Phần tử chưa đủ người là "mầm": vẫn được theo dõi, nhưng chưa được gọi là narrative.
        """
        now = self.strength(T, T - self.n["window_days"] * DAY, T)
        return sorted(now.filter(pl.col("authors") >= self.n["active_authors"])["narrative"])

    def candidates(self, T: int) -> list[int]:
        """C_T: narrative đang hoạt động và chưa nổi bật trong 28 ngày qua."""
        out = set(self.prominent(T, T - self.n["window_days"] * DAY, T))
        return [i for i in self.active(T) if i not in out]
