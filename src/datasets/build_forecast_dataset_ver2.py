
"""Availability-aware rolling-origin forecast dataset.

Uses versioned Task 3 narrative assignments.

No model training, no final registry aggregates and no
retrospective confirmation.

Primary protocol: weekly UTC, 7-day observation and horizon.
"""

from pathlib import Path

import numpy as np
import pandas as pd
import yaml


FEATURE_COLUMNS = [

    "historical_post_count",

    "historical_total_posts",

    "historical_prominence",

    "historical_prev_post_count",

    "historical_growth_momentum",

    "historical_cumulative_posts",

    "candidate_age_days",

    "candidate_confirmed_at_origin",

    "historical_confirmed_post_count",

    "historical_provisional_post_count",

    "has_complete_previous_window"
]


TARGET_COLUMNS = [

    "future_post_count",

    "future_total_posts",

    "target_prominence",

    "target_rank",

    "target_top1_hit",

    "target_top3_hit",

    "is_target_defined"
]


def utc_timestamp(value):

    return pd.to_datetime(value, utc=True)


def load_protocol(config_path):

    raw = yaml.safe_load(
        Path(config_path).read_text()
    )

    time = raw["time"]
    splits = raw["splits"]

    cfg = {

        "first_week":
            utc_timestamp(time["first_complete_week"]),

        "last_week":
            utc_timestamp(time["last_complete_week"]),

        "dataset_end":
            utc_timestamp(time["dataset_end_utc"]),

        "first_origin":
            utc_timestamp(
                splits["train"]["first_origin_utc"]
            ),

        "validation_start":
            utc_timestamp(
                splits["validation"]["start_utc"]
            ),

        "test_start":
            utc_timestamp(
                splits["test"]["start_utc"]
            ),

        "observation_days":
            int(time["observation_days"]),

        "horizon_days":
            int(time["horizon_days"]),

        "min_historical_posts":
            int(
                raw["evaluation"]
                ["min_historical_posts_for_eval"]
            )
    }

    # This implementation validates the primary protocol only.

    assert cfg["observation_days"] == 7
    assert cfg["horizon_days"] == 7

    assert raw["timezone"] == "UTC"

    assert raw["interval_convention"] == "half_open"

    return cfg


def determine_split(origin, label_end, cfg):

    if label_end > cfg["dataset_end"]:
        return None

    if origin < cfg["validation_start"]:

        return (
            "train"
            if label_end < cfg["validation_start"]
            else None
        )

    if origin < cfg["test_start"]:

        return (
            "validation"
            if label_end < cfg["test_start"]
            else None
        )

    return "test"


def validate_assignments(assignments):

    required = {

        "post_id",

        "timestamp",

        "window_start",

        "window_end",

        "available_at",

        "narrative_id",

        "is_usable_text",

        "confidence_state",

        "first_evidence_at",

        "confirmed_at"
    }

    missing = required - set(assignments.columns)

    if missing:

        raise ValueError(
            f"Missing columns: {sorted(missing)}"
        )

    posts = assignments.copy().reset_index(drop=True)

    posts["post_id"] = posts["post_id"].astype(str)

    posts["narrative_id"] = (
        posts["narrative_id"].astype("string")
    )

    assert posts["post_id"].is_unique

    assert posts["narrative_id"].notna().all()

    assert not posts["narrative_id"].isin(
        ["", "NOISE", "UNASSIGNED"]
    ).any()

    assert posts["is_usable_text"].eq(True).all()

    for col in [

        "timestamp",

        "window_start",

        "window_end",

        "available_at",

        "first_evidence_at",

        "confirmed_at"
    ]:

        posts[col] = pd.to_datetime(
            posts[col],
            utc=True,
            errors="raise"
        )

    assert posts[
        [
            "timestamp",
            "window_start",
            "window_end",
            "available_at",
            "first_evidence_at"
        ]
    ].notna().all().all()

    assert (
        posts["timestamp"] >= posts["window_start"]
    ).all()

    assert (
        posts["timestamp"] < posts["window_end"]
    ).all()

    assert posts["available_at"].eq(
        posts["window_end"]
    ).all()

    assert (
        posts["window_end"]
        - posts["window_start"]
    ).eq(pd.Timedelta(days=7)).all()

    assert posts["window_start"].dt.weekday.eq(0).all()

    assert posts["window_start"].eq(
        posts["window_start"].dt.normalize()
    ).all()

    assert (
        posts["first_evidence_at"]
        <= posts["available_at"]
    ).all()

    assert posts["confidence_state"].isin(

        ["CONFIRMED", "PROVISIONAL"]

    ).all()

    confirmed = posts[
        "confidence_state"
    ].eq("CONFIRMED")

    assert posts.loc[
        confirmed, "confirmed_at"
    ].notna().all()

    assert (

        posts.loc[confirmed, "confirmed_at"]

        <=

        posts.loc[confirmed, "available_at"]

    ).all()

    assert posts.loc[
        ~confirmed, "confirmed_at"
    ].isna().all()

    return posts


