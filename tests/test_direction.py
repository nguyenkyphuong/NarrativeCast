"""Mô hình hướng: không thấy tương lai, xác suất hợp lệ, nhãn đúng định nghĩa."""

import numpy as np
import polars as pl
import pytest

from narrativecast.direction import model, table
from narrativecast.direction.run import crps, rps
from narrativecast.narratives.space import DAY

WEEK = 7 * DAY


@pytest.fixture(scope="module")
def data():
    rng, rows = np.random.default_rng(0), []
    rate = rng.gamma(0.8, 6, 24)
    for j in range(60):
        rate = rate * np.exp(rng.normal(0, 0.1, 24))
        n, c = rng.poisson(rate), rng.poisson(rate)
        x = {k: rng.normal(size=24) for k in model.SHAPE + model.SEMANTIC}
        x |= {f"ema{w}": n / 4 for w in table.HALF}
        x |= {"T": np.full(24, j * WEEK), "narrative": np.arange(24), "n28": n, "count": c}
        rows.append(pl.DataFrame(x | {"hard_long": np.log1p(rate)}))
    return pl.concat(rows)


@pytest.fixture(scope="module")
def got(data):
    return model.run(data, 28, 0, every=8)


def test_future_labels_do_not_change_forecast(data, got):
    T = 50 * WEEK
    late = pl.col("T") + 28 * DAY > T
    fake = pl.when(late).then(pl.col("count") * 7 + 3).otherwise(pl.col("count"))
    other = model.run(data.with_columns(count=fake), 28, 0, every=8)
    cols = ["m", "r", "p0", "p1", "p2"]
    here = pl.col("T") <= T
    a, b = (d.filter(here).select(cols).fill_null(-1).to_numpy() for d in (got, other))
    np.testing.assert_array_equal(a, b)
    ripe = pl.col("T") > T + 28 * DAY
    after = [d.filter(ripe)["m"].fill_null(0).to_numpy() for d in (got, other)]
    assert not np.array_equal(*after)  # phép thử có tác dụng: nhãn đã chín thì phải làm đổi


def test_later_rows_do_not_change_forecast(data, got):
    T = 50 * WEEK
    short = model.run(data.filter(pl.col("T") <= T), 28, 0, every=8)
    cols = ["m", "r", "p0", "p1", "p2"]
    a = got.filter(pl.col("T") <= T).select(cols).fill_null(-1).to_numpy()
    np.testing.assert_array_equal(a, short.select(cols).fill_null(-1).to_numpy())


def test_probabilities_sum_to_one(got):
    p = got.select("p0", "p1", "p2").to_numpy()
    p = p[~np.isnan(p).any(1)]
    assert len(p) and (p >= 0).all()
    np.testing.assert_allclose(p.sum(1), 1)


def test_direction_needs_evidence():
    assert model.direction(np.array([3, 30, 0]), np.array([3, 10, 10]), 1.0).tolist() == [1, 2, 0]


def test_scores():
    sure = np.array([[0.0, 0.0, 1.0]])
    assert rps(sure, np.array([2]))[0] == 0 and rps(sure, np.array([0]))[0] == 2
    assert crps(np.array([5.0]), np.array([1e6]), np.array([5.0]))[0] < crps(
        np.array([5.0]), np.array([1e6]), np.array([15.0]))[0]  # fmt: skip
