"""Top-K narrative prominence inference packaging for NarrativeCast (ND5.8).

Provides the `predict(cutoff, horizon, K)` contract returning ranked narrative
predictions with strict anti-leakage guarantees:
- Only observations with `available_at <= origin` and `timestamp < origin` are read.
- Predicted future shares are clamped to `[0.0, 1.0]` per locked `configs/models.yaml`
  and `src/models/train_forecaster.py`.
- Narrative labels and explanatory examples are derived strictly from historical
  posts observed before `cutoff`.
- Returns `status = "insufficient_data"` with empty predictions when historical
  support at `cutoff` is below the minimum threshold or unavailable.
"""

from __future__ import annotations

import argparse
import json
import logging
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

import joblib
import numpy as np
import pandas as pd
import yaml

logger = logging.getLogger("NarrativeCast.Inference")
if not logger.handlers:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s :: %(message)s",
    )

DEFAULT_DATASET_PATH = Path("data/features/forecast_dataset_ver2.parquet")
DEFAULT_ASSIGNMENTS_PATH = Path("data/interim/narrative_assignments_task3_ver2.parquet")
DEFAULT_SCOPE_PATH = Path("data/D4/net_neutrality_scope_expanded_v1.csv")
DEFAULT_MODELS_CONFIG_PATH = Path("configs/models.yaml")
DEFAULT_FORECAST_CONFIG_PATH = Path("configs/forecast.yaml")
DEFAULT_MODEL_ARTIFACT = Path(
    "outputs/models/forecast_forecaster_v5_20261205T151010106788Z_d1bae381_810688ac_ce85ed51/"
    "hgb_lr0.05_iter50_leaf15_l21_temporal_plus_confidence_d19391ae6c2b.joblib"
)
DEFAULT_EXAMPLE_OUTPUT = Path("outputs/predictions/example_forecast.json")

_STOPWORDS = frozenset(
    {
        "the", "and", "for", "that", "this", "with", "from", "are", "was", "were",
        "have", "has", "had", "not", "but", "you", "your", "they", "their", "them",
        "will", "would", "can", "could", "should", "about", "into", "over", "after",
        "before", "just", "more", "most", "some", "any", "all", "one", "two", "out",
        "how", "why", "what", "when", "where", "who", "which", "been", "being", "than",
        "then", "also", "its", "it", "his", "her", "she", "our", "we", "http", "https",
        "www", "com", "reddit", "org", "amp", "via", "new", "says", "said", "like",
        "make", "get", "now", "way", "see", "even", "much", "many", "still", "only",
        "net", "neutrality",
    }
)


class InsufficientDataError(RuntimeError):
    """Optional exception helper when callers want strict error mode."""


def _parse_utc_timestamp(value: Union[str, datetime, pd.Timestamp]) -> pd.Timestamp:
    """Parse a cutoff input into a timezone-aware UTC pandas Timestamp."""
    ts = pd.Timestamp(value)
    if pd.isna(ts):
        raise ValueError(f"Invalid cutoff timestamp: {value!r}")
    if ts.tzinfo is None:
        ts = ts.tz_localize("UTC")
    else:
        ts = ts.tz_convert("UTC")
    return ts


def _load_gate_status(forecast_config_path: Path = DEFAULT_FORECAST_CONFIG_PATH) -> bool:
    """Read `forecasting_authorized` from `configs/forecast.yaml` if present."""
    if not forecast_config_path.exists():
        return False
    with open(forecast_config_path, "r", encoding="utf-8") as f:
        raw = yaml.safe_load(f) or {}
    return bool(raw.get("forecasting_authorized", False))


def _load_tie_breakers(models_config_path: Path = DEFAULT_MODELS_CONFIG_PATH) -> List[Dict[str, Any]]:
    """Load locked tie-breaker specification from `configs/models.yaml`."""
    default_tb = [
        {"column": "historical_cumulative_posts", "ascending": False},
        {"column": "candidate_id", "ascending": True},
    ]
    if not models_config_path.exists():
        return default_tb
    with open(models_config_path, "r", encoding="utf-8") as f:
        raw = yaml.safe_load(f) or {}
    return raw.get("evaluation", {}).get("tie_breakers", default_tb)


