"""Đối thủ trộn cuốn chiếu và hệ số mức chỉ được dùng nhãn đã chín tại T."""

import sys
from pathlib import Path

import numpy as np
import polars as pl
import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
from s7_level import matured
from s7_main import DAY, blend, second_counts


@pytest.mark.parametrize("h", [7, 14, 28])
def test_blend_and_level_ignore_outcomes_that_have_not_matured(h):
    rng = np.random.default_rng(0)
    week = np.repeat(np.arange(30) * 7 * DAY, 20)
    now, long = rng.poisson(5, len(week)).astype(float), rng.poisson(5, len(week)).astype(float)
    count = rng.poisson((now + long) / 2 + 0.5).astype(float)
    T = 20 * 7 * DAY
    broken = np.where(week + h * DAY > T, rng.permutation(count) * 9 + 1, count)
    at = week <= T
    for f in (lambda c: blend(week, c, now, long, h), lambda c: matured(week, c, now + 0.5, h)):
        np.testing.assert_array_equal(f(count)[at], f(broken)[at])
        assert not np.array_equal(f(count)[~at], f(broken)[~at])


def test_second_counts_keep_only_authors_inside_the_future_window():
    h, A, B = 7, 100 * DAY, 107 * DAY
    rows = [  # (T, t, tác giả, narrative theo bộ hai)
        (A, A - 1, 1, 5),  # trước T
        (A, A, 2, 5),
        (A, A + 1, 2, 5),  # cùng tác giả, đếm một lần
        (A, A + h * DAY - 1, 3, 5),
        (A, A + h * DAY, 4, 5),  # đúng mốc cuối: ngoài cửa sổ
        (A, A + 2, 6, -1),  # không được gán
        (B, B, 4, 5),
    ]
    d = pl.DataFrame(rows, schema=["T", "t", "author", "second"], orient="row")
    got = {(T, i): k for T, i, k in second_counts(h, d).iter_rows()}
    assert got == {(A, 5): 2, (B, 5): 1}
