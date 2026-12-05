from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import re
import shutil
import sys
import tempfile
import threading
import time
from datetime import datetime, timezone
from itertools import product
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
import psutil
import sklearn
import yaml
from scipy.stats import rankdata
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = ROOT / "configs" / "models.yaml"
MODEL_DIR = ROOT / "outputs" / "models"
EXPERIMENTS_DIR = ROOT / "outputs" / "experiments"
RUNS_PATH = EXPERIMENTS_DIR / "validation_runs.csv"
MANIFEST_PATH = EXPERIMENTS_DIR / "validation_manifest.json"
LOCK_PATH = EXPERIMENTS_DIR / "model_lock_manifest.json"

CSV_COLUMNS = [
    "rank",
    "rank_basis",
    "is_selected",
    "provisional_selected",
    "model",
    "configuration",
    "candidate",
    "seed",
    "feature_set",
    "n_features",
    "alpha",
    "features_version",
    "target_protocol",
    "target_column",
    "target_alias",
    "mae",
    "mae_ci_low",
    "mae_ci_high",
    "mae_vs_zero_baseline",
    "rmse",
    "spearman_mean",
    "ndcg_at_3",
    "ndcg_at_3_ci_low",
    "ndcg_at_3_ci_high",
    "delta_ndcg_vs_persistence",
    "delta_ndcg_vs_persistence_ci_low",
    "delta_ndcg_vs_persistence_ci_high",
    "p_adjusted_ndcg_vs_persistence_two_sided_bootstrap_max_abs",
    "delta_precision_at_3_vs_persistence",
    "delta_precision_at_3_vs_persistence_ci_low",
    "delta_precision_at_3_vs_persistence_ci_high",
    "delta_hit_at_3_vs_persistence",
    "delta_hit_at_3_vs_persistence_ci_low",
    "delta_hit_at_3_vs_persistence_ci_high",
    "ndcg_beats_persistence_adjusted",
    "precision_at_3_noninferiority_threshold",
    "precision_at_3_noninferiority_passed",
    "noninferiority_passed",
    "qualifies_for_selection",
    "baseline_ndcg_ci_above_zero_unadjusted",
    "best_ridge_configuration",
    "best_boosting_configuration",
    "delta_ndcg_boosting_minus_ridge",
    "delta_ndcg_boosting_minus_ridge_ci_low",
    "delta_ndcg_boosting_minus_ridge_ci_high",
    "family_comparison_n_origins",
    "precision_at_3",
    "precision_at_3_ci_low",
    "precision_at_3_ci_high",
    "precision_at_3_lift",
    "random_precision_at_3",
    "top1_hit",
    "top1_hit_ci_low",
    "top1_hit_ci_high",
    "hit_at_3",
    "hit_at_3_ci_low",
    "hit_at_3_ci_high",
    "n_origins",
    "n_candidates_compared",
    "fit_seconds",
    "predict_seconds",
    "peak_rss_mb",
    "environment",
    "model_version",
    "artifact_path",
    "training_script_sha256",
    "dataset_sha256",
    "contract_sha256",
    "config_sha256",
    "status",
]


def validation_csv_columns(config: dict[str, Any]) -> list[str]:
    columns = list(CSV_COLUMNS)
    ablation_metrics = [
        config["ablation"]["adjusted_metric"],
        *config["ablation"]["secondary_metrics_unadjusted"],
    ]
    for pair in config["ablation"]["pairs"]:
        suffix = f"{pair['comparison']}_vs_{pair['reference']}"
        for metric in ablation_metrics:
            columns.extend(
                [
                    f"delta_{metric}_{suffix}",
                    f"delta_{metric}_{suffix}_ci_low",
                    f"delta_{metric}_{suffix}_ci_high",
                ]
            )
        columns.append(
            f"p_adjusted_ndcg_at_3_{suffix}_two_sided_bootstrap_max_abs"
        )
        columns.extend(
            [
                f"p_adjusted_ndcg_at_3_{suffix}_within_family",
                f"p_adjusted_ndcg_at_3_{suffix}_across_all_families",
            ]
        )
    return columns

RANK_METRICS = [
    "spearman_mean",
    "ndcg_at_3",
    "ndcg_at_3_ci_low",
    "ndcg_at_3_ci_high",
    "precision_at_3",
    "precision_at_3_ci_low",
    "precision_at_3_ci_high",
    "precision_at_3_lift",
    "random_precision_at_3",
    "top1_hit",
    "top1_hit_ci_low",
    "top1_hit_ci_high",
    "hit_at_3",
    "hit_at_3_ci_low",
    "hit_at_3_ci_high",
]

ERROR_METRICS = [
    "mae",
    "mae_ci_low",
    "mae_ci_high",
    "mae_vs_zero_baseline",
    "rmse",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Bounded Ridge/HGB future-share forecasting experiment."
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--approve-training",
        action="store_true",
        help="Run only after formal project acceptance is recorded in config and data.",
    )
    mode.add_argument(
        "--exploratory-run",
        action="store_true",
        help="Run with closed approval gate; results are exploratory and not locked.",
    )
    parser.add_argument(
        "--allow-additional-approved-run",
        action="store_true",
        help=(
            "Allow a new approved run when a lock already exists; writes a new "
            "versioned lock without changing the existing one."
        ),
    )
    parser.add_argument("--config", type=Path, default=CONFIG_PATH)
    return parser.parse_args()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify_protocol_document(
    path: Path,
    target_protocol: str,
    expected_status: str,
    expected_date: str,
) -> str:
    if not path.is_file():
        raise FileNotFoundError(f"Target protocol document is missing: {path}")
    document = path.read_text(encoding="utf-8")
    agreement_blocks = re.findall(
        r"(?ms)^```yaml[ \t]*\r?\n"
        r"(target_protocol_agreement:[\s\S]*?)"
        r"^```[ \t]*$",
        document,
    )
    if len(agreement_blocks) != 1:
        raise ValueError(
            "Protocol document must contain exactly one structured "
            "target_protocol_agreement YAML block."
        )
    parsed_block = yaml.safe_load(agreement_blocks[0])
    if not isinstance(parsed_block, dict) or not isinstance(
        parsed_block.get("target_protocol_agreement"), dict
    ):
        raise ValueError("Structured target protocol agreement must be a mapping.")
    record = parsed_block["target_protocol_agreement"]
    if record.get("status") != expected_status:
        raise ValueError(
            f"Protocol agreement status must be {expected_status!r} in {path}."
        )
    if record.get("protocol") != target_protocol:
        raise ValueError(
            f"Protocol agreement must name {target_protocol!r} in {path}."
        )
    agreed_on = record.get("agreed_on")
    if agreed_on != expected_date:
        raise ValueError(
            f"Protocol agreement date must be {expected_date!r} in {path}."
        )
    return sha256(path)


def config_hash(value: Any) -> str:
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(encoded).hexdigest()[:12]


def prediction_order(
    origin: pd.DataFrame,
    prediction_column: str,
    tie_breakers: list[dict[str, Any]],
) -> np.ndarray:
    if not origin.index.is_unique:
        raise ValueError("Origin dataframe index must be unique for stable ranking.")
    columns = [prediction_column]
    ascending = [False]
    for spec in tie_breakers:
        column = spec["column"]
        if column not in origin.columns:
            raise ValueError(f"Missing configured ranking tie-breaker: {column}")
        columns.append(column)
        ascending.append(bool(spec["ascending"]))
    ordered = origin.sort_values(columns, ascending=ascending, kind="stable")
    return origin.index.get_indexer(ordered.index)


def ndcg_at_k(
    labels: np.ndarray,
    scores: np.ndarray,
    k: int = 3,
    order: np.ndarray | None = None,
) -> float:
    labels = np.asarray(labels, dtype=float)
    scores = np.asarray(scores, dtype=float)
    if not len(labels):
        return float("nan")
    predicted_order = (
        np.argsort(-scores, kind="stable") if order is None else np.asarray(order)
    )
    discounts = 1.0 / np.log2(np.arange(2, k + 2))
    ideal_values = np.sort(labels)[::-1][:k]
    ideal_dcg = float(np.sum(ideal_values * discounts[: len(ideal_values)]))
    if ideal_dcg <= 0:
        return float("nan")
    selected = predicted_order[:k]
    dcg = float(np.sum(labels[selected] * discounts[: len(selected)]))
    return dcg / ideal_dcg


def origin_metrics(
    origin: pd.DataFrame,
    prediction_column: str,
    tie_breakers: list[dict[str, Any]],
) -> dict[str, float]:
    labels = origin["target_prominence"].to_numpy(dtype=float)
    predictions = origin[prediction_column].to_numpy(dtype=float)
    order = prediction_order(origin, prediction_column, tie_breakers)
    top = order[: min(3, len(order))]
    hits_at_3 = origin["target_top3_hit"].to_numpy(dtype=bool)
    hits_at_1 = origin["target_top1_hit"].to_numpy(dtype=bool)
    rank_y = rankdata(labels, method="average")
    rank_predictions = rankdata(predictions, method="average")
    return {
        "mae": float(np.mean(np.abs(labels - predictions))),
        "ndcg_at_3": ndcg_at_k(labels, predictions, 3, order),
        "precision_at_3": float(hits_at_3[top].mean()) if len(top) else 0.0,
        "random_precision_at_3": (
            float(hits_at_3.mean()) if len(hits_at_3) else 0.0
        ),
        "top1_hit": float(bool(hits_at_1[order[0]])) if len(order) else 0.0,
        "hit_at_3": float(bool(hits_at_3[top].any())) if len(top) else 0.0,
        "spearman": (
            float(np.corrcoef(rank_y, rank_predictions)[0, 1])
            if len(labels) > 1
            and np.std(rank_y) > 0
            and np.std(rank_predictions) > 0
            else float("nan")
        ),
    }


def block_sample_indices(
    n_origins: int,
    block_size: int,
    bootstrap_samples: int,
    rng: np.random.Generator,
) -> np.ndarray:
    if n_origins < 1:
        raise ValueError("Block bootstrap requires at least one origin.")
    if not 1 <= block_size <= n_origins:
        raise ValueError("Bootstrap block_size must be between 1 and n_origins.")
    if bootstrap_samples < 1:
        raise ValueError("bootstrap_samples must be positive.")
    blocks_needed = int(np.ceil(n_origins / block_size))
    starts = rng.integers(0, n_origins, size=(bootstrap_samples, blocks_needed))
    offsets = np.arange(block_size)
    indices = (starts[:, :, None] + offsets[None, None, :]) % n_origins
    return indices.reshape(bootstrap_samples, -1)[:, :n_origins]


