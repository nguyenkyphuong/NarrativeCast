"""Official forecasting baselines for NarrativeCast (ND5).

Implements three non-redundant baseline predictors on the exact same candidate set,
forecast origins, and forecast horizon:
1. `persistence`: current-week observed prominence share `historical_prominence`.
2. `moving_average_share`: causal rolling mean of `historical_prominence` over the
   most recent `ma_window` weekly origins (<= origin t) per candidate.
3. `growth_momentum`: signed short-term growth index
   `(historical_post_count - historical_prev_post_count) / (historical_prev_post_count + 1)`.

Note on scientific independence:
`popularity` (ranking by `historical_post_count`) is strictly rank-equivalent to
`persistence` (ranking by `historical_prominence = historical_post_count / historical_total_posts`)
within any fixed origin with `historical_total_posts > 0`. Therefore, `popularity`
is NOT included or counted as an independent baseline.
"""

from __future__ import annotations

import argparse
import json
import logging
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
from scipy.stats import spearmanr

from src.datasets.build_forecast_dataset import SplitsConfig, TemporalLeakageError

logger = logging.getLogger("NarrativeCast.Baselines")
if not logger.handlers:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s :: %(message)s",
    )

DEFAULT_DATASET_PATH = Path("data/features/forecast_dataset_ver2.parquet")
DEFAULT_SPLITS_CONFIG = Path("configs/splits.yaml")
DEFAULT_CONTRACT_PATH = Path("data/features/forecast_feature_contract_ver2.json")
DEFAULT_OUTPUT_PARQUET = Path("outputs/predictions/baselines_validation.parquet")
DEFAULT_OUTPUT_MANIFEST = Path("outputs/predictions/baselines_validation_manifest.json")

PARQUET_METADATA_KEY = b"narrativecast_baselines_metadata"

OFFICIAL_BASELINES: Tuple[str, ...] = (
    "persistence",
    "moving_average_share",
    "growth_momentum",
)

# Popularity is rank-identical to persistence within an origin and must NOT be
# treated as an independent baseline.
NON_INDEPENDENT_REDUNDANT_BASELINES: Tuple[str, ...] = ("popularity",)

BASELINE_SCORE_NAMES: Dict[str, str] = {
    "persistence": "historical_prominence_share",
    "moving_average_share": "moving_average_share_w4",
    "growth_momentum": "growth_momentum_index",
}

SHARE_SCALE_BASELINES = frozenset({"persistence", "moving_average_share"})

TARGET_AND_FUTURE_COLUMNS = frozenset(
    {
        "future_post_count",
        "future_total_posts",
        "target_prominence",
        "target_rank",
        "target_top1_hit",
        "target_top3_hit",
        "is_target_defined",
    }
)


@dataclass(frozen=True)
class BaselineConfig:
    """Configuration for official baseline predictions."""

    ma_window: int = 4
    target_split: str = "validation"
    splits_config_path: Path = DEFAULT_SPLITS_CONFIG
    feature_contract_path: Path = DEFAULT_CONTRACT_PATH

    def __post_init__(self) -> None:
        if self.ma_window < 1:
            raise ValueError(f"ma_window must be >= 1, got {self.ma_window}.")
        if self.target_split not in {"train", "validation", "test"}:
            raise ValueError(f"Invalid target_split: {self.target_split!r}.")

    @property
    def score_names(self) -> Dict[str, str]:
        return {
            "persistence": "historical_prominence_share",
            "moving_average_share": f"moving_average_share_w{self.ma_window}",
            "growth_momentum": "growth_momentum_index",
        }


