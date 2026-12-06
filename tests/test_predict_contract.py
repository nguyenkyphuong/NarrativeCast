"""Contract and anti-leakage tests for `src.inference.predict`."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from src.inference.predict import predict


class _MockModel:
    """Deterministic dummy predictor returning raw out-of-range shares to test clamping."""

    def __init__(self, raw_values: list[float]) -> None:
        self._raw = np.asarray(raw_values, dtype=np.float64)

    def predict(self, X) -> np.ndarray:
        return self._raw[: len(X)]


def _make_synthetic_inputs() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Create minimal synthetic dataset, assignments, and scope tables."""
    cutoff = pd.Timestamp("2018-05-07T00:00:00Z")
    dataset_df = pd.DataFrame(
        [
            {
                "forecast_origin_utc": cutoff,
                "history_start_utc": cutoff - pd.Timedelta(days=7),
                "history_end_utc": cutoff,
                "label_start_utc": cutoff,
                "label_end_utc": cutoff + pd.Timedelta(days=7),
                "split": "validation",
                "candidate_id": "V2_N000010",
                "historical_post_count": 5,
                "historical_total_posts": 12,
                "historical_prominence": 5 / 12,
                "historical_prev_post_count": 2,
                "historical_growth_momentum": 1.0,
                "historical_cumulative_posts": 30,
                "candidate_age_days": 60,
                "candidate_confirmed_at_origin": True,
                "historical_confirmed_post_count": 5,
                "historical_provisional_post_count": 0,
                "has_complete_previous_window": True,
            },
            {
                "forecast_origin_utc": cutoff,
                "history_start_utc": cutoff - pd.Timedelta(days=7),
                "history_end_utc": cutoff,
                "label_start_utc": cutoff,
                "label_end_utc": cutoff + pd.Timedelta(days=7),
                "split": "validation",
                "candidate_id": "V2_N000020",
                "historical_post_count": 4,
                "historical_total_posts": 12,
                "historical_prominence": 4 / 12,
                "historical_prev_post_count": 2,
                "historical_growth_momentum": 2 / 3,
                "historical_cumulative_posts": 20,
                "candidate_age_days": 45,
                "candidate_confirmed_at_origin": True,
                "historical_confirmed_post_count": 4,
                "historical_provisional_post_count": 0,
                "has_complete_previous_window": True,
            },
            {
                "forecast_origin_utc": cutoff,
                "history_start_utc": cutoff - pd.Timedelta(days=7),
                "history_end_utc": cutoff,
                "label_start_utc": cutoff,
                "label_end_utc": cutoff + pd.Timedelta(days=7),
                "split": "validation",
                "candidate_id": "V2_N000030",
                "historical_post_count": 3,
                "historical_total_posts": 12,
                "historical_prominence": 3 / 12,
                "historical_prev_post_count": 3,
                "historical_growth_momentum": 0.0,
                "historical_cumulative_posts": 10,
                "candidate_age_days": 30,
                "candidate_confirmed_at_origin": True,
                "historical_confirmed_post_count": 3,
                "historical_provisional_post_count": 0,
                "has_complete_previous_window": True,
            },
        ]
    )

    assignments_df = pd.DataFrame(
        [
            {
                "post_id": "p_hist_1",
                "timestamp": "2018-05-05T10:00:00Z",
                "available_at": "2018-05-07T00:00:00Z",
                "narrative_id": "V2_N000010",
            },
            {
                "post_id": "p_hist_2",
                "timestamp": "2018-05-04T10:00:00Z",
                "available_at": "2018-05-07T00:00:00Z",
                "narrative_id": "V2_N000020",
            },
            {
                "post_id": "p_future_leak",
                "timestamp": "2018-05-08T12:00:00Z",
                "available_at": "2018-05-14T00:00:00Z",
                "narrative_id": "V2_N000010",
            },
            {
                "post_id": "p_unavail_leak",
                "timestamp": "2018-05-06T23:00:00Z",
                "available_at": "2018-05-14T00:00:00Z",
                "narrative_id": "V2_N000010",
            },
        ]
    )

    scope_df = pd.DataFrame(
        [
            {
                "post_id": "p_hist_1",
                "publish_datetime_utc": "2018-05-05T10:00:00Z",
                "content": "Senate vote to restore FCC rules before deadline",
            },
            {
                "post_id": "p_hist_2",
                "publish_datetime_utc": "2018-05-04T10:00:00Z",
                "content": "California state bill advances in committee",
            },
            {
                "post_id": "p_future_leak",
                "publish_datetime_utc": "2018-05-08T12:00:00Z",
                "content": "FORBIDDEN_FUTURE_TOKEN should never appear in label",
            },
            {
                "post_id": "p_unavail_leak",
                "publish_datetime_utc": "2018-05-06T23:00:00Z",
                "content": "FORBIDDEN_UNAVAILABLE_TOKEN should never appear",
            },
        ]
    )
    return dataset_df, assignments_df, scope_df


class TestPredictContract(unittest.TestCase):
    def test_contract_schema_and_share_clamping(self) -> None:
        dataset_df, assignments_df, scope_df = _make_synthetic_inputs()
        bundle = {
            "model": _MockModel([-0.25, 1.45, 0.35]),
            "features": ["historical_prominence"],
            "model_version": "mock_forecaster_v1",
            "exploratory": True,
        }

        res = predict(
            cutoff="2018-05-07T00:00:00Z",
            horizon=7,
            K=3,
            dataset_df=dataset_df,
            assignments_df=assignments_df,
            scope_df=scope_df,
            model_bundle=bundle,
        )

        self.assertEqual(res["status"], "ok")
        self.assertEqual(res["cutoff_utc"], "2018-05-07T00:00:00+00:00")
        self.assertEqual(res["observed_until"], "2018-05-07T00:00:00+00:00")
        self.assertEqual(res["horizon_days"], 7)
        self.assertEqual(res["top_k"], 3)
        self.assertFalse(res["is_probability_score"])
        self.assertEqual(len(res["predictions"]), 3)

        required_item_keys = {
            "narrative_id",
            "label",
            "score_type",
            "score",
            "rank",
            "model_version",
            "observed_until",
            "examples",
        }
        for idx, item in enumerate(res["predictions"], start=1):
            self.assertTrue(required_item_keys.issubset(item.keys()))
            self.assertEqual(item["rank"], idx)
            self.assertGreaterEqual(item["score"], 0.0)
            self.assertLessEqual(item["score"], 1.0)
            self.assertEqual(item["model_version"], "mock_forecaster_v1")
            self.assertEqual(item["observed_until"], "2018-05-07T00:00:00+00:00")

        # 1.45 -> clamped to 1.0 (rank 1), 0.35 -> 0.35 (rank 2), -0.25 -> clamped to 0.0 (rank 3)
        self.assertEqual(res["predictions"][0]["narrative_id"], "V2_N000020")
        self.assertEqual(res["predictions"][0]["score"], 1.0)
        self.assertEqual(res["predictions"][1]["narrative_id"], "V2_N000030")
        self.assertEqual(res["predictions"][1]["score"], 0.35)
        self.assertEqual(res["predictions"][2]["narrative_id"], "V2_N000010")
        self.assertEqual(res["predictions"][2]["score"], 0.0)

    def test_insufficient_data_conditions(self) -> None:
        dataset_df, assignments_df, scope_df = _make_synthetic_inputs()

        # 1. Cutoff before any available origin
        res_early = predict(
            cutoff="2013-01-01T00:00:00Z",
            horizon=7,
            K=3,
            dataset_df=dataset_df,
            assignments_df=assignments_df,
            scope_df=scope_df,
        )
        self.assertEqual(res_early["status"], "insufficient_data")
        self.assertEqual(res_early["predictions"], [])

        # 2. Cutoff > 7 days after last available origin (stale)
        res_stale = predict(
            cutoff="2018-06-01T00:00:00Z",
            horizon=7,
            K=3,
            dataset_df=dataset_df,
            assignments_df=assignments_df,
            scope_df=scope_df,
        )
        self.assertEqual(res_stale["status"], "insufficient_data")
        self.assertEqual(res_stale["predictions"], [])

        # 3. Historical posts below minimum threshold
        low_hist = dataset_df.copy()
        low_hist["historical_total_posts"] = 2
        res_low = predict(
            cutoff="2018-05-07T00:00:00Z",
            horizon=7,
            K=3,
            min_historical_posts=5,
            dataset_df=low_hist,
            assignments_df=assignments_df,
            scope_df=scope_df,
        )
        self.assertEqual(res_low["status"], "insufficient_data")
        self.assertEqual(res_low["predictions"], [])

    def test_causal_labels_and_examples_no_future_leakage(self) -> None:
        dataset_df, assignments_df, scope_df = _make_synthetic_inputs()
        bundle = {
            "model": _MockModel([0.5, 0.2, 0.1]),
            "features": ["historical_prominence"],
            "model_version": "mock_forecaster_v1",
        }

        res_a = predict(
            cutoff="2018-05-07T00:00:00Z",
            horizon=7,
            K=3,
            dataset_df=dataset_df,
            assignments_df=assignments_df,
            scope_df=scope_df,
            model_bundle=bundle,
        )

        # Verify no forbidden future or unavailable tokens leaked into labels or examples
        top1 = res_a["predictions"][0]
        self.assertEqual(top1["narrative_id"], "V2_N000010")
        self.assertNotIn("forbidden_future_token", top1["label"].lower())
        self.assertNotIn("forbidden_unavailable_token", top1["label"].lower())
        example_ids = [ex["post_id"] for ex in top1["examples"]]
        self.assertEqual(example_ids, ["p_hist_1"])

        # Corrupt all future posts and re-verify exact invariance
        scope_b = scope_df.copy()
        scope_b.loc[scope_b["post_id"].isin(["p_future_leak", "p_unavail_leak"]), "content"] = "NEW_LEAK_TEXT"
        res_b = predict(
            cutoff="2018-05-07T00:00:00Z",
            horizon=7,
            K=3,
            dataset_df=dataset_df,
            assignments_df=assignments_df,
            scope_df=scope_b,
            model_bundle=bundle,
        )
        self.assertEqual(res_a, res_b)

    def test_example_forecast_json_on_disk(self) -> None:
        json_path = Path("outputs/predictions/example_forecast.json")
        if not json_path.exists():
            self.skipTest("example_forecast.json not found.")

        payload = json.loads(json_path.read_text(encoding="utf-8"))
        self.assertEqual(payload["status"], "ok")
        self.assertEqual(payload["top_k"], 3)
        self.assertFalse(payload["is_probability_score"])
        self.assertEqual(len(payload["predictions"]), 3)

        obs_until = pd.Timestamp(payload["observed_until"])
        for rank_idx, item in enumerate(payload["predictions"], start=1):
            self.assertEqual(item["rank"], rank_idx)
            self.assertGreaterEqual(item["score"], 0.0)
            self.assertLessEqual(item["score"], 1.0)
            for ex in item["examples"]:
                self.assertLess(pd.Timestamp(ex["timestamp_utc"]), obs_until)


if __name__ == "__main__":
    unittest.main()
