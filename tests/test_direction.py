"""Mô hình hướng: không thấy tương lai, xác suất hợp lệ, nhãn đúng định nghĩa."""

import numpy as np
import polars as pl
import pytest

from narrativecast.direction import model, table
from narrativecast.direction.run import crps, rps
from narrativecast.forecast import labels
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


RULE = {"top": 5, "candidate_authors": 2, "floors": {7: (4, 3), 14: (5, 3), 28: (5, 3)}}


def fake_views(until: int, noise: int) -> labels.Views:
    """Kho giả 6 narrative; `noise` > 0 thì xáo tác giả và narrative của bài từ `until` trở đi."""
    rng, other = np.random.default_rng(1), np.random.default_rng(noise)
    t = np.sort(rng.integers(0, 24 * WEEK, 3000))
    author, root, kind = (rng.integers(a, b, 3000) for a, b in ((0, 300), (0, 200), (-1, 6)))
    if noise:
        author = np.where(t >= until, other.integers(0, 300, 3000), author)
        kind = np.where(t >= until, other.integers(-1, 6, 3000), kind)
    d = pl.DataFrame({"t": t, "author": author, "root": root, "narrative": kind, "near": kind})
    parts, alive = [], []
    for T in range(4 * WEEK, 20 * WEEK, WEEK):
        seen = pl.col("t").is_between(T - 28 * DAY, T + 28 * DAY, closed="left")
        parts.append(d.filter(seen).with_columns(T=pl.lit(T)))
        alive.append(pl.DataFrame({"narrative": np.arange(6), "born": [0] * 6, "T": [T] * 6}))
    return labels.Views(pl.concat(parts), pl.concat(alive))


def test_feature_table_ignores_posts_after_origin():
    T = 14 * WEEK
    a, b = (table.build(fake_views(T, noise), RULE) for noise in (0, 7))
    here = pl.col("T") <= T
    assert a.filter(here).equals(b.filter(here))
    assert not a.filter(~here).equals(b.filter(~here))  # phép xáo có tác dụng


def test_test_stage_needs_matching_lock(tmp_path, monkeypatch):
    from narrativecast.direction import run

    monkeypatch.setattr(run, "LOCK", tmp_path / "lock.json")
    monkeypatch.setattr(run, "digest", lambda cfg: {"model.py": "a"})
    monkeypatch.setattr(run, "committed", lambda: run.LOCK.read_text())
    with pytest.raises(SystemExit):
        run.forecast({}, "test")
    run.LOCK.write_text('{"model.py": "khác"}')
    with pytest.raises(SystemExit, match="đã đổi"):
        run.forecast({}, "test")
    run.LOCK.unlink()
    run.lock({})
    run.check_lock({})
    with pytest.raises(SystemExit):
        run.lock({})  # không ghi đè
    monkeypatch.setattr(run, "committed", lambda: "")
    with pytest.raises(SystemExit):
        run.check_lock({})


def test_tabular_block_equals_week_by_week(data):
    """Đoán cả khối phải như đoán từng tuần: tuần sau trong khối không được ảnh hưởng tuần trước."""
    import torch

    if not torch.backends.mps.is_available():
        pytest.skip("cần GPU mps")
    d = data.filter(pl.col("T") < 32 * WEEK)
    w = model.Weeks(d.sort("T", "narrative"), 28)
    p, label = np.full((len(w.c), 3), 1 / 3), np.arange(len(w.c)) % 3
    full = model.tabular(w, p, label, model.SHAPE, 0)
    first = int(w.code[~np.isnan(full).any(1)].min())
    end = w.times[first]  # chỉ giữ tuần đầu của khối: không còn hàng nào của tương lai
    short = model.Weeks(d.filter(pl.col("T") <= end).sort("T", "narrative"), 28)
    k = len(short.c)
    alone = model.tabular(short, p[:k], label[:k], model.SHAPE, 0)
    here = short.code == first
    np.testing.assert_allclose(alone[here], full[:k][here], atol=1e-3)


def test_second_version_ignores_future(data):
    import torch

    if not torch.backends.mps.is_available():
        pytest.skip("cần GPU mps")
    T, d = 55 * WEEK, data
    late = pl.col("T") + 28 * DAY > T
    fake = pl.when(late).then(pl.col("count") * 7 + 3).otherwise(pl.col("count"))
    a, b = (
        model.run(x, 28, 0, every=8, deep=True).filter(pl.col("T") <= T)
        for x in (d, d.with_columns(count=fake).filter(pl.col("T") <= T))
    )
    cols = ["p0", "p1", "p2"]
    assert a.filter(model="đủ")["p0"].is_not_nan().any()
    x, y = (d.select(cols).to_numpy() for d in (a, b))
    np.testing.assert_allclose(x, y, atol=1e-3)