def validate_cutoff_and_split_integrity(
    df: pd.DataFrame,
    target_split: str,
    splits_cfg: SplitsConfig,
) -> pd.DataFrame:
    """Filter strictly to causal history before test cutoff and verify boundaries."""
    required = {
        "forecast_origin_utc",
        "history_start_utc",
        "history_end_utc",
        "label_start_utc",
        "label_end_utc",
        "split",
        "candidate_id",
        "historical_post_count",
        "historical_total_posts",
        "historical_prominence",
        "historical_prev_post_count",
        "historical_growth_momentum",
    }
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Input dataset missing required columns: {sorted(missing)}")

    work = df.copy()
    for col in (
        "forecast_origin_utc",
        "history_start_utc",
        "history_end_utc",
        "label_start_utc",
        "label_end_utc",
    ):
        work[col] = pd.to_datetime(work[col], utc=True, errors="coerce")
        if work[col].isna().any():
            raise ValueError(f"Column {col} contains null or invalid timestamps.")

    if target_split == "validation":
        # Never touch test rows when computing validation features/predictions.
        if (work["split"] == "test").any():
            work = work[work["split"] != "test"].copy()
        target_rows = work[work["split"] == "validation"]
        if target_rows.empty:
            raise ValueError("No validation rows found in input dataset.")
        if (target_rows["forecast_origin_utc"] < splits_cfg.validation_start_utc).any():
            raise TemporalLeakageError("Validation split contains origins before validation_start_utc.")
        if (target_rows["label_end_utc"] >= splits_cfg.test_start_utc).any():
            raise TemporalLeakageError(
                "Validation split violates cutoff: label_end_utc >= test_start_utc."
            )
    elif target_split == "train":
        work = work[work["split"] == "train"].copy()
        if work.empty:
            raise ValueError("No train rows found in input dataset.")
        if (work["label_end_utc"] >= splits_cfg.validation_start_utc).any():
            raise TemporalLeakageError(
                "Train split violates cutoff: label_end_utc >= validation_start_utc."
            )
    elif target_split == "test":
        target_rows = work[work["split"] == "test"]
        if target_rows.empty:
            raise ValueError("No test rows found in input dataset.")
        if (target_rows["forecast_origin_utc"] < splits_cfg.test_start_utc).any():
            raise TemporalLeakageError("Test split contains origins before test_start_utc.")
        if (target_rows["label_end_utc"] > splits_cfg.dataset_end_utc).any():
            raise TemporalLeakageError("Test split exceeds dataset_end_utc.")

    if not bool((work["history_end_utc"] <= work["forecast_origin_utc"]).all()):
        raise TemporalLeakageError("History window extends past forecast_origin_utc.")
    if not bool((work["label_start_utc"] >= work["forecast_origin_utc"]).all()):
        raise TemporalLeakageError("Label window starts before forecast_origin_utc.")

    # Unique (forecast_origin_utc, candidate_id) invariant
    if work.duplicated(subset=["forecast_origin_utc", "candidate_id"]).any():
        raise ValueError("Duplicate (forecast_origin_utc, candidate_id) pairs detected.")

    return work


def _safe_prominence_series(df: pd.DataFrame) -> pd.Series:
    """Return historical prominence share, guaranteeing 0.0 when historical_total_posts == 0."""
    total = df["historical_total_posts"].to_numpy(dtype=np.float64)
    count = df["historical_post_count"].to_numpy(dtype=np.float64)
    stored = df["historical_prominence"].to_numpy(dtype=np.float64)

    safe_div = np.where(total > 0.0, count / np.where(total > 0.0, total, 1.0), 0.0)
    # Use stored prominence when total > 0 and finite, otherwise fall back to safe_div
    valid_stored = (total > 0.0) & np.isfinite(stored)
    out = np.where(valid_stored, stored, safe_div)
    out = np.where(np.isfinite(out), out, 0.0)
    return pd.Series(out, index=df.index, dtype=np.float64)


def _safe_growth_momentum_series(df: pd.DataFrame) -> pd.Series:
    """Compute signed growth momentum `(c_t - c_{t-1}) / (c_{t-1} + 1)` safely for volume=0."""
    curr = df["historical_post_count"].to_numpy(dtype=np.float64)
    prev = df["historical_prev_post_count"].to_numpy(dtype=np.float64)
    computed = (curr - prev) / (np.maximum(prev, 0.0) + 1.0)
    computed = np.where(np.isfinite(computed), computed, 0.0)
    return pd.Series(computed, index=df.index, dtype=np.float64)


def compute_moving_average_share(
    causal_df: pd.DataFrame,
    ma_window: int = 4,
) -> pd.Series:
    """Compute causal rolling mean of `historical_prominence` over <= `ma_window` origins <= t.

    Operates strictly on past-and-current origins sorted chronologically per candidate_id
    so no future origin (> t) can influence origin t.
    """
    if ma_window < 1:
        raise ValueError(f"ma_window must be >= 1, got {ma_window}.")

    tmp = causal_df[["forecast_origin_utc", "candidate_id"]].copy()
    tmp["_share"] = _safe_prominence_series(causal_df)
    tmp = tmp.sort_values(["candidate_id", "forecast_origin_utc"], kind="mergesort")

    rolled = (
        tmp.groupby("candidate_id", sort=False)["_share"]
        .rolling(window=ma_window, min_periods=1)
        .mean()
        .reset_index(level=0, drop=True)
    )
    rolled = rolled.reindex(causal_df.index).fillna(0.0).astype(np.float64)
    return rolled