def build_forecast_dataset_ver2(

    assignments,

    config_path,

    data_as_of=None,

    max_origin=None
):

    cfg = load_protocol(config_path)

    posts = validate_assignments(assignments)

    available_until = (

        cfg["dataset_end"]

        if data_as_of is None

        else utc_timestamp(data_as_of)
    )

    # When auditing a historical prefix, unseen future
    # targets must remain undefined rather than become zero.

    posts = posts.loc[

        posts["available_at"].le(available_until)

    ].copy()

    observation = pd.Timedelta(
        days=cfg["observation_days"]
    )

    horizon = pd.Timedelta(
        days=cfg["horizon_days"]
    )

    origins = pd.date_range(

        cfg["first_origin"],

        cfg["last_week"],

        freq="W-MON"
    )

    rows = []

    calendar_rows = []

    for origin in origins:

        if origin > available_until:
            break

        if max_origin is not None:

            if origin > utc_timestamp(max_origin):
                break

        history_start = origin - observation

        previous_start = history_start - observation

        label_end = origin + horizon

        split = determine_split(
            origin, label_end, cfg
        )

        if split is None:

            calendar_rows.append({

                "forecast_origin_utc": origin,

                "label_end_utc": label_end,

                "split": "PURGED",

                "included": False,

                "candidate_count": 0
            })

            continue

        # --------------------------------------------------
        # Features: use only assignments available at origin.
        # --------------------------------------------------

        known = posts.loc[

            posts["available_at"].le(origin)

            & posts["timestamp"].lt(origin)
        ]

        history = known.loc[

            known["timestamp"].ge(history_start)
        ]

        previous = known.loc[

            known["timestamp"].ge(previous_start)

            & known["timestamp"].lt(history_start)
        ]

        # Candidate set is derived exclusively from known
        # assignments, including provisional narratives.

        first_seen = known.groupby(

            "narrative_id"

        )["available_at"].min().to_dict()

        candidates = sorted(first_seen)

        historical_total = len(history)

        previous_complete = (
            previous_start >= cfg["first_week"]
        )

        history_counts = (

            history["narrative_id"]

            .value_counts().to_dict()
        )

        previous_counts = (

            previous["narrative_id"]

            .value_counts().to_dict()
        )

        cumulative_counts = (

            known["narrative_id"]

            .value_counts().to_dict()
        )

        historical_confirmed = history.loc[

            history["confidence_state"].eq("CONFIRMED")
        ]

        confirmed_counts = (

            historical_confirmed["narrative_id"]

            .value_counts().to_dict()
        )

        # Confidence at origin comes from historical
        # observations only, not a final registry.

        confirmed_at_origin = set(

            known.loc[

                known["confirmed_at"].notna()

                & known["confirmed_at"].le(origin),

                "narrative_id"
            ]
        )

        # --------------------------------------------------
        # Targets: future assignments, only for fixed C_t.
        # --------------------------------------------------

        label_complete = (
            label_end <= available_until
        )

        if label_complete:

            future = posts.loc[

                posts["timestamp"].ge(origin)

                & posts["timestamp"].lt(label_end)

                & posts["available_at"].le(label_end)
            ]

            future_total = len(future)

            future_counts = (

                future["narrative_id"]

                .value_counts().to_dict()
            )

        else:

            future_total = np.nan
            future_counts = {}

        target_defined = bool(

            label_complete

            and future_total > 0
        )

        # Stable, deterministic tie-breaking by ID.
        # Ranking only applies to the fixed origin candidates.

        if target_defined:

            ranked_candidates = sorted(

                candidates,

                key=lambda cid: (

                    -future_counts.get(cid, 0),

                    cid
                )
            )

            ranks = {

                cid: rank

                for rank, cid in enumerate(
                    ranked_candidates,
                    start=1
                )
            }

        else:

            ranks = {}

        calendar_rows.append({

            "forecast_origin_utc": origin,

            "label_end_utc": label_end,

            "split": split,

            "included": True,

            "candidate_count": len(candidates),

            "historical_total_posts": historical_total,

            "future_total_posts": future_total,

            "is_eligible_origin":

                historical_total
                >= cfg["min_historical_posts"],

            "is_target_defined": target_defined
        })

        for cid in candidates:

            hist_count = int(
                history_counts.get(cid, 0)
            )

            prev_count = int(
                previous_counts.get(cid, 0)
            )

            confirmed_count = int(
                confirmed_counts.get(cid, 0)
            )

            future_count = (

                int(future_counts.get(cid, 0))

                if label_complete

                else np.nan
            )

            rank = ranks.get(cid, -1)

            rows.append({

                "forecast_origin_utc": origin,

                "history_start_utc": history_start,

                "history_end_utc": origin,

                "label_start_utc": origin,

                "label_end_utc": label_end,

                "split": split,

                "candidate_id": cid,

                "historical_post_count": hist_count,

                "historical_total_posts":
                    historical_total,

                "historical_prominence": (

                    hist_count / historical_total

                    if historical_total > 0

                    else 0.0
                ),

                "historical_prev_post_count":
                    prev_count,

                "historical_growth_momentum": (

                    (hist_count - prev_count)

                    / (prev_count + 1)
                ),

                "historical_cumulative_posts":

                    int(cumulative_counts[cid]),

                "candidate_age_days":

                    int((origin - first_seen[cid]).days),

                "candidate_confirmed_at_origin":

                    cid in confirmed_at_origin,

                "historical_confirmed_post_count":

                    confirmed_count,

                "historical_provisional_post_count":

                    hist_count - confirmed_count,

                "has_complete_previous_window":

                    previous_complete,

                "future_post_count": future_count,

                "future_total_posts": future_total,

                "target_prominence": (

                    future_count / future_total

                    if target_defined

                    else np.nan
                ),

                "target_rank": rank,

                "target_top1_hit": bool(

                    target_defined

                    and rank == 1

                    and future_count > 0
                ),

                "target_top3_hit": bool(

                    target_defined

                    and rank in (1, 2, 3)

                    and future_count > 0
                ),

                "is_target_defined": target_defined,

                "is_eligible_origin":

                    historical_total
                    >= cfg["min_historical_posts"]
            })

    dataset = pd.DataFrame(rows)

    calendar = pd.DataFrame(calendar_rows)

    return dataset, calendar