def bootstrap_mean_interval(
    values: np.ndarray,
    indices: np.ndarray,
    ci_level: float,
) -> tuple[float, float]:
    values = np.asarray(values, dtype=float)
    samples = values[indices]
    counts = np.isfinite(samples).sum(axis=1)
    means = np.divide(
        np.nansum(samples, axis=1),
        counts,
        out=np.full(len(counts), np.nan),
        where=counts > 0,
    )
    means = means[np.isfinite(means)]
    if not len(means):
        return float("nan"), float("nan")
    tail = (1.0 - ci_level) / 2.0
    low, high = np.quantile(means, [tail, 1.0 - tail])
    return float(low), float(high)


def paired_bootstrap_samples(
    left: np.ndarray,
    right: np.ndarray,
    indices: np.ndarray,
) -> tuple[float, np.ndarray]:
    differences = np.asarray(left, dtype=float) - np.asarray(right, dtype=float)
    valid = np.isfinite(differences)
    point = float(np.mean(differences[valid])) if valid.any() else float("nan")
    samples = differences[indices]
    counts = np.isfinite(samples).sum(axis=1)
    means = np.divide(
        np.nansum(samples, axis=1),
        counts,
        out=np.full(len(counts), np.nan),
        where=counts > 0,
    )
    return point, means


def paired_block_interval(
    left: np.ndarray,
    right: np.ndarray,
    indices: np.ndarray,
    ci_level: float,
) -> tuple[float, float, float]:
    point, samples = paired_bootstrap_samples(left, right, indices)
    finite_samples = samples[np.isfinite(samples)]
    if not len(finite_samples):
        return point, float("nan"), float("nan")
    tail = (1.0 - ci_level) / 2.0
    low, high = np.quantile(
        finite_samples,
        [tail, 1.0 - tail],
    )
    return point, low, high


def bootstrap_max_abs_adjustment(
    points: np.ndarray,
    sample_matrix: np.ndarray,
    ci_level: float,
) -> tuple[float, np.ndarray]:
    points = np.asarray(points, dtype=float)
    sample_matrix = np.asarray(sample_matrix, dtype=float)
    errors = sample_matrix - points[None, :]
    absolute_errors = np.abs(errors)
    max_abs_errors = np.max(
        np.where(np.isfinite(absolute_errors), absolute_errors, -np.inf),
        axis=1,
    )
    finite = np.isfinite(max_abs_errors)
    if not finite.any():
        return float("nan"), np.full(len(points), np.nan)
    tail = (1.0 - ci_level) / 2.0
    critical = float(np.quantile(max_abs_errors[finite], 1.0 - tail))
    adjusted_p = np.asarray(
        [
            (1 + np.sum(max_abs_errors[finite] >= abs(point)))
            / (1 + finite.sum())
            if np.isfinite(point)
            else float("nan")
            for point in points
        ],
        dtype=float,
    )
    return critical, adjusted_p


def bootstrap_max_abs_intervals(
    candidates: list[dict[str, Any]],
    persistence: pd.DataFrame,
    indices: np.ndarray,
    ci_level: float,
) -> dict[str, dict[str, float]]:
    persistence_values = persistence["ndcg_at_3"].to_numpy(dtype=float)
    points = []
    samples = []
    for row in candidates:
        point, bootstrap = paired_bootstrap_samples(
            row["_per_origin"]["ndcg_at_3"].to_numpy(dtype=float),
            persistence_values,
            indices,
        )
        points.append(point)
        samples.append(bootstrap)

    point_vector = np.asarray(points, dtype=float)
    critical, adjusted_p = bootstrap_max_abs_adjustment(
        point_vector,
        np.column_stack(samples),
        ci_level,
    )
    if not np.isfinite(critical):
        return {
            row["configuration"]: {
                "ci_low": float("nan"),
                "ci_high": float("nan"),
                "p_adjusted_two_sided": float("nan"),
            }
            for row in candidates
        }
    return {
        row["configuration"]: {
            "ci_low": float(point_vector[index] - critical),
            "ci_high": float(point_vector[index] + critical),
            "p_adjusted_two_sided": float(adjusted_p[index]),
        }
        for index, row in enumerate(candidates)
    }


def per_origin_metrics(
    frame: pd.DataFrame,
    prediction_column: str,
    tie_breakers: list[dict[str, Any]],
) -> pd.DataFrame:
    result = []
    for origin_key, origin in frame.groupby("forecast_origin_utc", sort=True):
        metrics = origin_metrics(origin, prediction_column, tie_breakers)
        metrics["forecast_origin_utc"] = origin_key
        result.append(metrics)
    return pd.DataFrame(result)


def evaluate_predictions(
    frame: pd.DataFrame,
    prediction_column: str,
    config: dict[str, Any],
    bootstrap_indices: np.ndarray,
    zero_baseline_mae: float,
) -> tuple[dict[str, Any], pd.DataFrame]:
    per_origin = per_origin_metrics(
        frame,
        prediction_column,
        config["evaluation"]["tie_breakers"],
    )
    ci_level = float(config["evaluation"]["ci_level"])
    intervals: dict[str, tuple[float, float]] = {}
    for metric in [
        "mae",
        "ndcg_at_3",
        "precision_at_3",
        "top1_hit",
        "hit_at_3",
    ]:
        intervals[metric] = bootstrap_mean_interval(
            per_origin[metric].to_numpy(dtype=float),
            bootstrap_indices,
            ci_level,
        )
    labels = frame["target_prominence"].to_numpy(dtype=float)
    predictions = frame[prediction_column].to_numpy(dtype=float)
    metrics: dict[str, Any] = {
        "mae": float(per_origin["mae"].mean()),
        "rmse": float(np.sqrt(np.mean(np.square(labels - predictions)))),
        "spearman_mean": float(per_origin["spearman"].dropna().mean()),
        "ndcg_at_3": float(per_origin["ndcg_at_3"].dropna().mean()),
        "precision_at_3": float(per_origin["precision_at_3"].mean()),
        "random_precision_at_3": float(
            per_origin["random_precision_at_3"].mean()
        ),
        "top1_hit": float(per_origin["top1_hit"].mean()),
        "hit_at_3": float(per_origin["hit_at_3"].mean()),
        "mae_vs_zero_baseline": (
            float(per_origin["mae"].mean()) / zero_baseline_mae
            if zero_baseline_mae > 0
            else float("nan")
        ),
    }
    metrics["precision_at_3_lift"] = (
        metrics["precision_at_3"] / metrics["random_precision_at_3"]
        if metrics["random_precision_at_3"] > 0
        else float("nan")
    )
    for name, (low, high) in intervals.items():
        metrics[f"{name}_ci_low"] = low
        metrics[f"{name}_ci_high"] = high
    return metrics, per_origin


def build_candidates(config: dict[str, Any]) -> list[dict[str, Any]]:
    seed = int(config["training"]["seed"])
    model_specs = [
        *[
            {"model": "ridge", "alpha": float(alpha)}
            for alpha in config["ridge"]["alphas"]
        ],
        *[
            {"model": config["boosting"]["kind"], **params}
            for params in config["boosting"]["configurations"]
        ],
    ]
    candidates = []
    for model_spec, (feature_name, feature_columns) in product(
        model_specs,
        config["feature_sets"].items(),
    ):
        candidate = {
            **model_spec,
            "seed": seed,
            "feature_set": feature_name,
            "features": list(feature_columns),
            "target_protocol": config["target"]["protocol"],
        }
        if candidate["model"] == "ridge":
            model_label = f"ridge_a{candidate['alpha']:g}"
        else:
            model_label = (
                f"hgb_lr{candidate['learning_rate']:g}"
                f"_iter{candidate['max_iter']}"
                f"_leaf{candidate['max_leaf_nodes']}"
                f"_l2{candidate['l2_regularization']:g}"
            )
        candidate["configuration"] = (
            f"{model_label}_{feature_name}_"
            f"{config_hash({k: v for k, v in candidate.items() if k != 'features'})}"
        )
        candidates.append(candidate)

    max_runs = int(config["training"]["max_validation_runs"])
    if len(candidates) > max_runs:
        raise ValueError(
            f"Configuration creates {len(candidates)} validation candidates, "
            f"exceeding max_validation_runs={max_runs}; reduce the explicit grid."
        )
    return candidates


def validate_feature_sets(
    config: dict[str, Any],
    contract: dict[str, Any],
    frame: pd.DataFrame,
    observation_days: int | None = None,
) -> None:
    allowlist = set(contract["feature_columns"])
    forbidden_prefixes = config["leakage"]["forbidden_feature_prefixes"]
    for feature_set, features in config["feature_sets"].items():
        for feature in features:
            if feature not in allowlist:
                raise ValueError(
                    f"{feature_set} uses {feature!r}, outside contract allowlist."
                )
            if any(feature.startswith(prefix) for prefix in forbidden_prefixes):
                raise ValueError(
                    f"{feature_set} uses forbidden future/target feature {feature!r}."
                )
            if feature not in frame.columns:
                raise ValueError(
                    f"{feature_set} feature {feature!r} is missing from dataset."
                )
    for baseline_name, spec in config["baselines"].items():
        for key in ["feature", "share_feature", "momentum_feature"]:
            feature = spec.get(key)
            if feature is None:
                continue
            if feature not in allowlist:
                raise ValueError(
                    f"Baseline {baseline_name} feature {feature!r} is outside contract allowlist."
                )
            if any(feature.startswith(prefix) for prefix in forbidden_prefixes):
                raise ValueError(
                    f"Baseline {baseline_name} uses forbidden feature {feature!r}."
                )
            if feature not in frame.columns:
                raise ValueError(
                    f"Baseline {baseline_name} feature {feature!r} is missing."
                )
    growth_specs = [
        spec for spec in config["baselines"].values()
        if spec["kind"] == "growth_projection"
    ]
    if growth_specs:
        validate_growth_feature_definition(contract, observation_days)
        components = ["historical_post_count", "historical_prev_post_count"]
        missing_contract_features = set(components) - allowlist
        missing_dataset_features = set(components) - set(frame.columns)
        if missing_contract_features or missing_dataset_features:
            raise ValueError(
                "Growth formula inputs must be present in both contract and dataset."
            )


