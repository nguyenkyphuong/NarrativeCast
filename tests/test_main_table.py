"""Đối thủ trộn cuốn chiếu và hệ số mức chỉ được dùng nhãn đã chín tại T."""

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
from s7_level import matured
from s7_main import DAY, blend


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
