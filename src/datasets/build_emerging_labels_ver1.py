"""NarrativeCast Emerging label definition V1.

Target-only module.
No model fitting, feature generation or TEST analysis.
"""

import numpy as np
import pandas as pd

LABEL_VERSION = "emerging_ver1"
CONFIG_ID = "D3_K3_D0.1_M2"

K = 3
DELTA = 0.10
MIN_SUPPORT = 2
EPS = 1e-12

KEY = [
    "forecast_origin_utc",
    "candidate_id",
    "split",
]

REQUIRED = KEY + [
    "historical_post_count",
    "historical_prominence",
    "future_post_count",
    "target_prominence",
    "target_rank",
    "target_top3_hit",
    "is_eligible_origin",
    "is_target_defined",
]


def emerging_label(
    historical_topk,
    future_topk,
    historical_prominence,
    future_prominence,
    future_count,
    eligible=True,
    target_defined=True,
):
    if not eligible or not target_defined:
        return pd.NA

    return int(
        not historical_topk
        and future_topk
        and (
            future_prominence
            - historical_prominence
            >= DELTA - EPS
        )
        and future_count >= MIN_SUPPORT
    )


def stable_rank(df, count_col):
    ordered = df.sort_values(
        [
            "forecast_origin_utc",
            count_col,
            "candidate_id",
        ],
        ascending=[True, False, True],
        kind="mergesort",
    )

    return (
        ordered.groupby(
            "forecast_origin_utc",
            sort=False,
        )
        .cumcount()
        .add(1)
        .reindex(df.index)
        .astype("int64")
    )


def build_emerging_labels(dataset):
    missing = set(REQUIRED) - set(dataset.columns)

    if missing:
        raise ValueError(
            f"Missing columns: {sorted(missing)}"
        )

    x = dataset[REQUIRED].copy().reset_index(drop=True)

    if x.empty:
        raise ValueError("Empty input dataset.")

    # Do not normalize stored split identifiers:
    # preserve exact keys for downstream joins.
    splits = set(x["split"].str.upper())

    if not splits.issubset({"TRAIN", "VALIDATION"}):
        raise ValueError(
            "V1 development label builder accepts "
            "TRAIN/VALIDATION only."
        )

    assert x[KEY].notna().all().all()
    assert not x.duplicated(KEY).any()

    origin = "forecast_origin_utc"

    assert (
        x.groupby(origin)["split"].nunique().eq(1)
    ).all()

    for flag in [
        "is_eligible_origin",
        "is_target_defined",
    ]:
        assert x[flag].isin([True, False]).all()
        assert (
            x.groupby(origin)[flag].nunique().eq(1)
        ).all()

    usable = (
        x["is_eligible_origin"]
        & x["is_target_defined"]
    )

    historical_rank = stable_rank(
        x, "historical_post_count"
    )

    historical_top3 = (
        historical_rank.le(K)
        & x["historical_post_count"].gt(0)
    )

    labels = pd.Series(
        pd.NA, index=x.index, dtype="Int8"
    )

    robust = pd.Series(
        pd.NA, index=x.index, dtype="boolean"
    )

    u = x.loc[usable].copy()

    if not u.empty:
        assert u[
            [
                "historical_post_count",
                "future_post_count",
                "historical_prominence",
                "target_prominence",
            ]
        ].notna().all().all()

        assert u["historical_prominence"].between(
            0, 1
        ).all()

        assert u["target_prominence"].between(
            0, 1
        ).all()

        future_rank = stable_rank(
            u, "future_post_count"
        )

        assert future_rank.eq(
            u["target_rank"]
        ).all()

        future_top3 = (
            future_rank.le(K)
            & u["future_post_count"].gt(0)
        )

        assert future_top3.eq(
            u["target_top3_hit"]
        ).all()

        condition = (
            (
                u["target_prominence"]
                - u["historical_prominence"]
            ).ge(DELTA - EPS)
            & u["future_post_count"].ge(MIN_SUPPORT)
        )

        primary = (
            ~historical_top3.loc[u.index]
            & future_top3
            & condition
        )

        labels.loc[u.index] = primary.astype("Int8")

        hist_best = (
            u.groupby(origin)["historical_post_count"]
            .rank(method="min", ascending=False)
        )

        future_worst = (
            u.groupby(origin)["future_post_count"]
            .rank(method="max", ascending=False)
        )

        robust_values = (
            (
                u["historical_post_count"].eq(0)
                | hist_best.gt(K)
            )
            & future_worst.le(K)
            & condition
        )

        assert not (
            robust_values & ~primary
        ).any()

        robust.loc[u.index] = robust_values.astype(
            "boolean"
        )

    out = x[KEY].copy()

    out["target_emerging"] = labels

    out["is_eligible_origin"] = x[
        "is_eligible_origin"
    ].astype(bool)

    out["is_target_defined"] = x[
        "is_target_defined"
    ].astype(bool)

    out["historical_top3_hit"] = historical_top3

    out["tie_robust_positive"] = robust

    out["label_version"] = LABEL_VERSION

    assert out.loc[
        ~usable, "target_emerging"
    ].isna().all()

    assert out.loc[
        usable, "target_emerging"
    ].isin([0, 1]).all()

    assert out.loc[
        ~usable, "tie_robust_positive"
    ].isna().all()

    assert (
        out.groupby(origin)["target_emerging"]
        .sum().le(K).all()
    )

    return out