def validate_growth_feature_definition(
    contract: dict[str, Any],
    observation_days: int | None,
) -> None:
    definition = contract.get("feature_definitions", {}).get(
        "historical_growth_momentum"
    )
    expected_formula = (
        "(historical_post_count - historical_prev_post_count) "
        "/ (historical_prev_post_count + 1)"
    )
    if not definition or definition.get("formula") != expected_formula:
        raise ValueError(
            "Contract must define historical_growth_momentum with the "
            "supported smoothed week-over-week formula."
        )
    if observation_days is None:
        raise ValueError(
            "Dataset observation window is required to validate growth features."
        )
    if (
        int(definition.get("recent_window_days", -1)) != observation_days
        or int(definition.get("previous_window_days", -1)) != observation_days
    ):
        raise ValueError(
            "Contract growth feature windows do not match the dataset protocol."
        )


def validate_growth_feature_values(
    contract: dict[str, Any],
    frame: pd.DataFrame,
    observation_days: int,
) -> None:
    validate_growth_feature_definition(contract, observation_days)
    components = ["historical_post_count", "historical_prev_post_count"]
    missing = (set(components) | {"historical_growth_momentum"}) - set(frame.columns)
    if missing:
        raise ValueError(
            f"Growth feature validation is missing columns: {sorted(missing)}"
        )
    inputs = frame[components].to_numpy(dtype=float)
    actual = frame["historical_growth_momentum"].to_numpy(dtype=float)
    expected = (inputs[:, 0] - inputs[:, 1]) / (inputs[:, 1] + 1.0)
    if not np.isfinite(actual).all() or not np.isfinite(expected).all():
        raise ValueError("Growth feature values and recomputed values must be finite.")
    if not np.allclose(actual, expected, rtol=1e-12, atol=1e-12):
        raise ValueError(
            "Dataset historical_growth_momentum does not match the contract formula."
        )


def build_model(candidate: dict[str, Any], config: dict[str, Any]) -> Pipeline:
    if candidate["model"] == "ridge":
        estimator = Ridge(alpha=candidate["alpha"])
    elif candidate["model"] == "hist_gradient_boosting":
        if config["boosting"]["early_stopping"] is not False:
            raise ValueError("Boosting early_stopping must be false.")
        estimator = HistGradientBoostingRegressor(
            learning_rate=candidate["learning_rate"],
            max_iter=candidate["max_iter"],
            max_leaf_nodes=candidate["max_leaf_nodes"],
            l2_regularization=candidate["l2_regularization"],
            early_stopping=False,
            random_state=candidate["seed"],
        )
    else:
        raise ValueError(f"Unsupported model: {candidate['model']}")
    return Pipeline(
        [
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
            ("model", estimator),
        ]
    )


class PeakRssMonitor:
    def __init__(self, process: psutil.Process, interval_seconds: float = 0.005):
        self.process = process
        self.interval_seconds = interval_seconds
        self.peak = process.memory_info().rss
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._sample, daemon=True)

    def _sample(self) -> None:
        while not self._stop.is_set():
            try:
                self.peak = max(self.peak, self.process.memory_info().rss)
            except psutil.Error:
                pass
            self._stop.wait(self.interval_seconds)

    def __enter__(self) -> "PeakRssMonitor":
        self._thread.start()
        return self

    def __exit__(self, *_: object) -> None:
        self._stop.set()
        self._thread.join()
        self.peak = max(self.peak, self.process.memory_info().rss)


def warm_up(config: dict[str, Any], candidates: list[dict[str, Any]]) -> None:
    rng = np.random.default_rng(int(config["training"]["seed"]))
    for model_name in dict.fromkeys(candidate["model"] for candidate in candidates):
        candidate = next(c for c in candidates if c["model"] == model_name)
        model = build_model(candidate, config)
        x = rng.normal(size=(32, len(candidate["features"])))
        y = rng.uniform(0.0, 0.1, size=32)
        model.fit(x, y)
        model.predict(x[:2])


def simple_candidate_key(
    row: dict[str, Any],
    config: dict[str, Any],
) -> tuple[int, int, float, str]:
    model_order = config["selection"]["simplicity_order"]["model"].index(
        row["model"]
    )
    alpha_value = row.get("alpha")
    alpha = (
        float(alpha_value)
        if alpha_value not in (None, "")
        and not pd.isna(alpha_value)
        else float("inf")
    )
    return (
        model_order,
        int(row["n_features"]),
        alpha,
        str(row["configuration"]),
    )


def select_candidate(
    rows: list[dict[str, Any]],
    persistence: pd.DataFrame,
    config: dict[str, Any],
    bootstrap_indices: np.ndarray,
) -> tuple[dict[str, Any] | None, dict[str, Any]]:
    persistence_values = persistence["ndcg_at_3"].to_numpy(dtype=float)
    ci_level = float(config["evaluation"]["ci_level"])
    adjusted_intervals = bootstrap_max_abs_intervals(
        rows,
        persistence,
        bootstrap_indices,
        ci_level,
    )
    comparisons: dict[str, Any] = {}
    winners = []
    for row in rows:
        key = row["configuration"]
        ndcg_point, _ = paired_bootstrap_samples(
            row["_per_origin"]["ndcg_at_3"].to_numpy(dtype=float),
            persistence_values,
            bootstrap_indices,
        )
        ndcg_interval = adjusted_intervals[key]
        row["delta_ndcg_vs_persistence"] = ndcg_point
        row["delta_ndcg_vs_persistence_ci_low"] = ndcg_interval["ci_low"]
        row["delta_ndcg_vs_persistence_ci_high"] = ndcg_interval["ci_high"]
        row[
            "p_adjusted_ndcg_vs_persistence_two_sided_bootstrap_max_abs"
        ] = ndcg_interval["p_adjusted_two_sided"]

        metric_deltas = {}
        noninferior = True
        for metric in config["selection"]["non_inferiority_metrics"]:
            point, low, high = paired_block_interval(
                row["_per_origin"][metric].to_numpy(dtype=float),
                persistence[metric].to_numpy(dtype=float),
                bootstrap_indices,
                ci_level,
            )
            margin = float(
                config["selection"]["non_inferiority_margin"][metric]
            )
            threshold = -margin
            passes = bool(low > threshold)
            row[f"delta_{metric}_vs_persistence"] = point
            row[f"delta_{metric}_vs_persistence_ci_low"] = low
            row[f"delta_{metric}_vs_persistence_ci_high"] = high
            row[f"{metric}_noninferiority_threshold"] = threshold
            row[f"{metric}_noninferiority_passed"] = passes
            metric_deltas[metric] = {
                "delta_mean": point,
                "ci_low": low,
                "ci_high": high,
                "allowed_loss_margin": margin,
                "threshold": threshold,
                "passes": passes,
            }
            noninferior = noninferior and passes

        report_only_deltas = {}
        for metric in config["selection"]["report_only_metrics"]:
            point, low, high = paired_block_interval(
                row["_per_origin"][metric].to_numpy(dtype=float),
                persistence[metric].to_numpy(dtype=float),
                bootstrap_indices,
                ci_level,
            )
            row[f"delta_{metric}_vs_persistence"] = point
            row[f"delta_{metric}_vs_persistence_ci_low"] = low
            row[f"delta_{metric}_vs_persistence_ci_high"] = high
            report_only_deltas[metric] = {
                "delta_mean": point,
                "ci_low": low,
                "ci_high": high,
                "selection_gate": False,
            }

        ndcg_significant = ndcg_interval["ci_low"] > 0
        row["ndcg_beats_persistence_adjusted"] = bool(ndcg_significant)
        row["noninferiority_passed"] = bool(noninferior)
        row["qualifies_for_selection"] = bool(ndcg_significant and noninferior)
        comparisons[key] = {
            "delta_ndcg_mean": ndcg_point,
            "delta_ndcg_ci_low_bootstrap_max_abs": ndcg_interval["ci_low"],
            "delta_ndcg_ci_high_bootstrap_max_abs": ndcg_interval["ci_high"],
            "p_adjusted_ndcg_two_sided_bootstrap_max_abs": (
                ndcg_interval["p_adjusted_two_sided"]
            ),
            "ndcg_significant_after_multiplicity": bool(ndcg_significant),
            "noninferiority": metric_deltas,
            "report_only_metrics": report_only_deltas,
            "qualifies": bool(ndcg_significant and noninferior),
        }
        if row["qualifies_for_selection"]:
            winners.append(row)

    if not winners:
        return None, comparisons

    best = max(winners, key=lambda row: row["ndcg_at_3"])
    best_values = best["_per_origin"]["ndcg_at_3"].to_numpy(dtype=float)
    statistically_tied = [best]
    for row in winners:
        if row is best:
            continue
        point, low, high = paired_block_interval(
            row["_per_origin"]["ndcg_at_3"].to_numpy(dtype=float),
            best_values,
            bootstrap_indices,
            ci_level,
        )
        comparisons[row["configuration"]]["delta_vs_best_mean"] = point
        comparisons[row["configuration"]]["delta_vs_best_ci"] = [low, high]
        if low <= 0 <= high:
            statistically_tied.append(row)
    return (
        min(
            statistically_tied,
            key=lambda row: simple_candidate_key(row, config),
        ),
        comparisons,
    )


