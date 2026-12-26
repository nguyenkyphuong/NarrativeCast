"""Chấm dự báo đăng ký trước: nhãn, cách đếm và mốc thời gian (không cần dữ liệu thật)."""

import numpy as np
import polars as pl
import pytest

from narrativecast.narratives.space import epoch
from narrativecast.registered import collect, score


def test_people_counts_distinct_authors_and_skips_unmatched():
    rows = pl.DataFrame({"T": [1] * 5, "author": [7, 7, 8, 9, 9], "k": [0, 0, 0, -1, 2]})
    got = score.people(rows, "k", "c").sort("narrative")
    assert got["narrative"].to_list() == [0, 2]
    assert got["c"].to_list() == [2, 1]


def test_label_uses_share_not_raw_count():
    n = np.array([20, 20, 20])
    assert score.label(n, n * 3).tolist() == [1, 1, 1]  # cả chủ đề tăng gấp ba: không ai đổi phần
    assert score.label(n, np.array([40, 20, 2])).tolist() == [2, 1, 0]


def test_label_is_stable_when_every_count_loses_the_same_part():
    n, c = np.array([40, 40, 40]), np.array([80, 40, 10])
    assert score.label(n, c).tolist() == score.label(n, (c * 0.9).astype(int)).tolist()


def test_gain_sign():
    assert score.gain(np.array([1.0]), np.array([2.0])) == "+50,0%"
    assert score.gain(np.array([3.0]), np.array([2.0])) == "-50,0%"


def test_month_boundary_is_utc():
    assert collect.month_of(epoch("2027-01-01") - 1) == "2026-12"
    assert collect.month_of(epoch("2027-01-01")) == "2027-01"


def test_label_with_unsigned_counts_treats_zero_as_a_fall():
    """Lỗi S6b: UInt32 làm 0 − 1 tràn, narrative mất hết người bị ghi là tăng."""
    n = np.array([20, 20, 20], np.uint32)
    assert score.label(n, np.array([40, 20, 0], np.uint32)).tolist()[2] == 0


def test_coverage_guard_rejects_data_that_stops_early():
    end = epoch("2026-12-28")
    score.covered(end, end - 60)
    with pytest.raises(ValueError):
        score.covered(end, epoch("2026-12-26"))


def test_pooled_table_keeps_a_measure_missing_from_the_first_origin():
    e = {"đủ": np.array([1.0]), "trộn": np.array([2.0])}
    lines = score.table([{("chính", "A"): e}, {("chính", "A"): e, ("chính", "B"): e}])
    assert any("| B | 1 |" in x for x in lines) and any("| A | 2 |" in x for x in lines)
