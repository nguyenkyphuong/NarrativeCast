"""Gán bài mới vào kho đóng băng của ba origin đăng ký trước, bằng hai bộ gán đã khóa.

Kho, câu mệnh đề, ngưỡng và lời nhắc lấy nguyên từ S4–S6; điểm của bài mới để riêng ở
data/registered/scores_*.parquet, nên các khóa cũ không đổi.

M=narrativecast.registered.assign
python -m $M todo judge|second|phi4 [topic]   # `topic`: chỉ bài đã qua bộ lọc chủ đề
python -m $M add judge|second|phi4 <kết quả.parquet>
"""

from __future__ import annotations

import sys
from copy import copy
from functools import cached_property

import numpy as np
import polars as pl

from narrativecast.config import load_config
from narrativecast.forecast import extra
from narrativecast.forecast import second_opinion as so
from narrativecast.narratives.build import ASK, pair_key, texts
from narrativecast.narratives.feed import as_batch
from narrativecast.narratives.space import DAY, epoch, unit_rows
from narrativecast.registered.collect import HOME
from narrativecast.registered.embed import vectors

ORIGINS = [epoch(d) for d in ("2026-11-30", "2026-12-07", "2026-12-14")]


def saved(role: str) -> dict[str, float]:
    path = HOME / f"scores_{role}.parquet"
    return dict(pl.read_parquet(path).iter_rows()) if path.exists() else {}


class Fresh:
    """Bài mới có nêu mệnh đề, kèm vector của hai mô hình nhúng."""

    def __init__(self, topic: bool = True):
        self.cfg, self.topic = load_config(), topic
        self.reg = extra.registry(self.cfg, True)  # tự kiểm khóa S4 và S5
        self.reg.odds = saved("judge") | self.reg.odds
        self.reg.second = saved("second") | self.reg.second

    @cached_property
    def posts(self) -> pl.DataFrame:
        if self.topic:
            return pl.read_parquet(HOME / "topic.parquet").sort("t", "id")
        d = pl.read_parquet(HOME / "candidates.parquet").rename({"own": "text"})
        return d.sort("t", "id")

    @cached_property
    def batch(self):
        d, space = self.posts, self.reg.feed.space
        z = unit_rows(vectors(d["id"].to_list(), "main") - space.mean)
        score = z @ space.probe.coef_[0].astype(np.float32) + np.float32(space.probe.intercept_[0])
        keep = 1 / (1 + np.exp(-score)) >= self.cfg["narratives"]["claim"]["limit"]
        return as_batch(d.select("t", "author", "root", post_id="id", claim=pl.Series(keep)), z)

    @cached_property
    def small(self) -> np.ndarray:
        return vectors(self.batch.id.tolist(), "leak_check")

    @cached_property
    def finder(self) -> so.Finder:
        return so.Finder(self.cfg, True, self.reg)

    def cut(self, T: int, end: int) -> Fresh:
        """Chỉ giữ bài trong [T, min(end, T+28)): cặp ngoài cửa sổ của T không được chấm."""
        t = self.batch.t
        keep = np.flatnonzero((t >= T) & (t < min(end, T + 28 * DAY)))
        part = copy(self)
        part.batch, part.small = self.batch.take(keep), self.small[keep]
        return part

    def near(self, T: int, role: str) -> np.ndarray:
        """Mã narrative được hỏi cho từng bài (một cột với bộ chính, hai cột với bộ hai)."""
        if role == "phi4":
            return self.finder.pick(T, self.small)
        return self.reg.snapshots[T].nearest(self.batch.z, 1)[:, :1]

    def second(self, T: int) -> np.ndarray:
        if not len(self.batch):  # bản chỉ dùng 21 ngày đã khóa không có bài mới
            return np.empty(0, np.int64)
        picks, known = self.near(T, "phi4"), saved("phi4")
        keys = [
            [pair_key(self.reg.claims[int(i)], int(p)) for i in row]
            for p, row in zip(self.batch.id, picks, strict=True)
        ]
        odds = np.array([[known[k] for k in row] for row in keys])
        return so.decide(picks, odds, so.CHOICE["limit"])


def todo(role: str, topic: bool) -> None:
    f = Fresh(topic)
    reg, known = f.reg, saved("phi4")
    screen, wanted = f.cfg["narratives"]["verifier"]["screen"], {}
    for T in ORIGINS:
        inside = (f.batch.t >= T) & (f.batch.t < T + 28 * DAY)
        near = f.near(T, role)
        for k in np.flatnonzero(inside):
            post = int(f.batch.id[k])
            for i in near[k].tolist():
                if i < 0:
                    continue
                claim = reg.claims[i]
                key = pair_key(claim, post)
                need = {
                    "judge": key not in reg.odds,
                    "second": key not in reg.second and reg.odds.get(key, -99) >= screen,
                    "phi4": key not in known,
                }[role]
                if role == "second" and key not in reg.odds:
                    raise ValueError("còn cặp judge chưa chấm")
                if need:
                    wanted.setdefault(post, {})[claim] = None
    rows = [(p, list(c)[k : k + ASK]) for p, c in wanted.items() for k in range(0, len(c), ASK)]
    text = {i: (a or "", b) for i, a, b in f.posts.select("id", "root_title", "text").iter_rows()}
    size = sum(len(c) for _, c in rows)
    if role != "phi4":  # cặp train đã khóa, để đo độ lệch giữa hai máy
        check = extra.control(f.cfg, reg, role)
        rows += check
        text |= texts(f.cfg, {p for p, _ in check}, f.cfg["data"]["dev_end_epoch"])
    pl.DataFrame(
        {
            "i": range(len(rows)),
            "post_id": [p for p, _ in rows],
            "claims": [c for _, c in rows],
            "title": [text[p][0] for p, _ in rows],
            "post": [text[p][1] for p, _ in rows],
        }
    ).write_parquet(HOME / f"todo_{role}.parquet")
    print(f"{role}: bài có mệnh đề {len(f.batch)}, cặp mới {size}, đối chứng {len(rows)} dòng tổng")


def add(role: str, *results: str) -> None:
    sent = pl.read_parquet(HOME / f"todo_{role}.parquet").select("i", "post_id", "claims")
    made = pl.concat([pl.read_parquet(r) for r in results])
    got = sent.join(made, on="i", how="full", coalesce=True)
    if len(got) != len(sent) or got.null_count().sum_horizontal().item():
        raise ValueError("kết quả không khớp với bảng việc đã gửi")
    rows = [
        (pair_key(c, r["post_id"]), np.log(max(s, 1e-12)) - np.log(max(o + d, 1e-12)))
        for r in got.iter_rows(named=True)
        for c, s, o, d in zip(r["claims"], r["p_S"], r["p_O"], r["p_D"], strict=True)
    ]
    fresh = pl.DataFrame(rows, schema=["pair", "odds"], orient="row")
    if not fresh["odds"].is_finite().all():
        raise ValueError("có điểm hỏng")
    if role != "phi4":
        extra.compare(load_config(), role, fresh)
    path = HOME / f"scores_{role}.parquet"
    if path.exists():
        fresh = pl.concat([pl.read_parquet(path), fresh])
    fresh.unique("pair", keep="first", maintain_order=True).write_parquet(path)
    print("có", len(fresh), "cặp", role)


if __name__ == "__main__":
    if sys.argv[1] == "todo":
        todo(sys.argv[2], "topic" in sys.argv[3:])
    else:
        add(*sys.argv[2:])