def attach_baseline_comparisons(
    rows: list[dict[str, Any]],
    baseline_origins: dict[str, pd.DataFrame],
    persistence_name: str,
    bootstrap_indices: np.ndarray,
    ci_level: float,
) -> None:
    persistence = baseline_origins[persistence_name]
    for row in rows:
        name = row["configuration"]
        origin_table = baseline_origins[name]
        if row.get("ndcg_at_3") in ("", None) or pd.isna(row.get("ndcg_at_3")):
            continue
        if name == persistence_name:
            point, low, high = 0.0, 0.0, 0.0
        else:
            point, low, high = paired_block_interval(
                origin_table["ndcg_at_3"].to_numpy(dtype=float),
                persistence["ndcg_at_3"].to_numpy(dtype=float),
                bootstrap_indices,
                ci_level,
            )
        row["delta_ndcg_vs_persistence"] = point
        row["delta_ndcg_vs_persistence_ci_low"] = low
        row["delta_ndcg_vs_persistence_ci_high"] = high
        row["baseline_ndcg_ci_above_zero_unadjusted"] = bool(low > 0)
        for metric in ["precision_at_3", "hit_at_3"]:
            if name == persistence_name:
                metric_point, metric_low, metric_high = 0.0, 0.0, 0.0
            else:
                metric_point, metric_low, metric_high = paired_block_interval(
                    origin_table[metric].to_numpy(dtype=float),
                    persistence[metric].to_numpy(dtype=float),
                    bootstrap_indices,
                    ci_level,
                )
            row[f"delta_{metric}_vs_persistence"] = metric_point
            row[f"delta_{metric}_vs_persistence_ci_low"] = metric_low
            row[f"delta_{metric}_vs_persistence_ci_high"] = metric_high


def attach_ablation_comparisons(
    rows: list[dict[str, Any]],
    config: dict[str, Any],
    bootstrap_indices: np.ndarray,
) -> list[dict[str, Any]]:
    ci_level = float(config["evaluation"]["ci_level"])
    comparisons = []
    ndcg_family: dict[str, list[dict[str, Any]]] = {}
    for pair in config["ablation"]["pairs"]:
        reference_set = pair["reference"]
        comparison_set = pair["comparison"]
        reference_rows = {
            config_hash(
                {
                    key: value
                    for key, value in row["_candidate"].items()
                    if key not in {"features", "feature_set", "configuration"}
                }
            ): row
            for row in rows
            if row["feature_set"] == reference_set
        }
        comparison_rows = {
            config_hash(
                {
                    key: value
                    for key, value in row["_candidate"].items()
                    if key not in {"features", "feature_set", "configuration"}
                }
            ): row
            for row in rows
            if row["feature_set"] == comparison_set
        }
        if set(reference_rows) != set(comparison_rows):
            raise RuntimeError(
                f"Ablation pair {reference_set}/{comparison_set} has unmatched models."
            )
        for signature, comparison_row in comparison_rows.items():
            reference_row = reference_rows[signature]
            suffix = f"{comparison_set}_vs_{reference_set}"
            record = {
                "reference": reference_set,
                "comparison": comparison_set,
                "reference_configuration": reference_row["configuration"],
                "comparison_configuration": comparison_row["configuration"],
                "model_family": comparison_row["model"],
                "adjustment": config["ablation"]["multiplicity_adjustment"],
                "secondary_metrics_inference": "exploratory_unadjusted",
            }
            ndcg_point, ndcg_samples = paired_bootstrap_samples(
                comparison_row["_per_origin"]["ndcg_at_3"].to_numpy(dtype=float),
                reference_row["_per_origin"]["ndcg_at_3"].to_numpy(dtype=float),
                bootstrap_indices,
            )
            ndcg_family.setdefault(comparison_row["model"], []).append(
                {
                    "record": record,
                    "row": comparison_row,
                    "suffix": suffix,
                    "point": ndcg_point,
                    "samples": ndcg_samples,
                }
            )
            record["delta_ndcg_at_3"] = ndcg_point
            for metric in config["ablation"]["secondary_metrics_unadjusted"]:
                point, low, high = paired_block_interval(
                    comparison_row["_per_origin"][metric].to_numpy(dtype=float),
                    reference_row["_per_origin"][metric].to_numpy(dtype=float),
                    bootstrap_indices,
                    ci_level,
                )
                field_suffix = f"{metric}_{suffix}"
                comparison_row[f"delta_{field_suffix}"] = point
                comparison_row[f"delta_{field_suffix}_ci_low"] = low
                comparison_row[f"delta_{field_suffix}_ci_high"] = high
                record[f"delta_{metric}"] = point
                record[f"delta_{metric}_ci_low"] = low
                record[f"delta_{metric}_ci_high"] = high
            comparisons.append(record)

    all_family_comparisons = [
        item
        for family_comparisons in ndcg_family.values()
        for item in family_comparisons
    ]
    all_points = np.asarray(
        [item["point"] for item in all_family_comparisons],
        dtype=float,
    )
    all_samples = np.column_stack(
        [item["samples"] for item in all_family_comparisons]
    )
    _, all_adjusted_p = bootstrap_max_abs_adjustment(
        all_points,
        all_samples,
        ci_level,
    )
    for index, item in enumerate(all_family_comparisons):
        pooled_p = float(all_adjusted_p[index])
        item["row"][
            f"p_adjusted_ndcg_at_3_{item['suffix']}_across_all_families"
        ] = pooled_p
        item["record"][
            "p_adjusted_ndcg_at_3_two_sided_bootstrap_max_abs_across_all_families"
        ] = pooled_p
        item["record"]["n_ablation_comparisons_across_all_families"] = len(
            all_family_comparisons
        )
        item["record"]["inference_status"] = config["ablation"][
            "inference_status"
        ]

    for model_family, family_comparisons in ndcg_family.items():
        points = np.asarray(
            [item["point"] for item in family_comparisons],
            dtype=float,
        )
        samples = np.column_stack(
            [item["samples"] for item in family_comparisons]
        )
        critical, adjusted_p = bootstrap_max_abs_adjustment(
            points,
            samples,
            ci_level,
        )
        for index, item in enumerate(family_comparisons):
            low = points[index] - critical
            high = points[index] + critical
            metric_suffix = f"ndcg_at_3_{item['suffix']}"
            item["row"][f"delta_{metric_suffix}"] = points[index]
            item["row"][f"delta_{metric_suffix}_ci_low"] = low
            item["row"][f"delta_{metric_suffix}_ci_high"] = high
            item["row"][
                f"p_adjusted_ndcg_at_3_{item['suffix']}_two_sided_bootstrap_max_abs"
            ] = adjusted_p[index]
            item["row"][
                f"p_adjusted_ndcg_at_3_{item['suffix']}_within_family"
            ] = float(adjusted_p[index])
            item["record"]["delta_ndcg_at_3_ci_low_bootstrap_max_abs"] = low
            item["record"]["delta_ndcg_at_3_ci_high_bootstrap_max_abs"] = high
            item["record"]["p_adjusted_ndcg_at_3_two_sided_bootstrap_max_abs"] = (
                float(adjusted_p[index])
            )
            item["record"][
                "p_adjusted_ndcg_at_3_two_sided_bootstrap_max_abs_within_family"
            ] = float(adjusted_p[index])
            item["record"]["correction_scope"] = (
                config["ablation"]["correction_scope"]
            )
            item["record"]["n_ablation_comparisons_family"] = len(
                family_comparisons
            )
            item["record"]["report_alpha"] = 1.0 - ci_level
    return comparisons


def compare_model_families(
    rows: list[dict[str, Any]],
    config: dict[str, Any],
    bootstrap_indices: np.ndarray,
) -> list[dict[str, Any]]:
    comparison_config = config["model_family_comparison"]
    ridge_name, boosting_name = comparison_config["families"]
    metric = comparison_config["metric"]
    ci_level = float(config["evaluation"]["ci_level"])
    results = []
    for feature_set in comparison_config["feature_sets"]:
        feature_rows = [row for row in rows if row["feature_set"] == feature_set]
        best_by_family = {}
        for family in [ridge_name, boosting_name]:
            family_rows = [
                row for row in feature_rows if row["model"] == family
            ]
            if not family_rows:
                raise RuntimeError(
                    f"No candidates for {family} in feature set {feature_set}."
                )
            best_by_family[family] = min(
                family_rows,
                key=lambda row: (
                    -float(row[metric]),
                    simple_candidate_key(row, config),
                ),
            )

        ridge_best = best_by_family[ridge_name]
        boosting_best = best_by_family[boosting_name]
        point, low, high = paired_block_interval(
            boosting_best["_per_origin"][metric].to_numpy(dtype=float),
            ridge_best["_per_origin"][metric].to_numpy(dtype=float),
            bootstrap_indices,
            ci_level,
        )
        boosting_best["best_ridge_configuration"] = ridge_best["configuration"]
        boosting_best["best_boosting_configuration"] = (
            boosting_best["configuration"]
        )
        boosting_best["delta_ndcg_boosting_minus_ridge"] = point
        boosting_best["delta_ndcg_boosting_minus_ridge_ci_low"] = low
        boosting_best["delta_ndcg_boosting_minus_ridge_ci_high"] = high
        boosting_best["family_comparison_n_origins"] = int(
            ridge_best["_per_origin"][metric].notna().sum()
        )
        results.append(
            {
                "feature_set": feature_set,
                "metric": metric,
                "ridge_configuration": ridge_best["configuration"],
                "ridge_parameters": {
                    "alpha": float(ridge_best["_candidate"]["alpha"]),
                },
                "ridge_validation_metric": float(ridge_best[metric]),
                "boosting_configuration": boosting_best["configuration"],
                "boosting_parameters": {
                    key: boosting_best["_candidate"][key]
                    for key in (
                        "learning_rate",
                        "max_iter",
                        "max_leaf_nodes",
                        "l2_regularization",
                    )
                },
                "boosting_validation_metric": float(boosting_best[metric]),
                "delta_boosting_minus_ridge": point,
                "ci_low": low,
                "ci_high": high,
                "n_origins": int(
                    ridge_best["_per_origin"][metric].notna().sum()
                ),
                "method": "paired_circular_moving_block_bootstrap",
                "ci_level": ci_level,
                "inference": comparison_config["inference"],
                "multiplicity_adjustment": comparison_config[
                    "multiplicity_adjustment"
                ],
                "within_family_selection": comparison_config[
                    "within_family_selection"
                ],
                "ridge_alpha_at_grid_boundary": float(
                    ridge_best["_candidate"]["alpha"]
                )
                in {
                    min(float(alpha) for alpha in config["ridge"]["alphas"]),
                    max(float(alpha) for alpha in config["ridge"]["alphas"]),
                },
                "boosting_learning_rate_at_grid_boundary": float(
                    boosting_best["_candidate"]["learning_rate"]
                )
                in {
                    min(
                        float(item["learning_rate"])
                        for item in config["boosting"]["configurations"]
                    ),
                    max(
                        float(item["learning_rate"])
                        for item in config["boosting"]["configurations"]
                    ),
                },
                "boosting_max_iter_at_grid_boundary": int(
                    boosting_best["_candidate"]["max_iter"]
                )
                in {
                    min(
                        int(item["max_iter"])
                        for item in config["boosting"]["configurations"]
                    ),
                    max(
                        int(item["max_iter"])
                        for item in config["boosting"]["configurations"]
                    ),
                },
            }
        )
    return results


