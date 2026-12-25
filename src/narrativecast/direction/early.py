"""Tín hiệu sớm (E1) và đếm rộng (E2), docs/09_forecast.md §8. Tại T chỉ dùng bài có t < T."""

from __future__ import annotations

import numpy as np
import polars as pl

from narrativecast.direction.table import HALF
from narrativecast.forecast import labels
from narrativecast.narratives.space import DAY

L = np.log1p
EARLY = [
    "last1", "last3", "live1", "live3", "live_top", "new_threads", "root_age", "returning",
    "busy", "peak", "since_peak", "starters", "topic_pace",
]  # fmt: skip
WIDE = [f"w{w}" for w in HALF] + ["wide_level", "wide_gap", "wide_pace"]


def threads(posts: pl.DataFrame, T: int) -> dict[str, dict]:
    """Bài của cả chủ đề trong mỗi thread tính tới T, và số bài 28 ngày của mỗi tác giả."""
    past = posts.filter(pl.col("t") < T)
    ago = T - pl.col("t")
    by = past.group_by("root").agg(
        one=(ago <= DAY).sum(), three=(ago <= 3 * DAY).sum(), first=pl.col("t").min()
    )
    recent = past.filter(ago <= 28 * DAY)
    people = recent.group_by("author").len()
    out = {c: dict(zip(by["root"], by[c], strict=True)) for c in ("one", "three", "first")}
    pace = recent.filter(ago <= 7 * DAY)["author"].n_unique() / max(recent["author"].n_unique(), 1)
    return out | {"people": dict(zip(people["author"], people["len"], strict=True)), "pace": pace}


def by_pair(k, key, value, size, how):
    """Gộp `value` theo cặp (narrative, key) không trùng rồi cộng hoặc lấy lớn nhất."""
    pair, at = np.unique(np.stack([k, key]), axis=1, return_index=True)
    out = np.zeros(size)
    (np.maximum if how == "max" else np.add).at(out, pair[0], value[at])
    return out


def at(v: labels.View, posts: pl.DataFrame, known: set) -> dict[str, np.ndarray]:
    """E1 cho mọi narrative tại T. `known`: cặp (narrative, tác giả) đã thấy ở origin trước T−28."""
    if len(v.t) and v.t.max() >= v.T:
        raise ValueError("đặc trưng thấy bài từ T trở đi")
    size, info = len(v.ids), threads(posts, v.T)
    v = v.cut(v.k >= 0)
    ago = (v.T - 1 - v.t) // DAY
    people = np.maximum(labels.distinct(v.k, v.author, size), 1)
    rooms = np.maximum(labels.distinct(v.k, v.root, size), 1)

    def of(name, default=0):
        return np.array([info[name].get(r, default) for r in v.root.tolist()], dtype=float)

    one, three, first = of("one"), of("three"), of("first", v.T)
    age = (v.T - first) / DAY
    day = np.stack(
        [labels.distinct(np.where(ago == d, v.k, -1), v.author, size) for d in range(28)]
    )
    names = v.ids[v.k].tolist()
    old = [(i, a) in known for i, a in zip(names, v.author.tolist(), strict=True)]
    work = [info["people"].get(a, 1) for a in v.author.tolist()]
    youngest = np.full(size, 60.0)
    np.minimum.at(youngest, v.k, age)
    return {
        "last1": L(day[0]),
        "last3": L(labels.distinct(np.where(ago < 3, v.k, -1), v.author, size)),
        "live1": L(by_pair(v.k, v.root, one, size, "sum")),
        "live3": L(by_pair(v.k, v.root, three, size, "sum")),
        "live_top": L(by_pair(v.k, v.root, one, size, "max")),
        "new_threads": by_pair(v.k, v.root, (age <= 3).astype(float), size, "sum") / rooms,
        "root_age": L(youngest),
        "returning": by_pair(v.k, v.author, np.array(old, dtype=float), size, "sum") / people,
        "busy": by_pair(v.k, v.author, L(np.array(work, dtype=float)), size, "sum") / people,
        "peak": day.max(axis=0) / people,
        "since_peak": L(day.argmax(axis=0)),
        "starters": L(np.bincount(v.k[age * DAY == v.T - v.t], minlength=size)),
        "topic_pace": np.full(size, info["pace"]),
    }


def build(views: labels.Views, posts: pl.DataFrame) -> pl.DataFrame:
    """`posts`: mọi bài của chủ đề (t, author, root), cùng mã tác giả với bảng gán."""
    decay = 0.5 ** (1 / np.array(HALF))
    seen, known, top, low, out = {}, set(), {}, {}, []
    for T in views.times:
        v = views.past(T)
        for U in [u for u in seen if u <= T - 28 * DAY]:
            known |= seen.pop(U)
        ok = v.k >= 0
        seen[T] = set(zip(v.ids[v.k[ok]].tolist(), v.author[ok].tolist(), strict=True))
        size, week = len(v.ids), v.t >= T - 7 * DAY
        w28 = labels.distinct(v.near, v.author, size)
        w7 = labels.distinct(np.where(week, v.near, -1), v.author, size)
        hard = labels.distinct(v.k, v.author, size)
        crowd, now = max(w7.sum(), 1), dict(zip(v.ids.tolist(), w7.tolist(), strict=True))
        for i in set(top) | set(now):
            top[i] = decay * top.get(i, 0) + now.get(i, 0)
            low[i] = decay * low.get(i, 0) + crowd
        rate = np.stack([(top[i] + 0.02) / np.maximum(low[i], 1) for i in v.ids.tolist()])
        x = {f"w{w}": np.log(rate[:, j]) for j, w in enumerate(HALF)}
        x |= {"wide_level": L(w28), "wide_gap": L(w28) - L(hard), "wide_pace": L(4 * w7) - L(w28)}
        out.append(pl.DataFrame({"T": T, "narrative": v.ids} | x | at(v, posts, known)))
    return pl.concat(out)


def topic_posts(cfg: dict, end: int) -> pl.DataFrame:
    d = pl.scan_parquet(f"{cfg['paths']['processed']}/topic.parquet").select("t", "author", "root")
    d = d.filter(pl.col("t") < end).collect()
    code = [int(a[:15], 16) for a in d["author"]]
    return d.with_columns(author=pl.Series(code, dtype=pl.Int64))