def _rank_candidates(
    origin_df: pd.DataFrame,
    scores: np.ndarray,
    tie_breakers: Sequence[Dict[str, Any]],
) -> pd.DataFrame:
    """Sort candidates deterministically by descending clamped score + locked tie-breakers."""
    ranked = origin_df.copy()
    ranked["_score"] = np.asarray(scores, dtype=np.float64)

    sort_cols = ["_score"]
    ascending = [False]
    for tb in tie_breakers:
        col = tb["column"]
        if col in ranked.columns and col not in sort_cols:
            sort_cols.append(col)
            ascending.append(bool(tb.get("ascending", True)))

    if "candidate_id" not in sort_cols:
        sort_cols.append("candidate_id")
        ascending.append(True)

    ranked = ranked.sort_values(by=sort_cols, ascending=ascending, kind="mergesort").reset_index(drop=True)
    ranked["_rank"] = np.arange(1, len(ranked) + 1, dtype=np.int64)
    return ranked


def _extract_keywords(texts: Sequence[str], max_terms: int = 4) -> List[str]:
    """Extract deterministic representative keywords from historical post texts."""
    counts: Counter[str] = Counter()
    for txt in texts:
        tokens = re.findall(r"[A-Za-z][A-Za-z0-9_-]{2,}", str(txt).lower())
        for tok in tokens:
            if tok not in _STOPWORDS:
                counts[tok] += 1
    if not counts:
        return []
    ordered = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    return [term for term, _ in ordered[:max_terms]]


def build_causal_narrative_context(
    narrative_id: str,
    cutoff_ts: pd.Timestamp,
    assignments_df: Optional[pd.DataFrame],
    scope_df: Optional[pd.DataFrame],
    max_examples: int = 2,
) -> Tuple[str, List[Dict[str, str]]]:
    """Build causal label and historical examples using ONLY data strictly before `cutoff_ts`."""
    if assignments_df is None or assignments_df.empty:
        return f"Narrative {narrative_id}", []

    ts_col = pd.to_datetime(assignments_df["timestamp"], utc=True)
    avail_col = (
        pd.to_datetime(assignments_df["available_at"], utc=True)
        if "available_at" in assignments_df.columns
        else ts_col
    )

    hist_mask = (
        (assignments_df["narrative_id"].astype(str) == str(narrative_id))
        & (ts_col < cutoff_ts)
        & (avail_col <= cutoff_ts)
    )
    hist_posts = assignments_df.loc[hist_mask].copy()
    if hist_posts.empty:
        return f"Narrative {narrative_id} (no prior examples)", []

    hist_posts["_ts_utc"] = pd.to_datetime(hist_posts["timestamp"], utc=True)
    hist_posts = hist_posts.sort_values(["_ts_utc", "post_id"], ascending=[False, True], kind="mergesort")

    text_lookup: Dict[str, str] = {}
    if scope_df is not None and not scope_df.empty and {"post_id", "content"}.issubset(scope_df.columns):
        # Strictly filter scope_df by timestamp < cutoff_ts as well for defense-in-depth
        if "publish_datetime_utc" in scope_df.columns:
            scope_ts = pd.to_datetime(scope_df["publish_datetime_utc"], utc=True)
            valid_scope = scope_df.loc[scope_ts < cutoff_ts]
        else:
            valid_scope = scope_df
        matched_ids = set(hist_posts["post_id"].astype(str))
        sub_scope = valid_scope[valid_scope["post_id"].astype(str).isin(matched_ids)]
        text_lookup = dict(zip(sub_scope["post_id"].astype(str), sub_scope["content"].astype(str)))

    texts = [text_lookup.get(str(pid), "") for pid in hist_posts["post_id"] if text_lookup.get(str(pid), "")]
    keywords = _extract_keywords(texts, max_terms=4)
    n_hist = len(hist_posts)
    if keywords:
        label = f"{' / '.join(keywords)} ({n_hist} posts)"
    else:
        label = f"Narrative {narrative_id} ({n_hist} posts)"

    examples: List[Dict[str, str]] = []
    for _, row in hist_posts.head(max_examples).iterrows():
        pid = str(row["post_id"])
        raw_text = re.sub(r"\s+", " ", text_lookup.get(pid, "")).strip()
        excerpt = (raw_text[:177] + "...") if len(raw_text) > 180 else raw_text
        examples.append(
            {
                "post_id": pid,
                "timestamp_utc": pd.Timestamp(row["_ts_utc"]).isoformat(),
                "excerpt": excerpt,
            }
        )
    return label, examples