def baseline_predictions(
    frame: pd.DataFrame,
    config: dict[str, Any],
) -> dict[str, np.ndarray]:
    predictions: dict[str, np.ndarray] = {}
    for name, spec in config["baselines"].items():
        kind = spec["kind"]
        if kind == "constant":
            predictions[name] = np.full(len(frame), float(spec["value"]))
        elif kind == "feature":
            values = frame[spec["feature"]].to_numpy(dtype=float)
            if "clip" in spec:
                values = np.clip(values, *map(float, spec["clip"]))
            predictions[name] = values
        elif kind == "growth_projection":
            share = frame[spec["share_feature"]].to_numpy(dtype=float)
            momentum = frame[spec["momentum_feature"]].to_numpy(dtype=float)
            predictions[name] = np.clip(share * (1.0 + momentum), 0.0, 1.0)
        else:
            raise ValueError(f"Unsupported baseline kind: {kind}")
        if predictions[name].shape != (len(frame),) or not np.isfinite(
            predictions[name]
        ).all():
            raise ValueError(f"Baseline {name} generated non-finite predictions.")
    return predictions


def selected_forecaster_definition(
    selected_kind: str,
    configuration: str,
    candidates: list[dict[str, Any]],
    config: dict[str, Any],
) -> dict[str, Any]:
    tie_breakers = config["evaluation"]["tie_breakers"]
    if selected_kind == "baseline":
        spec = config["baselines"][configuration]
        definition = {
            "kind": "baseline",
            "configuration": configuration,
            "prediction_spec": spec,
            "tie_breakers": tie_breakers,
        }
        if spec["kind"] == "feature":
            clip = spec.get("clip")
            feature = spec["feature"]
            definition["prediction_formula"] = (
                f"clip({feature}, {clip[0]}, {clip[1]})"
                if clip
                else feature
            )
        elif spec["kind"] == "growth_projection":
            definition["prediction_formula"] = spec["formula"]
        else:
            definition["prediction_formula"] = "constant(value)"
        return definition

    candidate = next(
        candidate
        for candidate in candidates
        if candidate["configuration"] == configuration
    )
    return {
        "kind": "regression_model",
        "configuration": configuration,
        "model": candidate["model"],
        "model_parameters": {
            key: value
            for key, value in candidate.items()
            if key not in {"features", "configuration", "feature_set", "target_protocol"}
        },
        "feature_set": candidate["feature_set"],
        "features": candidate["features"],
        "target_column": config["target"]["column"],
        "target_alias": config["target"]["alias"],
        "prediction_formula": "clip(model.predict(X), 0, 1)",
        "tie_breakers": tie_breakers,
    }


def environment_version() -> str:
    return (
        f"python={platform.python_version()};numpy={np.__version__};"
        f"pandas={pd.__version__};sklearn={sklearn.__version__};"
        f"joblib={joblib.__version__}"
    )


def run_id_for(config: dict[str, Any], dataset_hash: str, contract_hash: str) -> str:
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    return (
        f"{config['version']}_{timestamp}_{config_hash(config)[:8]}_"
        f"{dataset_hash[:8]}_{contract_hash[:8]}"
    )


def resolve_output_paths(
    approved: bool,
    run_id: str,
    lock_exists: bool,
    allow_additional_approved_run: bool,
) -> tuple[Path, Path, Path | None]:
    if not approved:
        return (
            EXPERIMENTS_DIR / f"validation_runs_exploratory_{run_id}.csv",
            EXPERIMENTS_DIR / f"validation_manifest_exploratory_{run_id}.json",
            None,
        )
    if lock_exists and not allow_additional_approved_run:
        raise RuntimeError(
            "A model lock already exists. Use --allow-additional-approved-run "
            "to write a separate versioned lock without overwriting it."
        )
    if lock_exists or allow_additional_approved_run:
        return (
            EXPERIMENTS_DIR / f"validation_runs_approved_{run_id}.csv",
            EXPERIMENTS_DIR / f"validation_manifest_approved_{run_id}.json",
            EXPERIMENTS_DIR / f"model_lock_manifest_{run_id}.json",
        )
    return RUNS_PATH, MANIFEST_PATH, LOCK_PATH