def rank_candidates_deterministically(
    scores: pd.Series,
    candidate_ids: pd.Series,
    origins: pd.Series,
) -> pd.Series:
    """Rank candidates 1..N within each origin using deterministic tie-breaking (-score, candidate_id)."""
    work = pd.DataFrame(
        {
            "_orig_idx": scores.index,
            "origin": origins.values,
            "score": pd.to_numeric(scores, errors="coerce").fillna(-np.inf).to_numpy(dtype=np.float64),
            "neg_score": -pd.to_numeric(scores, errors="coerce").fillna(-np.inf).to_numpy(dtype=np.float64),
            "candidate_id": candidate_ids.astype(str).values,
        }
    )
    work = work.sort_values(
        by=["origin", "neg_score", "candidate_id"],
        ascending=[True, True, True],
        kind="mergesort",
    )
    work["rank"] = work.groupby("origin", sort=False).cumcount() + 1
    ranked = work.set_index("_orig_idx")["rank"].reindex(scores.index).astype(np.int64)
    return ranked


def verify_popularity_not_independent(df: pd.DataFrame) -> Dict[str, Any]:
    """Verify mathematically that popularity (count) and persistence (share) induce identical rankings."""
    positive_vol = df[df["historical_total_posts"] > 0]
    if positive_vol.empty:
        return {"checked_rows": 0, "rank_identical": True}

    pers_rank = rank_candidates_deterministically(
        _safe_prominence_series(positive_vol),
        positive_vol["candidate_id"],
        positive_vol["forecast_origin_utc"],
    )
    pop_rank = rank_candidates_deterministically(
        positive_vol["historical_post_count"].astype(np.float64),
        positive_vol["candidate_id"],
        positive_vol["forecast_origin_utc"],
    )
    identical = bool((pers_rank.to_numpy() == pop_rank.to_numpy()).all())
    if not identical:
        raise AssertionError(
            "Expected popularity and persistence to produce identical rankings within positive-volume origins."
        )
    return {
        "checked_rows": int(len(positive_vol)),
        "rank_identical": identical,
        "policy": "popularity_excluded_as_redundant_with_persistence",
    }


def generate_baseline_predictions(
    df: pd.DataFrame,
    config: BaselineConfig = BaselineConfig(),
    splits_cfg: Optional[SplitsConfig] = None,
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """Run all three official baselines on the exact same candidate set, origins, and horizon."""
    if splits_cfg is None:
        if config.splits_config_path.exists():
            splits_cfg = SplitsConfig.from_yaml(config.splits_config_path)
        else:
            splits_cfg = SplitsConfig()

    # Enforce cutoff and ensure test rows are dropped before computing validation features.
    causal_df = validate_cutoff_and_split_integrity(df, config.target_split, splits_cfg)

    # Extract strictly non-future feature view for scoring (guards against target/future usage).
    feature_only_cols = [c for c in causal_df.columns if c not in TARGET_AND_FUTURE_COLUMNS]
    feat_df = causal_df[feature_only_cols].copy()

    # Verify popularity vs persistence equivalence on target split
    target_mask = feat_df["split"] == config.target_split
    pop_check = verify_popularity_not_independent(feat_df.loc[target_mask])

    # Compute scores on causal history (train + validation up to origin t for MA)
    pers_all = _safe_prominence_series(feat_df)
    ma_all = compute_moving_average_share(feat_df, ma_window=config.ma_window)
    mom_all = _safe_growth_momentum_series(feat_df)

    # Slice down to the requested split (all 3 models share the exact same rows!)
    target_meta = causal_df.loc[target_mask].copy().reset_index(drop=True)
    scores_by_model: Dict[str, pd.Series] = {
        "persistence": pers_all.loc[target_mask].reset_index(drop=True),
        "moving_average_share": ma_all.loc[target_mask].reset_index(drop=True),
        "growth_momentum": mom_all.loc[target_mask].reset_index(drop=True),
    }

    score_names = config.score_names
    frames: List[pd.DataFrame] = []

    optional_eval_cols = [
        "target_prominence",
        "target_rank",
        "target_top1_hit",
        "target_top3_hit",
        "is_target_defined",
        "is_eligible_origin",
        "historical_post_count",
        "historical_total_posts",
        "future_post_count",
        "future_total_posts",
    ]

    for model_name in OFFICIAL_BASELINES:
        scores = scores_by_model[model_name]
        if not bool(np.isfinite(scores.to_numpy(dtype=np.float64)).all()):
            raise ValueError(f"Model {model_name} produced non-finite prediction scores.")

        ranks = rank_candidates_deterministically(
            scores=scores,
            candidate_ids=target_meta["candidate_id"],
            origins=target_meta["forecast_origin_utc"],
        )

        part = pd.DataFrame(
            {
                "model_name": pd.Series([model_name] * len(target_meta), dtype="string"),
                "score_name": pd.Series([score_names[model_name]] * len(target_meta), dtype="string"),
                "is_probability_score": pd.Series([False] * len(target_meta), dtype="bool"),
                "forecast_origin_utc": target_meta["forecast_origin_utc"],
                "history_start_utc": target_meta["history_start_utc"],
                "history_end_utc": target_meta["history_end_utc"],
                "label_start_utc": target_meta["label_start_utc"],
                "label_end_utc": target_meta["label_end_utc"],
                "split": target_meta["split"].astype("string"),
                "candidate_id": target_meta["candidate_id"].astype("string"),
                "predicted_score": scores.astype(np.float64),
                "predicted_rank": ranks.astype(np.int64),
                "predicted_top1": (ranks == 1).astype(bool),
                "predicted_top3": (ranks <= 3).astype(bool),
            }
        )
        for col in optional_eval_cols:
            if col in target_meta.columns:
                part[col] = target_meta[col].values

        frames.append(part)

    out_df = pd.concat(frames, ignore_index=True)

    # Verify all 3 baselines cover the exact same (origin, candidate_id) pairs
    ref_pairs = set(
        zip(
            target_meta["forecast_origin_utc"].astype(str),
            target_meta["candidate_id"].astype(str),
        )
    )
    for model_name in OFFICIAL_BASELINES:
        sub = out_df[out_df["model_name"] == model_name]
        sub_pairs = set(
            zip(
                sub["forecast_origin_utc"].astype(str),
                sub["candidate_id"].astype(str),
            )
        )
        if sub_pairs != ref_pairs:
            raise AssertionError(f"Model {model_name} candidate/origin set mismatch.")

    metrics = evaluate_baseline_predictions(out_df)

    manifest: Dict[str, Any] = {
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "config": {
            "ma_window": config.ma_window,
            "target_split": config.target_split,
            "official_baselines": list(OFFICIAL_BASELINES),
            "excluded_redundant_baselines": list(NON_INDEPENDENT_REDUNDANT_BASELINES),
            "score_names": score_names,
            "is_probability_score": False,
        },
        "integrity_checks": {
            "popularity_vs_persistence": pop_check,
            "same_candidate_origin_horizon_across_all_models": True,
            "target_split_rows_per_model": int(len(target_meta)),
            "target_split_origins": int(target_meta["forecast_origin_utc"].nunique()),
            "total_output_rows": int(len(out_df)),
            "all_scores_finite": True,
            "all_timestamps_utc": str(out_df["forecast_origin_utc"].dt.tz) == "UTC",
            "cutoff_verified": True,
        },
        "validation_metrics": metrics,
    }
    return out_df, manifest


def _ndcg_at_k(relevances: np.ndarray, k: int = 3) -> float:
    """Compute NDCG@k from predicted-order target relevances (e.g., future_post_count)."""
    rel = np.asarray(relevances[:k], dtype=np.float64)
    if rel.size == 0 or np.sum(relevances) <= 0.0:
        return 0.0
    discounts = np.log2(np.arange(2, rel.size + 2))
    dcg = float(np.sum(rel / discounts))
    ideal = np.sort(np.asarray(relevances, dtype=np.float64))[::-1][:k]
    idcg = float(np.sum(ideal / np.log2(np.arange(2, ideal.size + 2))))
    return dcg / idcg if idcg > 0.0 else 0.0


def evaluate_baseline_predictions(pred_df: pd.DataFrame) -> Dict[str, Any]:
    """Compute per-model validation metrics under the official contract evaluation filter."""
    if not {"is_target_defined", "is_eligible_origin", "target_prominence"}.issubset(pred_df.columns):
        return {}

    eval_df = pred_df[pred_df["is_target_defined"] & pred_df["is_eligible_origin"]].copy()
    if eval_df.empty:
        return {}

    results: Dict[str, Any] = {}
    for model_name, m_df in eval_df.groupby("model_name", sort=False):
        top1_hits: List[float] = []
        hit3_list: List[float] = []
        ndcg3_list: List[float] = []
        spearman_list: List[float] = []

        for _, orig_df in m_df.groupby("forecast_origin_utc", sort=True):
            ordered = orig_df.sort_values("predicted_rank", ascending=True)
            top1_hits.append(float(bool(ordered.iloc[0].get("target_top1_hit", False))))
            hit3_list.append(float(bool(ordered.iloc[:3]["target_top1_hit"].any())))
            rel = ordered["future_post_count"].to_numpy(dtype=np.float64) if "future_post_count" in ordered else ordered["target_prominence"].to_numpy(dtype=np.float64)
            ndcg3_list.append(_ndcg_at_k(rel, k=3))

            pred_sc = ordered["predicted_score"].to_numpy(dtype=np.float64)
            tgt_sc = ordered["target_prominence"].to_numpy(dtype=np.float64)
            if np.std(pred_sc) > 0 and np.std(tgt_sc) > 0:
                rho, _ = spearmanr(pred_sc, tgt_sc)
                if np.isfinite(rho):
                    spearman_list.append(float(rho))

        mae_share: Optional[float] = None
        if model_name in SHARE_SCALE_BASELINES:
            mae_share = float(
                np.mean(
                    np.abs(
                        m_df["predicted_score"].to_numpy(dtype=np.float64)
                        - m_df["target_prominence"].to_numpy(dtype=np.float64)
                    )
                )
            )

        results[str(model_name)] = {
            "score_name": str(m_df["score_name"].iloc[0]),
            "evaluated_origins": int(m_df["forecast_origin_utc"].nunique()),
            "evaluated_rows": int(len(m_df)),
            "mae_prominence_share": mae_share,
            "mean_spearman_rho": float(np.mean(spearman_list)) if spearman_list else None,
            "top1_accuracy": float(np.mean(top1_hits)),
            "hit_at_3": float(np.mean(hit3_list)),
            "ndcg_at_3": float(np.mean(ndcg3_list)),
        }
    return results


def save_baseline_predictions(
    df: pd.DataFrame,
    manifest: Dict[str, Any],
    out_parquet: Path,
    manifest_json: Optional[Path] = None,
) -> None:
    """Save baseline predictions Parquet with embedded metadata and optional sidecar JSON."""
    out_parquet.parent.mkdir(parents=True, exist_ok=True)
    table = pa.Table.from_pandas(df, preserve_index=False)
    existing_meta = dict(table.schema.metadata or {})
    existing_meta[PARQUET_METADATA_KEY] = json.dumps(manifest, ensure_ascii=False).encode("utf-8")
    table = table.replace_schema_metadata(existing_meta)
    pq.write_table(table, out_parquet, compression="snappy")

    if manifest_json is not None:
        manifest_json.parent.mkdir(parents=True, exist_ok=True)
        manifest_json.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")


def parse_args(argv: Optional[Sequence[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run official forecasting baselines on NarrativeCast dataset.")
    parser.add_argument("--dataset", type=Path, default=DEFAULT_DATASET_PATH)
    parser.add_argument("--splits-config", type=Path, default=DEFAULT_SPLITS_CONFIG)
    parser.add_argument("--contract", type=Path, default=DEFAULT_CONTRACT_PATH)
    parser.add_argument("--split", type=str, default="validation", choices=["train", "validation", "test"])
    parser.add_argument("--ma-window", type=int, default=4)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUTPUT_PARQUET)
    parser.add_argument("--manifest-out", type=Path, default=DEFAULT_OUTPUT_MANIFEST)
    return parser.parse_args(argv)


def main(argv: Optional[Sequence[str]] = None) -> None:
    args = parse_args(argv)
    logger.info("Loading forecast dataset from %s", args.dataset)
    df = pd.read_parquet(args.dataset)

    cfg = BaselineConfig(
        ma_window=args.ma_window,
        target_split=args.split,
        splits_config_path=args.splits_config,
        feature_contract_path=args.contract,
    )
    preds_df, manifest = generate_baseline_predictions(df, config=cfg)
    save_baseline_predictions(preds_df, manifest, args.out, args.manifest_out)

    logger.info(
        "Saved %d rows (%d models x %d origins) to %s",
        manifest["integrity_checks"]["total_output_rows"],
        len(OFFICIAL_BASELINES),
        manifest["integrity_checks"]["target_split_origins"],
        args.out,
    )
    for model_name, m in manifest.get("validation_metrics", {}).items():
        logger.info(
            "  [%s] Top1=%.4f | Hit@3=%.4f | NDCG@3=%.4f | Spearman=%.4f | MAE=%s",
            model_name,
            m["top1_accuracy"],
            m["hit_at_3"],
            m["ndcg_at_3"],
            m["mean_spearman_rho"] if m["mean_spearman_rho"] is not None else float("nan"),
            f"{m['mae_prominence_share']:.6f}" if m["mae_prominence_share"] is not None else "N/A (non-share)",
        )


if __name__ == "__main__":
    main()