def _score_candidates(
    origin_df: pd.DataFrame,
    model_name: str,
    model_bundle: Optional[Dict[str, Any]],
    model_artifact_path: Path,
) -> Tuple[np.ndarray, str, str, bool]:
    """Compute raw predictions, clamp share to [0, 1], and return model metadata."""
    if model_name == "persistence":
        raw = origin_df["historical_prominence"].to_numpy(dtype=np.float64)
        clamped = np.clip(np.where(np.isfinite(raw), raw, 0.0), 0.0, 1.0)
        return clamped, "historical_prominence_share", "baseline_persistence_v2", False

    bundle = model_bundle
    if bundle is None and model_artifact_path.exists():
        bundle = joblib.load(model_artifact_path)

    if bundle is not None:
        feature_cols = list(bundle["features"])
        missing_feats = [c for c in feature_cols if c not in origin_df.columns]
        if missing_feats:
            raise ValueError(f"Origin dataframe missing required model features: {missing_feats}")
        x_mat = origin_df[feature_cols].copy()
        for col in x_mat.columns:
            if x_mat[col].dtype == bool:
                x_mat[col] = x_mat[col].astype(np.float64)
        x_arr = x_mat.to_numpy(dtype=np.float64)
        raw_preds = np.asarray(bundle["model"].predict(x_arr), dtype=np.float64)
        clamped = np.clip(np.where(np.isfinite(raw_preds), raw_preds, 0.0), 0.0, 1.0)
        model_version = str(bundle.get("model_version", "forecast_forecaster_v5"))
        exploratory = bool(bundle.get("exploratory", True))
        return clamped, "predicted_future_share", model_version, exploratory

    # Fallback to locked provisional baseline persistence if no joblib artifact available
    raw = origin_df["historical_prominence"].to_numpy(dtype=np.float64)
    clamped = np.clip(np.where(np.isfinite(raw), raw, 0.0), 0.0, 1.0)
    return clamped, "historical_prominence_share", "baseline_persistence_v2", True