def write_csv_atomic(
    path: Path,
    dataframe: pd.DataFrame,
    overwrite: bool,
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary_name = tempfile.mkstemp(
        prefix=f".{path.name}.",
        suffix=".tmp",
        dir=path.parent,
    )
    os.close(descriptor)
    temporary_path = Path(temporary_name)
    try:
        dataframe.to_csv(temporary_path, index=False)
        publish_temporary_file(temporary_path, path, overwrite)
    finally:
        if temporary_path.exists():
            temporary_path.unlink()


def write_json_atomic(
    path: Path,
    payload: dict[str, Any],
    overwrite: bool,
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary_name = tempfile.mkstemp(
        prefix=f".{path.name}.",
        suffix=".tmp",
        dir=path.parent,
    )
    os.close(descriptor)
    temporary_path = Path(temporary_name)
    try:
        with temporary_path.open("w", encoding="utf-8") as handle:
            json.dump(payload, handle, indent=2, allow_nan=False)
            handle.write("\n")
        publish_temporary_file(temporary_path, path, overwrite)
    finally:
        if temporary_path.exists():
            temporary_path.unlink()


def publish_temporary_file(
    temporary_path: Path,
    destination: Path,
    overwrite: bool,
) -> None:
    if overwrite:
        os.replace(temporary_path, destination)
    else:
        try:
            os.link(temporary_path, destination)
        except FileExistsError:
            raise
        except OSError:
            created_destination = False
            try:
                with destination.open("xb") as output:
                    created_destination = True
                    with temporary_path.open("rb") as source:
                        shutil.copyfileobj(source, output)
                    output.flush()
                    os.fsync(output.fileno())
            except BaseException:
                if created_destination and destination.exists():
                    destination.unlink()
                raise
        temporary_path.unlink()


def write_json_exclusive(path: Path, payload: dict[str, Any]) -> None:
    write_json_atomic(path, payload, overwrite=False)


def validate_config(config: dict[str, Any]) -> None:
    if config["evaluation"]["test_tuning"] is not False:
        raise RuntimeError("TEST tuning is prohibited.")
    if config["evaluation"]["bootstrap_method"] != "circular_moving_block":
        raise RuntimeError("Unsupported bootstrap method.")
    if not 0 < float(config["evaluation"]["ci_level"]) < 1:
        raise RuntimeError("ci_level must be strictly between zero and one.")
    if int(config["evaluation"]["bootstrap_samples"]) < 1:
        raise RuntimeError("bootstrap_samples must be positive.")
    if int(config["evaluation"]["block_size"]) < 1:
        raise RuntimeError("block_size must be positive.")
    if config["selection"]["paired_test"] != config["evaluation"]["bootstrap_method"]:
        raise RuntimeError("Selection test and evaluation bootstrap must match.")
    if config["selection"]["multiplicity_adjustment"] != "bootstrap_max_abs":
        raise RuntimeError("Selection must use the bootstrap_max_abs correction.")
    report_alpha = float(config["selection"]["report_alpha"])
    if not 0 < report_alpha < 1:
        raise RuntimeError("report_alpha must be strictly between zero and one.")
    if not np.isclose(
        float(config["evaluation"]["ci_level"]),
        1.0 - report_alpha,
    ):
        raise RuntimeError("ci_level must equal 1 - report_alpha.")
    if config["selection"]["decision_rule"] != "adjusted_ci_and_noninferiority":
        raise RuntimeError("Unsupported selection decision rule.")
    if config["selection"]["lock_only_if_beats_persistence"] is not True:
        raise RuntimeError("Model lock must require a win against persistence.")
    if config["leakage"]["require_contract_allowlist"] is not True:
        raise RuntimeError("Feature contract allowlist enforcement is mandatory.")
    if not config["selection"]["non_inferiority_metrics"]:
        raise RuntimeError("At least one non-inferiority metric is required.")
    if set(config["selection"]["non_inferiority_metrics"]) - {"precision_at_3"}:
        raise RuntimeError("Unsupported non-inferiority metric.")
    margins = config["selection"]["non_inferiority_margin"]
    if set(margins) != set(config["selection"]["non_inferiority_metrics"]):
        raise RuntimeError("A non-inferiority margin is required for every metric.")
    if any(not 0 <= float(value) < 1 for value in margins.values()):
        raise RuntimeError("Non-inferiority margins must be in [0, 1).")
    report_only = set(config["selection"]["report_only_metrics"])
    if report_only & set(config["selection"]["non_inferiority_metrics"]):
        raise RuntimeError("Report-only metrics cannot also be selection gates.")
    if report_only - {"hit_at_3"}:
        raise RuntimeError("Unsupported report-only selection metric.")
    adjustment = config["selection"]["policy_adjustment"]
    if adjustment["updated_after_validation_review"] is not True:
        raise RuntimeError("Selection-policy adjustment must be disclosed.")
    if adjustment["test_data_consulted"] is not False or not adjustment["reason"]:
        raise RuntimeError("Selection-policy adjustment must document its rationale.")
    if config["selection"]["zero_baseline"] not in config["baselines"]:
        raise RuntimeError("Configured zero_baseline is missing from baselines.")
    if config["selection"]["baseline"] not in config["baselines"]:
        raise RuntimeError("Configured persistence baseline is missing from baselines.")
    if config["ablation"]["multiplicity_adjustment"] != "bootstrap_max_abs":
        raise RuntimeError("Ablation NDCG must use bootstrap_max_abs correction.")
    if config["ablation"]["correction_scope"] != "within_model_family":
        raise RuntimeError("Ablation correction scope must be within model family.")
    if config["ablation"]["reported_correction_scopes"] != [
        "across_all_families",
        "within_model_family",
    ]:
        raise RuntimeError("Both pooled and within-family ablation p-values are required.")
    ablation_adjustment = config["ablation"]["policy_adjustment"]
    if (
        ablation_adjustment["updated_after_validation_review"] is not True
        or ablation_adjustment["previous_correction_scope"] != "across_all_families"
        or ablation_adjustment["current_correction_scope"]
        != config["ablation"]["correction_scope"]
        or ablation_adjustment["test_data_consulted"] is not False
        or not ablation_adjustment["reason"]
    ):
        raise RuntimeError("Ablation correction-scope change must be disclosed.")
    family_adjustment = config["model_family_comparison"]["policy_adjustment"]
    if (
        family_adjustment["added_after_validation_review"] is not True
        or family_adjustment["test_data_consulted"] is not False
        or not family_adjustment["reason"]
    ):
        raise RuntimeError("Post-review model-family comparison must be disclosed.")
    expected_families = ["ridge", config["boosting"]["kind"]]
    if config["ablation"]["families"] != expected_families:
        raise RuntimeError("Ablation correction families must match the configured models.")
    if config["ablation"]["adjusted_metric"] != "ndcg_at_3":
        raise RuntimeError("Ablation correction is configured for NDCG@3 only.")
    if set(config["ablation"]["secondary_metrics_unadjusted"]) - {
        "precision_at_3",
        "hit_at_3",
    }:
        raise RuntimeError("Unsupported secondary ablation metric.")
    for pair in config["ablation"]["pairs"]:
        if pair["reference"] not in config["feature_sets"]:
            raise RuntimeError(f"Unknown ablation reference {pair['reference']!r}.")
        if pair["comparison"] not in config["feature_sets"]:
            raise RuntimeError(f"Unknown ablation comparison {pair['comparison']!r}.")
        if pair["reference"] == pair["comparison"]:
            raise RuntimeError("Ablation reference and comparison must differ.")
    pair_keys = [
        (pair["reference"], pair["comparison"])
        for pair in config["ablation"]["pairs"]
    ]
    if len(pair_keys) != len(set(pair_keys)):
        raise RuntimeError("Ablation pairs must be unique.")
    if config["protocol_agreement"]["status"] != "group_confirmed":
        raise RuntimeError("Target protocol agreement must be recorded.")
    if config["protocol_agreement"]["target_protocol"] != config["target"]["protocol"]:
        raise RuntimeError("Agreed target protocol does not match model target.")
    if not config["gate"]["approval_responsible_party"]:
        raise RuntimeError("Approval responsible party must be documented.")
    family_comparison = config["model_family_comparison"]
    if family_comparison["metric"] != "ndcg_at_3":
        raise RuntimeError("Model-family comparison must use NDCG@3.")
    if family_comparison["families"] != expected_families:
        raise RuntimeError("Model-family comparison order must be Ridge then boosting.")
    if set(family_comparison["feature_sets"]) - set(config["feature_sets"]):
        raise RuntimeError("Model-family comparison uses an unknown feature set.")
    if family_comparison["within_family_selection"] != (
        "highest_validation_metric_then_simple_candidate_key"
    ):
        raise RuntimeError("Unsupported within-family candidate selection rule.")
    if family_comparison["interval"] != config["evaluation"]["bootstrap_method"]:
        raise RuntimeError("Model-family interval must use the evaluation bootstrap.")
    if family_comparison["inference"] != (
        "descriptive_conditional_on_validation_selected_configs"
    ) or family_comparison["multiplicity_adjustment"] != "none":
        raise RuntimeError("Model-family comparison inference must be disclosed.")
    protocol_agreement = config["protocol_agreement"]
    if not protocol_agreement["record"]:
        raise RuntimeError("Protocol agreement document path is required.")
    if protocol_agreement["status"] != "group_confirmed":
        raise RuntimeError("Target protocol must have group-confirmed status.")
    if protocol_agreement["target_protocol"] != config["target"]["protocol"]:
        raise RuntimeError("Agreed target protocol does not match model target.")
    agreed_on = protocol_agreement["agreed_on"]
    try:
        parsed_agreement_date = datetime.strptime(agreed_on, "%Y-%m-%d")
    except (TypeError, ValueError) as error:
        raise RuntimeError("Protocol agreement date must use YYYY-MM-DD.") from error
    if parsed_agreement_date.strftime("%Y-%m-%d") != agreed_on:
        raise RuntimeError("Protocol agreement date must use YYYY-MM-DD.")
    growth_specs = [
        spec for spec in config["baselines"].values()
        if spec["kind"] == "growth_projection"
    ]
    for spec in growth_specs:
        if spec["formula"] != (
            "clip(share * (1 + one_week_vs_previous_one_week_momentum), 0, 1)"
        ):
            raise RuntimeError("Unsupported growth baseline formula.")
        if int(spec["recent_window_days"]) != int(spec["comparison_window_days"]):
            raise RuntimeError("Growth baseline windows must have equal durations.")
    for tie_breaker in config["evaluation"]["tie_breakers"]:
        if not isinstance(tie_breaker.get("ascending"), bool):
            raise RuntimeError("Each ranking tie-breaker requires an ascending flag.")
    tie_columns = [
        item["column"] for item in config["evaluation"]["tie_breakers"]
    ]
    if len(tie_columns) != len(set(tie_columns)):
        raise RuntimeError("Ranking tie-breaker columns must be unique.")


def run_training(args: argparse.Namespace) -> int:
    config_path = args.config.resolve()
    with config_path.open("r", encoding="utf-8") as handle:
        config = yaml.safe_load(handle)
    validate_config(config)
    protocol_doc_path = ROOT / config["protocol_agreement"]["record"]
    protocol_doc_sha256 = verify_protocol_document(
        protocol_doc_path,
        config["target"]["protocol"],
        config["protocol_agreement"]["status"],
        config["protocol_agreement"]["agreed_on"],
    )
    with (ROOT / config["data"]["window_config"]).open(
        "r", encoding="utf-8"
    ) as handle:
        window_config = yaml.safe_load(handle)
    observation_days = int(window_config["time"]["observation_days"])
    for spec in config["baselines"].values():
        if spec["kind"] == "growth_projection" and (
            int(spec["recent_window_days"]) != observation_days
            or int(spec["comparison_window_days"]) != observation_days
        ):
            raise RuntimeError(
                "Growth baseline windows must match the dataset observation window."
            )
    approved = bool(config["gate"]["approved"])
    if approved and not args.approve_training:
        raise RuntimeError("Approved training requires --approve-training.")
    if not approved and not args.exploratory_run:
        raise RuntimeError(
            "Training gate is closed. Use --exploratory-run for non-locking results."
        )
    allow_additional_approved_run = bool(
        getattr(args, "allow_additional_approved_run", False)
    )
    if allow_additional_approved_run and not args.approve_training:
        raise RuntimeError(
            "--allow-additional-approved-run requires --approve-training."
        )

    with (ROOT / config["data"]["contract"]).open("r", encoding="utf-8") as handle:
        contract = json.load(handle)
    with (ROOT / config["data"]["manifest"]).open("r", encoding="utf-8") as handle:
        data_manifest = json.load(handle)
    if approved:
        approval = config["gate"].get("approval")
        if not approval or not approval.get("approver") or not approval.get("date"):
            raise RuntimeError("Formal approver and date must be recorded.")
        if approval.get("target_protocol_confirmed") is not True:
            raise RuntimeError("Approval must explicitly confirm target protocol.")
        if contract.get("forecasting_authorized") is not True:
            raise RuntimeError("Data contract does not authorize forecasting.")
        if data_manifest.get("forecasting_authorized") is not True:
            raise RuntimeError("Data manifest does not authorize forecasting.")
    if contract.get("fit_policy") != "TRAIN only":
        raise RuntimeError("Contract fit policy must remain TRAIN only.")
    if config["target"]["protocol"] != "rolling_weekly_past_only":
        raise RuntimeError("Only rolling_weekly_past_only is supported.")
    if contract.get("target_aliases", {}).get(config["target"]["alias"]) != config[
        "target"
    ]["column"]:
        raise RuntimeError("Target alias does not match the data contract.")

    dataset_path = ROOT / config["data"]["dataset"]
    contract_path = ROOT / config["data"]["contract"]
    dataset_hash = sha256(dataset_path)
    contract_hash = sha256(contract_path)
    config_sha256 = sha256(config_path)
    expected_hash = data_manifest.get("artifact_fingerprints", {}).get(
        config["data"]["dataset"]
    )
    if not expected_hash:
        raise RuntimeError("Dataset hash is missing from the checked handoff manifest.")
    if expected_hash != dataset_hash:
        raise RuntimeError("Dataset hash differs from the checked handoff manifest.")
    expected_contract_hash = data_manifest.get("artifact_fingerprints", {}).get(
        config["data"]["contract"]
    )
    if not expected_contract_hash:
        raise RuntimeError("Contract hash is missing from the checked handoff manifest.")
    if expected_contract_hash != contract_hash:
        raise RuntimeError("Contract hash differs from the checked handoff manifest.")

    run_id = run_id_for(config, dataset_hash, contract_hash)
    runs_path, manifest_path, lock_path = resolve_output_paths(
        approved,
        run_id,
        LOCK_PATH.exists(),
        allow_additional_approved_run,
    )
    if not approved and (runs_path.exists() or manifest_path.exists()):
        raise FileExistsError("Exploratory result path already exists; refusing overwrite.")
    if lock_path is not None and lock_path.exists():
        raise FileExistsError(f"Refusing to overwrite existing model lock: {lock_path}")

    frame = pd.read_parquet(dataset_path)
    validate_feature_sets(config, contract, frame, observation_days)
    eligible = frame[
        frame["is_target_defined"].astype(bool)
        & frame["is_eligible_origin"].astype(bool)
    ].copy()
    train = eligible[eligible["split"] == "train"].copy()
    validation = eligible[eligible["split"] == "validation"].copy()
    if train.empty or validation.empty:
        raise RuntimeError("TRAIN or VAL eligible rows are empty.")
    train_validation = pd.concat([train, validation], ignore_index=True)
    validate_growth_feature_values(
        contract,
        train_validation,
        observation_days,
    )

    candidates = build_candidates(config)
    origins = sorted(validation["forecast_origin_utc"].drop_duplicates().tolist())
    evaluation = config["evaluation"]
    bootstrap_indices = block_sample_indices(
        len(origins),
        int(evaluation["block_size"]),
        int(evaluation["bootstrap_samples"]),
        np.random.default_rng(int(config["training"]["seed"])),
    )
    environment = environment_version()
    run_model_dir = MODEL_DIR / run_id
    if run_model_dir.exists():
        raise FileExistsError(f"Model run directory already exists: {run_model_dir}")
    EXPERIMENTS_DIR.mkdir(parents=True, exist_ok=True)

    seed = int(config["training"]["seed"])
    script_hash = sha256(Path(__file__).resolve())
    baseline_predictions_by_name = baseline_predictions(validation, config)
    zero_name = config["selection"]["zero_baseline"]
    persistence_name = config["selection"]["baseline"]
    if zero_name not in baseline_predictions_by_name:
        raise ValueError(f"Unknown zero baseline {zero_name!r}.")
    if persistence_name not in baseline_predictions_by_name:
        raise ValueError(f"Unknown persistence baseline {persistence_name!r}.")
    zero_scope = config["baselines"][zero_name]["scope"]
    if zero_scope != "mae_only":
        raise ValueError("The zero baseline must have scope=mae_only.")
    if config["baselines"][persistence_name]["kind"] != "feature":
        raise ValueError("Selection comparator must be the configured persistence baseline.")
    run_model_dir.mkdir(parents=True, exist_ok=False)

    zero_frame = validation.copy()
    zero_frame["prediction"] = baseline_predictions_by_name[zero_name]
    zero_metrics, _ = evaluate_predictions(
        zero_frame,
        "prediction",
        config,
        bootstrap_indices,
        zero_baseline_mae=1.0,
    )
    zero_baseline_mae = float(zero_metrics["mae"])

    baseline_rows: list[dict[str, Any]] = []
    baseline_origin: dict[str, pd.DataFrame] = {}
    for name, predictions in baseline_predictions_by_name.items():
        baseline_frame = validation.copy()
        baseline_frame["prediction"] = predictions
        metrics, origin_table = evaluate_predictions(
            baseline_frame,
            "prediction",
            config,
            bootstrap_indices,
            zero_baseline_mae,
        )
        scope = config["baselines"][name]["scope"]
        if scope == "mae_only":
            for metric in RANK_METRICS:
                metrics[metric] = ""
        elif scope == "rank_only":
            for metric in ERROR_METRICS:
                metrics[metric] = ""
        elif scope != "full":
            raise ValueError(f"Unsupported baseline scope {scope!r}.")
        baseline_origin[name] = origin_table
        baseline_rows.append(
            {
                "rank": "",
                "rank_basis": "ndcg_at_3",
                "is_selected": False,
                "provisional_selected": False,
                "model": "baseline",
                "configuration": name,
                "candidate": False,
                "seed": seed,
                "feature_set": "not_applicable",
                "n_features": 0,
                "alpha": "",
                "features_version": contract["feature_version"],
                "target_protocol": config["target"]["protocol"],
                "target_column": config["target"]["column"],
                "target_alias": config["target"]["alias"],
                **metrics,
                "n_origins": len(origins),
                "n_candidates_compared": len(candidates),
                "fit_seconds": 0.0,
                "predict_seconds": 0.0,
                "peak_rss_mb": "",
                "environment": environment,
                "model_version": "baseline",
                "artifact_path": "",
                "training_script_sha256": script_hash,
                "dataset_sha256": dataset_hash,
                "contract_sha256": contract_hash,
                "config_sha256": config_sha256,
                "ndcg_beats_persistence_adjusted": "",
                "precision_at_3_noninferiority_threshold": "",
                "precision_at_3_noninferiority_passed": "",
                "noninferiority_passed": "",
                "qualifies_for_selection": "",
                "baseline_ndcg_ci_above_zero_unadjusted": "",
                "status": "exploratory" if not approved else "reference",
            }
        )

    persistence_origin = baseline_origin[persistence_name]
    attach_baseline_comparisons(
        baseline_rows,
        baseline_origin,
        persistence_name,
        bootstrap_indices,
        float(evaluation["ci_level"]),
    )
    baseline_by_name = {row["configuration"]: row for row in baseline_rows}
    for row in baseline_rows:
        if row["configuration"] == persistence_name:
            row["delta_precision_at_3_vs_persistence"] = 0.0
            row["delta_precision_at_3_vs_persistence_ci_low"] = 0.0
            row["delta_precision_at_3_vs_persistence_ci_high"] = 0.0
            row["delta_hit_at_3_vs_persistence"] = 0.0
            row["delta_hit_at_3_vs_persistence_ci_low"] = 0.0
            row["delta_hit_at_3_vs_persistence_ci_high"] = 0.0

    warm_up(config, candidates)
    process = psutil.Process()
    total_started = time.perf_counter()
    budget = float(config["training"]["total_budget_seconds"])
    run_rows: list[dict[str, Any]] = []
    for candidate in candidates:
        if time.perf_counter() - total_started >= budget:
            raise TimeoutError(
                "Total validation budget exhausted; no partial result CSV is written."
            )
        model = build_model(candidate, config)
        train_x = train[candidate["features"]].to_numpy(dtype=float)
        validation_x = validation[candidate["features"]].to_numpy(dtype=float)
        train_y = train[config["target"]["column"]].to_numpy(dtype=float)
        with PeakRssMonitor(process) as monitor:
            fit_started = time.perf_counter()
            model.fit(train_x, train_y)
            fit_seconds = time.perf_counter() - fit_started
            predict_started = time.perf_counter()
            predictions = model.predict(validation_x)
            predict_seconds = time.perf_counter() - predict_started
        if not np.isfinite(predictions).all():
            raise RuntimeError(
                f"Candidate {candidate['configuration']} generated non-finite predictions."
            )
        validation_copy = validation.copy()
        validation_copy["prediction"] = np.clip(predictions, 0.0, 1.0)
        metrics, origin_table = evaluate_predictions(
            validation_copy,
            "prediction",
            config,
            bootstrap_indices,
            zero_baseline_mae,
        )
        candidate_id = candidate["configuration"]
        model_version = f"{config['version']}+{config_hash(candidate)}"
        artifact_path = run_model_dir / f"{candidate_id}.joblib"
        joblib.dump(
            {
                "model": model,
                "features": candidate["features"],
                "target": config["target"]["column"],
                "target_alias": config["target"]["alias"],
                "fit_split": "train",
                "selection_split": "validation",
                "candidate": candidate,
                "dataset_sha256": dataset_hash,
                "contract_sha256": contract_hash,
                "config_sha256": config_sha256,
                "training_script_sha256": script_hash,
                "model_version": model_version,
                "exploratory": not approved,
                "run_id": run_id,
            },
            artifact_path,
        )
        row = {
            "rank": "",
            "rank_basis": "ndcg_at_3",
            "is_selected": False,
            "provisional_selected": False,
            "model": candidate["model"],
            "configuration": candidate_id,
            "candidate": True,
            "seed": candidate["seed"],
            "feature_set": candidate["feature_set"],
            "n_features": len(candidate["features"]),
            "alpha": candidate.get("alpha", ""),
            "features_version": contract["feature_version"],
            "target_protocol": candidate["target_protocol"],
            "target_column": config["target"]["column"],
            "target_alias": config["target"]["alias"],
            **metrics,
            "n_origins": len(origins),
            "n_candidates_compared": len(candidates),
            "fit_seconds": round(fit_seconds, 6),
            "predict_seconds": round(predict_seconds, 6),
            "peak_rss_mb": round(monitor.peak / (1024 * 1024), 3),
            "environment": environment,
            "model_version": model_version,
            "artifact_path": artifact_path.relative_to(ROOT).as_posix(),
            "training_script_sha256": script_hash,
            "dataset_sha256": dataset_hash,
            "contract_sha256": contract_hash,
            "config_sha256": config_sha256,
            "ndcg_beats_persistence_adjusted": False,
            "precision_at_3_noninferiority_threshold": "",
            "precision_at_3_noninferiority_passed": False,
            "noninferiority_passed": False,
            "qualifies_for_selection": False,
            "baseline_ndcg_ci_above_zero_unadjusted": "",
            "status": "exploratory" if not approved else "completed",
            "_per_origin": origin_table,
            "_candidate": candidate,
        }
        run_rows.append(row)

    comparisons = attach_ablation_comparisons(
        run_rows,
        config,
        bootstrap_indices,
    )
    selected, persistence_comparisons = select_candidate(
        run_rows,
        persistence_origin,
        config,
        bootstrap_indices,
    )
    family_comparisons = compare_model_families(
        run_rows,
        config,
        bootstrap_indices,
    )

    ordered = sorted(
        run_rows,
        key=lambda row: (
            -float(row["ndcg_at_3"]),
            str(row["configuration"]),
        ),
    )
    for rank, row in enumerate(ordered, start=1):
        row["rank"] = rank
    for row in ordered:
        row.pop("_per_origin", None)
        row.pop("_candidate", None)

    chosen_row = selected if selected is not None else baseline_by_name[persistence_name]
    model_won = selected is not None
    if model_won:
        decision = (
            "model_winner_pending_formal_acceptance"
            if not approved
            else "model_winner_locked"
        )
        chosen_configuration = selected["configuration"]
        selected_kind = "model"
    else:
        decision = "persistence_locked" if approved else "persistence_provisional"
        chosen_configuration = persistence_name
        selected_kind = "baseline"
    forecaster_definition = selected_forecaster_definition(
        selected_kind,
        chosen_configuration,
        candidates,
        config,
    )

    if approved:
        chosen_row["is_selected"] = True
    else:
        chosen_row["provisional_selected"] = True

    output_rows = baseline_rows + ordered
    runs_path, manifest_path, lock_path = resolve_output_paths(
        approved,
        run_id,
        LOCK_PATH.exists(),
        allow_additional_approved_run,
    )
    if not approved and (runs_path.exists() or manifest_path.exists()):
        raise FileExistsError("Exploratory output exists; refusing to overwrite it.")
    dataframe = pd.DataFrame(output_rows)
    write_csv_atomic(
        runs_path,
        dataframe.reindex(columns=validation_csv_columns(config)),
        overwrite=approved and runs_path == RUNS_PATH,
    )

    persistence_metrics = baseline_by_name[persistence_name]
    persistence_summary = {
        key: persistence_metrics.get(key)
        for key in [
            "mae",
            "rmse",
            "ndcg_at_3",
            "ndcg_at_3_ci_low",
            "ndcg_at_3_ci_high",
            "precision_at_3",
            "random_precision_at_3",
            "precision_at_3_lift",
            "top1_hit",
            "hit_at_3",
        ]
    }
    manifest_data = {
        "status": "exploratory_not_locked" if not approved else "validated",
        "exploratory": not approved,
        "test_used_for_selection": False,
        "target_protocol": config["target"]["protocol"],
        "protocol_agreement": config["protocol_agreement"],
        "protocol_document_path": protocol_doc_path.relative_to(ROOT).as_posix(),
        "protocol_document_sha256": protocol_doc_sha256,
        "approval_responsible_party": config["gate"][
            "approval_responsible_party"
        ],
        "target_column": config["target"]["column"],
        "target_alias": config["target"]["alias"],
        "forecaster_definition": forecaster_definition,
        "selection_metric": config["selection"]["metric"],
        "persistence_baseline": persistence_name,
        "baseline_definitions": config["baselines"],
        "feature_sets": config["feature_sets"],
        "persistence_validation_metrics": persistence_summary,
        "n_origins": len(origins),
        "n_candidates_compared": len(candidates),
        "n_baselines": len(baseline_rows),
        "rank_definition": "rank is descending point NDCG@3; it is not selection.",
        "final_decision": decision,
        "selected_kind": selected_kind,
        "selected_configuration": chosen_configuration if approved else None,
        "provisional_selected": chosen_configuration if not approved else None,
        "selection_locked": bool(approved),
        "model_locked": bool(approved and model_won),
        "selection_rule": {
            "ndcg_significance": (
                "Paired circular moving-block bootstrap with non-studentized, "
                "two-sided bootstrap_max_abs familywise intervals; lower bound > 0 "
                "versus persistence."
            ),
            "multiplicity_adjustment": config["selection"]["multiplicity_adjustment"],
            "report_alpha": float(config["selection"]["report_alpha"]),
            "non_inferiority_metrics": config["selection"][
                "non_inferiority_metrics"
            ],
            "non_inferiority_margin": config["selection"][
                "non_inferiority_margin"
            ],
            "report_only_metrics": config["selection"]["report_only_metrics"],
            "policy_adjustment": config["selection"]["policy_adjustment"],
            "baseline_comparison_inference": (
                "Descriptive paired intervals; not multiplicity adjusted and not "
                "used for candidate selection."
            ),
            "tie_break": (
                "Among statistically tied qualifying models: configured model order, "
                "then fewer features, then lower Ridge alpha."
            ),
            "persistence_fallback": (
                "Choose persistence if no model passes the adjusted NDCG and "
                "non-inferiority rules."
            ),
        },
        "persistence_comparisons": persistence_comparisons,
        "ablation_pairs": comparisons,
        "model_family_comparisons": family_comparisons,
        "model_family_comparison_report": {
            "source_of_truth": "manifest",
            "results": family_comparisons,
            "interpretation": (
                "Use these paired validation results as the primary Ridge-versus-HGB "
                "report. They are descriptive and conditional on selecting each "
                "family's best configuration on the same validation data."
            ),
            "grid_boundary_limitations": {
                "ridge_alpha_bounds": [
                    min(float(alpha) for alpha in config["ridge"]["alphas"]),
                    max(float(alpha) for alpha in config["ridge"]["alphas"]),
                ],
                "boosting_learning_rate_bounds": [
                    min(
                        float(item["learning_rate"])
                        for item in config["boosting"]["configurations"]
                    ),
                    max(
                        float(item["learning_rate"])
                        for item in config["boosting"]["configurations"]
                    ),
                ],
                "boosting_max_iter_bounds": [
                    min(
                        int(item["max_iter"])
                        for item in config["boosting"]["configurations"]
                    ),
                    max(
                        int(item["max_iter"])
                        for item in config["boosting"]["configurations"]
                    ),
                ],
                "at_boundary_by_feature_set": [
                    {
                        "feature_set": item["feature_set"],
                        "ridge_alpha": item["ridge_parameters"]["alpha"],
                        "ridge_alpha_at_boundary": item[
                            "ridge_alpha_at_grid_boundary"
                        ],
                        "boosting_learning_rate": item[
                            "boosting_parameters"
                        ]["learning_rate"],
                        "boosting_learning_rate_at_boundary": item[
                            "boosting_learning_rate_at_grid_boundary"
                        ],
                        "boosting_max_iter": item["boosting_parameters"][
                            "max_iter"
                        ],
                        "boosting_max_iter_at_boundary": item[
                            "boosting_max_iter_at_grid_boundary"
                        ],
                    }
                    for item in family_comparisons
                ],
                "interpretation": (
                    "The best validation configurations touch grid boundaries; "
                    "the search may not bracket the optimum. Results are conditional "
                    "on this limited grid and do not establish a tuned optimum."
                ),
            },
        },
        "model_family_comparison_rule": config["model_family_comparison"],
        "model_family_comparison_inference": (
            "Paired CI is descriptive and conditional on selecting each family's "
            "best configuration on the same validation data. The comparison was "
            "added after reviewing validation; it is exploratory, not an independent "
            "confirmatory test."
        ),
        "model_family_comparison_policy_adjustment": config[
            "model_family_comparison"
        ]["policy_adjustment"],
        "ablation_inference": {
            "adjusted_metric": config["ablation"]["adjusted_metric"],
            "multiplicity_adjustment": config["ablation"][
                "multiplicity_adjustment"
            ],
            "correction_scope": config["ablation"]["correction_scope"],
            "reported_correction_scopes": config["ablation"][
                "reported_correction_scopes"
            ],
            "policy_adjustment": config["ablation"]["policy_adjustment"],
            "inference_status": config["ablation"]["inference_status"],
            "number_of_adjusted_comparisons_by_family": {
                family: sum(
                    item["model_family"] == family for item in comparisons
                )
                for family in config["ablation"]["families"]
            },
            "number_of_adjusted_comparisons_across_all_families": len(comparisons),
            "cross_family_adjustment": (
                "Reported as a sensitivity analysis across all eight comparisons; "
                "the within-family scope was adopted after validation review."
            ),
            "interpretation": (
                "Exploratory only. Within-family p-values must be shown alongside "
                "the pooled-across-families p-values and are not confirmatory."
            ),
            "secondary_metrics": {
                metric: "exploratory_unadjusted"
                for metric in config["ablation"]["secondary_metrics_unadjusted"]
            },
        },
        "bootstrap": {
            "method": config["evaluation"]["bootstrap_method"],
            "samples": int(config["evaluation"]["bootstrap_samples"]),
            "block_size": int(config["evaluation"]["block_size"]),
            "ci_level": float(config["evaluation"]["ci_level"]),
            "report_alpha": float(config["selection"]["report_alpha"]),
        },
        "dataset_sha256": dataset_hash,
        "contract_sha256": contract_hash,
        "config_sha256": config_sha256,
        "training_script_sha256": script_hash,
        "features_version": contract["feature_version"],
        "seed": seed,
        "config_version": config["version"],
        "run_id": run_id,
        "model_artifact_directory": run_model_dir.relative_to(ROOT).as_posix(),
        "validation_runs_path": runs_path.relative_to(ROOT).as_posix(),
        "total_budget_seconds": budget,
        "elapsed_seconds": round(time.perf_counter() - total_started, 6),
        "environment": environment,
        "approval": config["gate"].get("approval") if approved else None,
    }
    write_json_atomic(
        manifest_path,
        manifest_data,
        overwrite=approved and manifest_path == MANIFEST_PATH,
    )

    if approved:
        if lock_path is None:
            raise RuntimeError("Approved decision has no lock output path.")
        model_artifact = None
        if model_won:
            source = run_model_dir / f"{chosen_configuration}.joblib"
            selected_path = run_model_dir / "selected_model.joblib"
            shutil.copy2(source, selected_path)
            model_artifact = selected_path.relative_to(ROOT).as_posix()
        lock_data = {
            "status": "locked_before_test",
            "test_evaluated": False,
            "selection_locked": True,
            "model_locked": bool(model_won),
            "selected_kind": selected_kind,
            "selected_configuration": chosen_configuration,
            "model_artifact": model_artifact,
            "dataset_sha256": dataset_hash,
            "contract_sha256": contract_hash,
            "config_sha256": config_sha256,
            "training_script_sha256": script_hash,
            "target_protocol": config["target"]["protocol"],
            "protocol_document_path": protocol_doc_path.relative_to(ROOT).as_posix(),
            "protocol_document_sha256": protocol_doc_sha256,
            "forecaster_definition": forecaster_definition,
            "tie_breakers": config["evaluation"]["tie_breakers"],
            "validation_metrics": {
                key: chosen_row.get(key)
                for key in [
                    "ndcg_at_3",
                    "delta_ndcg_vs_persistence",
                    "delta_ndcg_vs_persistence_ci_low",
                    "delta_ndcg_vs_persistence_ci_high",
                    "precision_at_3",
                    "hit_at_3",
                    "mae",
                    "noninferiority_passed",
                    "qualifies_for_selection",
                ]
            },
            "persistence_validation_metrics": persistence_summary,
            "n_candidates_compared": len(candidates),
            "final_decision": decision,
            "selection_metric": config["selection"]["metric"],
            "selection_rule": manifest_data["selection_rule"],
            "approval": config["gate"]["approval"],
        }
        write_json_exclusive(lock_path, lock_data)

    print(f"Wrote {len(output_rows)} rows to {runs_path}")
    print(f"Decision: {decision}")
    print(f"Artifacts: {run_model_dir}")
    print("Paired Ridge-versus-boosting comparisons (descriptive):")
    print(pd.DataFrame(family_comparisons).to_string(index=False))
    print(
        pd.DataFrame(ordered)[
            [
                "rank",
                "model",
                "feature_set",
                "ndcg_at_3",
                "delta_ndcg_vs_persistence",
                "delta_ndcg_vs_persistence_ci_low",
                "p_adjusted_ndcg_vs_persistence_two_sided_bootstrap_max_abs",
                "delta_precision_at_3_vs_persistence_ci_low",
                "delta_hit_at_3_vs_persistence_ci_low",
                "ndcg_beats_persistence_adjusted",
                "noninferiority_passed",
                "qualifies_for_selection",
            ]
        ].to_string(index=False)
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(run_training(parse_args()))
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise
