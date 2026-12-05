"""Unit and integration tests for `src.models.baselines`.

Covers all official baseline requirements:
- Popularity is NOT treated as an independent baseline alongside persistence.
- Cutoff & anti-leakage checks (test split isolation, future perturbation invariance).
- Deterministic tie-breaking on equal scores.
- Safe handling of volume=0 (historical_total_posts=0, prev_count=0, future_total_posts=0).
- Explicit score naming and non-probability score semantics.
- Same candidate set, origin, and horizon across all three baselines.
"""

from __future__ import annotations

import json
import unittest
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from src.datasets.build_forecast_dataset import SplitsConfig, TemporalLeakageError
from src.models.baselines import (
    BASELINE_SCORE_NAMES,
    NON_INDEPENDENT_REDUNDANT_BASELINES,
    OFFICIAL_BASELINES,
    PARQUET_METADATA_KEY,
    BaselineConfig,
    evaluate_baseline_predictions,
    generate_baseline_predictions,
    rank_candidates_deterministically,
    verify_popularity_not_independent,
)


def _make_synthetic_forecast_df() -> pd.DataFrame:
    """Create a multi-origin synthetic dataset spanning train, validation, and test."""
    origins = [
        ("2017-12-18T00:00:00Z", "train"),
        ("2018-01-01T00:00:00Z", "validation"),
        ("2018-01-08T00:00:00Z", "validation"),
        ("2018-01-15T00:00:00Z", "validation"),
        ("2019-01-07T00:00:00Z", "test"),
    ]
    cands = ["CAND_B", "CAND_A", "CAND_C"]
    rows = []
    for o_idx, (orig_str, split) in enumerate(origins):
        orig = pd.Timestamp(orig_str)
        # Include a zero-volume week on 2018-01-08
        if orig_str == "2018-01-08T00:00:00Z":
            hist_counts = [0, 0, 0]
            prev_counts = [2, 2, 0]
            hist_total = 0
            fut_counts = [1, 0, 0]
            fut_total = 1
        elif orig_str == "2018-01-15T00:00:00Z":
            # Undefined future target (future_total = 0)
            hist_counts = [3, 3, 0]
            prev_counts = [0, 0, 0]
            hist_total = 6
            fut_counts = [0, 0, 0]
            fut_total = 0
        else:
            hist_counts = [4, 2, 0]
            prev_counts = [1, 2, 0]
            hist_total = 6
            fut_counts = [2, 1, 0]
            fut_total = 3

        for c_idx, cid in enumerate(cands):
            hc = hist_counts[c_idx]
            pc = prev_counts[c_idx]
            fc = fut_counts[c_idx]
            rows.append(
                {
                    "forecast_origin_utc": orig,
                    "history_start_utc": orig - pd.Timedelta(days=7),
                    "history_end_utc": orig,
                    "label_start_utc": orig,
                    "label_end_utc": orig + pd.Timedelta(days=7),
                    "split": split,
                    "candidate_id": cid,
                    "historical_post_count": hc,
                    "historical_total_posts": hist_total,
                    "historical_prominence": (hc / hist_total) if hist_total > 0 else 0.0,
                    "historical_prev_post_count": pc,
                    "historical_growth_momentum": (hc - pc) / (pc + 1),
                    "future_post_count": fc,
                    "future_total_posts": fut_total,
                    "target_prominence": (fc / fut_total) if fut_total > 0 else np.nan,
                    "target_rank": c_idx + 1 if fut_total > 0 else -1,
                    "target_top1_hit": (c_idx == 0 and fc > 0),
                    "target_top3_hit": (fc > 0),
                    "is_target_defined": fut_total > 0,
                    "is_eligible_origin": hist_total >= 5,
                }
            )
    return pd.DataFrame(rows)