def predict(
    cutoff: Union[str, datetime, pd.Timestamp],
    horizon: int = 7,
    K: int = 3,
    *,
    model_name: str = "auto",
    min_historical_posts: int = 5,
    include_examples: bool = True,
    max_examples: int = 2,
    dataset_path: Path = DEFAULT_DATASET_PATH,
    assignments_path: Path = DEFAULT_ASSIGNMENTS_PATH,
    scope_path: Path = DEFAULT_SCOPE_PATH,
    models_config_path: Path = DEFAULT_MODELS_CONFIG_PATH,
    forecast_config_path: Path = DEFAULT_FORECAST_CONFIG_PATH,
    model_artifact_path: Path = DEFAULT_MODEL_ARTIFACT,
    dataset_df: Optional[pd.DataFrame] = None,
    assignments_df: Optional[pd.DataFrame] = None,
    scope_df: Optional[pd.DataFrame] = None,
    model_bundle: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Predict Top-K narrative prominence at `cutoff` for the next `horizon` days.

    Returns a dictionary containing:
    - `status`: `"ok"` or `"insufficient_data"`
    - `cutoff_utc`, `observed_until`, `horizon_days`, `top_k`, `model_version`
    - `forecasting_authorized`, `is_probability_score`
    - `predictions`: list of dicts each with `narrative_id`, `label`, `score_type`,
      `score`, `rank`, `model_version`, `observed_until`, and causal `examples`.
    """
    if horizon < 1:
        raise ValueError(f"horizon must be >= 1 day, got {horizon}.")
    if K < 1:
        raise ValueError(f"K must be >= 1, got {K}.")

    cutoff_ts = _parse_utc_timestamp(cutoff)
    forecasting_authorized = _load_gate_status(forecast_config_path)

    if dataset_df is None:
        if not dataset_path.exists():
            raise FileNotFoundError(f"Forecast dataset not found: {dataset_path}")
        dataset_df = pd.read_parquet(dataset_path)

    work = dataset_df.copy()
    work["_origin_utc"] = pd.to_datetime(work["forecast_origin_utc"], utc=True)
    work["_hist_end_utc"] = (
        pd.to_datetime(work["history_end_utc"], utc=True)
        if "history_end_utc" in work.columns
        else work["_origin_utc"]
    )

    # Strictly causal filter: only origins <= cutoff_ts and history_end <= cutoff_ts
    causal_origins = work.loc[
        (work["_origin_utc"] <= cutoff_ts) & (work["_hist_end_utc"] <= cutoff_ts),
        "_origin_utc",
    ]
    if causal_origins.empty:
        return {
            "status": "insufficient_data",
            "reason": "no_origin_at_or_before_cutoff",
            "cutoff_utc": cutoff_ts.isoformat(),
            "observed_until": None,
            "horizon_days": int(horizon),
            "top_k": int(K),
            "model_version": model_name if model_name != "auto" else "unavailable",
            "forecasting_authorized": forecasting_authorized,
            "is_probability_score": False,
            "predictions": [],
        }

    selected_origin = causal_origins.max()
    # If cutoff is more than 7 days after the last available origin, historical window is stale/missing
    if (cutoff_ts - selected_origin) >= pd.Timedelta(days=7):
        return {
            "status": "insufficient_data",
            "reason": "no_recent_observation_window_at_cutoff",
            "cutoff_utc": cutoff_ts.isoformat(),
            "observed_until": selected_origin.isoformat(),
            "horizon_days": int(horizon),
            "top_k": int(K),
            "model_version": model_name if model_name != "auto" else "unavailable",
            "forecasting_authorized": forecasting_authorized,
            "is_probability_score": False,
            "predictions": [],
        }

    origin_df = work[work["_origin_utc"] == selected_origin].copy()
    observed_until_ts = origin_df["_hist_end_utc"].max()
    observed_until_iso = observed_until_ts.isoformat()

    # Check historical support sufficiency
    hist_total = int(origin_df["historical_total_posts"].max()) if "historical_total_posts" in origin_df.columns else 0
    if origin_df.empty or hist_total < min_historical_posts:
        return {
            "status": "insufficient_data",
            "reason": f"historical_posts_below_minimum ({hist_total} < {min_historical_posts})",
            "cutoff_utc": cutoff_ts.isoformat(),
            "observed_until": observed_until_iso,
            "horizon_days": int(horizon),
            "top_k": int(K),
            "model_version": model_name if model_name != "auto" else "unavailable",
            "forecasting_authorized": forecasting_authorized,
            "is_probability_score": False,
            "predictions": [],
        }

    clamped_scores, score_type, model_version, exploratory = _score_candidates(
        origin_df=origin_df,
        model_name=model_name,
        model_bundle=model_bundle,
        model_artifact_path=model_artifact_path,
    )
    tie_breakers = _load_tie_breakers(models_config_path)
    ranked_df = _rank_candidates(origin_df, clamped_scores, tie_breakers)
    topk_df = ranked_df.head(K).copy()

    if include_examples:
        if assignments_df is None and assignments_path.exists():
            assignments_df = pd.read_parquet(assignments_path)
        if scope_df is None and scope_path.exists():
            scope_df = pd.read_csv(scope_path)

    predictions: List[Dict[str, Any]] = []
    for _, row in topk_df.iterrows():
        nid = str(row["candidate_id"])
        if include_examples:
            label, examples = build_causal_narrative_context(
                narrative_id=nid,
                cutoff_ts=observed_until_ts,
                assignments_df=assignments_df,
                scope_df=scope_df,
                max_examples=max_examples,
            )
        else:
            label = f"Narrative {nid}"
            examples = []

        predictions.append(
            {
                "narrative_id": nid,
                "label": label,
                "score_type": score_type,
                "score": round(float(row["_score"]), 8),
                "rank": int(row["_rank"]),
                "model_version": model_version,
                "observed_until": observed_until_iso,
                "examples": examples,
            }
        )

    return {
        "status": "ok",
        "cutoff_utc": cutoff_ts.isoformat(),
        "observed_until": observed_until_iso,
        "horizon_days": int(horizon),
        "top_k": int(K),
        "n_candidates_scored": int(len(origin_df)),
        "historical_total_posts": hist_total,
        "model_version": model_version,
        "score_type": score_type,
        "is_probability_score": False,
        "exploratory": exploratory,
        "forecasting_authorized": forecasting_authorized,
        "predictions": predictions,
    }


def parse_args(argv: Optional[Sequence[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run Top-K NarrativeCast inference at a UTC cutoff.")
    parser.add_argument("--cutoff", type=str, default="2018-05-07T00:00:00Z")
    parser.add_argument("--horizon", type=int, default=7)
    parser.add_argument("--k", type=int, default=3)
    parser.add_argument("--model", type=str, default="auto", choices=["auto", "persistence"])
    parser.add_argument("--out", type=Path, default=DEFAULT_EXAMPLE_OUTPUT)
    return parser.parse_args(argv)


def main(argv: Optional[Sequence[str]] = None) -> None:
    args = parse_args(argv)
    result = predict(
        cutoff=args.cutoff,
        horizon=args.horizon,
        K=args.k,
        model_name=args.model,
    )
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    logger.info(
        "Inference status=%s | cutoff=%s | observed_until=%s | K=%d | model=%s -> %s",
        result["status"],
        result["cutoff_utc"],
        result["observed_until"],
        len(result["predictions"]),
        result["model_version"],
        args.out,
    )


if __name__ == "__main__":
    main()
