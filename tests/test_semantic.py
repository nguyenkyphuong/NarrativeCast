"""Tầng S: không nhìn tương lai, công thức đếm đúng, δ chỉ học từ nhãn đã chín."""

import numpy as np
import polars as pl
import pytest

from narrativecast.forecast import intensity, semantic
from narrativecast.narratives.space import DAY, unit_rows
from narrativecast.narratives.store import Batch, Snapshot

T = 400 * DAY


def world(seed=0, n=600):
    rng = np.random.default_rng(seed)
    centers = unit_rows(rng.normal(size=(4, 12))).astype(np.float32)
    z = unit_rows(centers[rng.integers(0, 4, n)] + 0.2 * rng.normal(size=(n, 12)))
    t = np.sort(rng.integers(0, T, n))
    batch = Batch(
        np.arange(n), t, rng.integers(0, 80, n), rng.integers(0, 60, n), z.astype(np.float32)
    )
    snap = Snapshot(T, np.array([7, 3, 9, 5]), np.zeros(4, dtype=int), centers, 0.55, 0.02)
    now = t >= T - 28 * DAY
    odds = rng.normal(20, 10, int(now.sum()))
    return batch, snap, odds, odds > 25


def test_posts_from_T_on_are_refused():
    batch, snap, odds, ok = world()
    batch.t[-1] = T
    with pytest.raises(ValueError, match="từ T trở đi"):
        semantic.at(T, snap, batch, odds, ok, 0)


def test_features_follow_narrative_not_row_order():
    batch, snap, odds, ok = world()
    a = semantic.at(T, snap, batch, odds, ok, 0)
    turn = np.array([2, 0, 3, 1])
    other = Snapshot(T, snap.ids[turn], snap.born, snap.centers[turn], 0.55, 0.02)
    b = semantic.at(T, other, batch, odds, ok, 0)
    assert np.allclose(a.to_numpy(), b.to_numpy(), atol=1e-5)


def test_one_vote_per_author():
    k, who = np.array([0, 0, 0, 1, -1]), np.array([1, 1, 2, 1, 5])
    p = np.array([0.2, 0.6, 0.5, 1.0, 1.0])
    assert np.allclose(semantic.by_author(k, who, p, 3, "max"), [1.1, 1.0, 0])
    assert np.allclose(semantic.by_author(k, who, p, 3, "mean"), [0.9, 1.0, 0])


def test_fringe_excludes_confirmed_authors():
    near, who = np.array([0, 0, 0, 1]), np.array([1, 1, 2, 1])
    sure = np.array([True, False, False, False])
    assert semantic.fringe(near, sure, who).tolist() == [-1, -1, 0, 1]


def history(weeks=20, size=30, seed=1):
    rng = np.random.default_rng(seed)
    times = [w * 7 * DAY for w in range(weeks)]
    keys = {"T": np.repeat(times, size), "narrative": np.tile(np.arange(size), weeks)}
    x = pl.DataFrame(keys | {"a": rng.normal(size=weeks * size)})
    return x, x.select("T", "narrative", count=pl.Series(rng.poisson(2, len(x))))


@pytest.mark.parametrize("h", [7, 28])
def test_intensity_ignores_outcomes_that_have_not_matured(h):
    x, y = history()
    U = 15 * 7 * DAY
    changed = y.with_columns(
        count=pl.when(pl.col("T") + h * DAY > U).then(99).otherwise(pl.col("count"))
    )

    def run(target):
        tried = [intensity.rolling(x, target, h, ["a"], "poisson", p, 0) for p in (0.1, 1.0)]
        return intensity.tuned(tried, target, h).filter(pl.col("T") <= U)

    assert run(y).equals(run(changed))
    late = intensity.rolling(x, changed, h, ["a"], "poisson", 0.1, 0)
    assert not late.equals(intensity.rolling(x, y, h, ["a"], "poisson", 0.1, 0))