class TestBaselines(unittest.TestCase):
    def setUp(self) -> None:
        self.splits_cfg = (
            SplitsConfig.from_yaml(Path("configs/splits.yaml"))
            if Path("configs/splits.yaml").exists()
            else SplitsConfig()
        )

    def test_popularity_not_independent_of_persistence(self) -> None:
        """Popularity must NOT be listed or counted as an independent baseline."""
        self.assertNotIn("popularity", OFFICIAL_BASELINES)
        self.assertIn("popularity", NON_INDEPENDENT_REDUNDANT_BASELINES)
        self.assertEqual(
            OFFICIAL_BASELINES,
            ("persistence", "moving_average_share", "growth_momentum"),
        )
        df = _make_synthetic_forecast_df()
        val_df = df[df["split"] == "validation"]
        res = verify_popularity_not_independent(val_df)
        self.assertTrue(res["rank_identical"])
        self.assertGreater(res["checked_rows"], 0)

    def test_cutoff_and_future_perturbation_invariance(self) -> None:
        """Test split and future validation origins must never influence earlier predictions."""
        df_a = _make_synthetic_forecast_df()
        df_b = df_a.copy()

        # Corrupt test rows and future/target columns in validation
        test_mask = df_b["split"] == "test"
        df_b.loc[test_mask, "historical_post_count"] = 9999
        df_b.loc[test_mask, "historical_prominence"] = 0.99

        val_mask = df_b["split"] == "validation"
        df_b.loc[val_mask, "future_post_count"] = 500
        df_b.loc[val_mask, "target_prominence"] = 0.5

        preds_a, _ = generate_baseline_predictions(df_a, BaselineConfig(ma_window=4), self.splits_cfg)
        preds_b, _ = generate_baseline_predictions(df_b, BaselineConfig(ma_window=4), self.splits_cfg)

        cols_to_compare = ["model_name", "forecast_origin_utc", "candidate_id", "predicted_score", "predicted_rank"]
        pd.testing.assert_frame_equal(
            preds_a[cols_to_compare].reset_index(drop=True),
            preds_b[cols_to_compare].reset_index(drop=True),
        )

        # Corrupting a later validation origin (2018-01-15) must not alter 2018-01-01
        df_c = df_a.copy()
        later_mask = df_c["forecast_origin_utc"] > pd.Timestamp("2018-01-01T00:00:00Z")
        df_c.loc[later_mask, "historical_prominence"] = 0.99
        preds_c, _ = generate_baseline_predictions(df_c, BaselineConfig(ma_window=4), self.splits_cfg)

        early_a = preds_a[preds_a["forecast_origin_utc"] == pd.Timestamp("2018-01-01T00:00:00Z")][cols_to_compare]
        early_c = preds_c[preds_c["forecast_origin_utc"] == pd.Timestamp("2018-01-01T00:00:00Z")][cols_to_compare]
        pd.testing.assert_frame_equal(early_a.reset_index(drop=True), early_c.reset_index(drop=True))

        # Validation origin with label_end >= test_start must raise TemporalLeakageError
        df_bad = df_a.copy()
        df_bad.loc[df_bad["split"] == "validation", "label_end_utc"] = pd.Timestamp("2019-01-01T00:00:00Z")
        with self.assertRaises(TemporalLeakageError):
            generate_baseline_predictions(df_bad, BaselineConfig(), self.splits_cfg)

    def test_deterministic_tie_breaking(self) -> None:
        """Equal scores must tie-break deterministically by candidate_id regardless of row order."""
        orig = pd.Timestamp("2018-01-01T00:00:00Z")
        df1 = pd.DataFrame(
            {
                "origin": [orig, orig, orig, orig],
                "candidate_id": ["CAND_C", "CAND_A", "CAND_B", "CAND_D"],
                "score": [0.25, 0.25, 0.50, 0.0],
            }
        )
        df2 = df1.iloc[[3, 0, 2, 1]].copy()  # Shuffled row order

        r1 = rank_candidates_deterministically(df1["score"], df1["candidate_id"], df1["origin"])
        r2 = rank_candidates_deterministically(df2["score"], df2["candidate_id"], df2["origin"])

        map1 = dict(zip(df1["candidate_id"], r1))
        map2 = dict(zip(df2["candidate_id"], r2))
        self.assertEqual(map1, {"CAND_B": 1, "CAND_A": 2, "CAND_C": 3, "CAND_D": 4})
        self.assertEqual(map1, map2)

    def test_zero_volume_handling(self) -> None:
        """Volume=0 in history, prev window, or future must produce finite scores without ZeroDivisionError."""
        df = _make_synthetic_forecast_df()
        preds, _ = generate_baseline_predictions(df, BaselineConfig(ma_window=4), self.splits_cfg)

        zero_hist = preds[preds["forecast_origin_utc"] == pd.Timestamp("2018-01-08T00:00:00Z")]
        self.assertFalse(zero_hist.empty)
        self.assertTrue(np.isfinite(zero_hist["predicted_score"]).all())

        pers_zero = zero_hist[zero_hist["model_name"] == "persistence"]
        self.assertTrue((pers_zero["predicted_score"] == 0.0).all())

        # On 2018-01-15, prev_count == 0 and hist_count == 3 -> growth_momentum == 3.0 (> 1, non-prob)
        mom_15 = preds[
            (preds["forecast_origin_utc"] == pd.Timestamp("2018-01-15T00:00:00Z"))
            & (preds["model_name"] == "growth_momentum")
        ].set_index("candidate_id")
        self.assertAlmostEqual(float(mom_15.loc["CAND_A", "predicted_score"]), 3.0)
        self.assertFalse(bool(mom_15.loc["CAND_A", "is_target_defined"]))

        # Evaluation must ignore undefined future_total_posts=0 without crashing
        metrics = evaluate_baseline_predictions(preds)
        self.assertIn("persistence", metrics)
        self.assertEqual(metrics["persistence"]["evaluated_origins"], 1)  # only 2018-01-01 is eligible & defined

    def test_score_names_and_non_probability_semantics(self) -> None:
        """Score names must match contract and never claim probability semantics."""
        df = _make_synthetic_forecast_df()
        preds, manifest = generate_baseline_predictions(df, BaselineConfig(ma_window=4), self.splits_cfg)

        self.assertFalse(bool(preds["is_probability_score"].any()))
        self.assertFalse(manifest["config"]["is_probability_score"])
        for model_name, expected_score_name in BASELINE_SCORE_NAMES.items():
            sub = preds[preds["model_name"] == model_name]
            self.assertEqual(set(sub["score_name"].unique()), {expected_score_name})

        # growth_momentum is signed and unbounded (can be negative)
        mom = preds[preds["model_name"] == "growth_momentum"]["predicted_score"]
        self.assertLess(float(mom.min()), 0.0)

    def test_generated_validation_artifact_on_disk(self) -> None:
        """Verify outputs/predictions/baselines_validation.parquet on disk."""
        pq_path = Path("outputs/predictions/baselines_validation.parquet")
        if not pq_path.exists():
            self.skipTest("Generated baselines_validation.parquet not found.")

        df = pd.read_parquet(pq_path)
        self.assertEqual(set(df["model_name"].unique()), set(OFFICIAL_BASELINES))
        self.assertEqual(set(df["split"].unique()), {"validation"})
        self.assertEqual(str(df["forecast_origin_utc"].dt.tz), "UTC")
        self.assertLess(df["label_end_utc"].max(), self.splits_cfg.test_start_utc)
        self.assertGreaterEqual(df["forecast_origin_utc"].min(), self.splits_cfg.validation_start_utc)
        self.assertTrue(np.isfinite(df["predicted_score"]).all())
        self.assertFalse(bool(df["is_probability_score"].any()))

        # Exact same candidate set and origin count across all 3 baselines
        counts_per_model = df.groupby("model_name").size().to_dict()
        self.assertEqual(len(set(counts_per_model.values())), 1)
        origins_per_model = df.groupby("model_name")["forecast_origin_utc"].nunique().to_dict()
        self.assertEqual(origins_per_model, {m: 52 for m in OFFICIAL_BASELINES})

        table = pq.read_table(pq_path)
        meta = json.loads(table.schema.metadata[PARQUET_METADATA_KEY].decode("utf-8"))
        self.assertTrue(meta["integrity_checks"]["popularity_vs_persistence"]["rank_identical"])
        self.assertTrue(meta["integrity_checks"]["same_candidate_origin_horizon_across_all_models"])


if __name__ == "__main__":
    unittest.main()
