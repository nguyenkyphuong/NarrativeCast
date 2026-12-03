import numpy as np
import pandas as pd
import pytest

from src.datasets.build_emerging_labels_ver1 import (
    emerging_label,
    build_emerging_labels,
)


@pytest.mark.parametrize(
    "args, expected",
    [
        ((False, True, .05, .20, 4), 1),
        ((True, True, .20, .40, 8), 0),
        ((False, False, .01, .20, 4), 0),
        ((False, True, .05, .14, 3), 0),
        ((False, True, .20, .30, 3), 1),
        ((False, True, 0., .50, 1), 0),
        ((False, True, 0., .20, 2), 1),
        ((False, True, 0., .25, 5), 1),
        ((False, True, .05, .25, 2), 1),
        ((False, True, .20, .20, 4), 0),
        (
            (False, True, 0., .50, 5, False, True),
            None,
        ),
        (
            (False, False, .10, np.nan, 0, True, False),
            None,
        ),
    ],
)
def test_scalar_definition(args, expected):
    actual = emerging_label(*args)

    if expected is None:
        assert pd.isna(actual)
    else:
        assert actual == expected


def synthetic_dataset():
    return pd.DataFrame({
        "forecast_origin_utc": pd.to_datetime(
            ["2017-01-02"] * 4, utc=True
        ),
        "candidate_id": ["A", "B", "C", "D"],
        "split": ["train"] * 4,
        "historical_post_count": [4, 3, 1, 1],
        "historical_prominence": [
            4/9, 3/9, 1/9, 1/9,
        ],
        "future_post_count": [4, 3, 1, 4],
        "target_prominence": [
            4/12, 3/12, 1/12, 4/12,
        ],
        "target_rank": [1, 3, 4, 2],
        "target_top3_hit": [
            True, True, False, True,
        ],
        "is_eligible_origin": [True] * 4,
        "is_target_defined": [True] * 4,
    })


def test_tie_sensitive_transition():
    out = build_emerging_labels(
        synthetic_dataset()
    ).set_index("candidate_id")

    assert out.loc["D", "target_emerging"] == 1
    assert not out.loc["D", "tie_robust_positive"]
    assert out["target_emerging"].sum() == 1


def test_ineligible_origin():
    x = synthetic_dataset()
    x["is_eligible_origin"] = False

    out = build_emerging_labels(x)

    assert out["target_emerging"].isna().all()


def test_undefined_target():
    x = synthetic_dataset()
    x["is_target_defined"] = False
    x["target_prominence"] = np.nan

    out = build_emerging_labels(x)

    assert out["target_emerging"].isna().all()


def test_test_split_rejected():
    x = synthetic_dataset()
    x["split"] = "test"

    with pytest.raises(ValueError):
        build_emerging_labels(x)


def test_duplicate_key_rejected():
    x = synthetic_dataset()

    x = pd.concat(
        [x, x.iloc[[0]]],
        ignore_index=True,
    )

    with pytest.raises(AssertionError):
        build_emerging_labels(x)
