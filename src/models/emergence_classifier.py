"""Emerging classifier gate and score/calibration reporting.

This module deliberately does not convert any cosine, normalized-score or
forecast-share value into an emerging probability.  Probability publication
requires the ND5.1 target gate, a verified label artifact, temporal validation,
and defensible calibration evidence.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import subprocess
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    average_precision_score,
    roc_auc_score,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from src.datasets.build_emerging_labels_ver1 import build_emerging_labels


ROOT = Path(__file__).resolve().parents[2]
MANIFEST_PATH = ROOT / "data" / "features" / "emerging_label_manifest_ver1.json"
LABEL_PATH = ROOT / "data" / "features" / "emerging_labels_ver1.parquet"
FORECAST_PATH = ROOT / "data" / "features" / "forecast_dataset_ver2.parquet"
CALIBRATION_OUTPUT = ROOT / "reports" / "results" / "calibration_validation.csv"
RUN_MANIFEST_OUTPUT = ROOT / "reports" / "results" / "emerging_classifier_run_manifest.json"
CONTRACT_PATH = ROOT / "data" / "features" / "forecast_feature_contract_ver2.json"

FEATURE_ALLOWLIST = (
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
    "has_complete_previous_window",
)

FORBIDDEN_FEATURES = (
    "historical_top3_hit",
    "tie_robust_positive",
    "future_post_count",
    "future_total_posts",
    "target_prominence",
    "target_rank",
    "target_top1_hit",
    "target_top3_hit",
)

PROBABILITY_NA_REASON = (
    "N/A: insufficient temporally separated evidence; "
    "ND5.1 target-semantics alignment is not confirmed"
)


@dataclass(frozen=True)
class TrainingGate:
    nd51_aligned: bool
    project_freeze_confirmed: bool
    forecasting_authorized: bool
    manifest_verified: bool
    label_artifact_verified: bool
    forecast_artifact_verified: bool
    test_analyzed: bool
    model_training_performed: bool

    @property
    def training_allowed(self) -> bool:
        return (
            self.nd51_aligned
            and self.project_freeze_confirmed
            and not self.forecasting_authorized
            and self.manifest_verified
            and self.label_artifact_verified
            and self.forecast_artifact_verified
            and not self.test_analyzed
            and not self.model_training_performed
        )


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while True:
            chunk = handle.read(1024 * 1024)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def load_manifest(path: Path = MANIFEST_PATH) -> dict:
    if not path.is_file():
        raise FileNotFoundError(f"Emerging label manifest missing: {path}")
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def verify_training_gate(
    manifest_path: Path = MANIFEST_PATH,
    label_path: Path = LABEL_PATH,
    forecast_path: Path = FORECAST_PATH,
) -> tuple[TrainingGate, dict]:
    """Verify all hard gates; no fit or probability claim is made here."""
    manifest = load_manifest(manifest_path)

    manifest_verified = manifest.get("forecast_dataset_sha256") is not None
    if forecast_path.is_file():
        forecast_verified = (
            sha256(forecast_path).lower()
            == str(manifest.get("forecast_dataset_sha256", "")).lower()
        )
    else:
        forecast_verified = False

    if label_path.is_file():
        label_fingerprint = str(
            manifest.get("artifact_fingerprints", {}).get(
                "data/features/emerging_labels_ver1.parquet", ""
            )
        ).lower()
        label_verified = (
            bool(label_fingerprint)
            and sha256(label_path).lower() == label_fingerprint
        )
    else:
        label_verified = False

    gate = TrainingGate(
        nd51_aligned=bool(manifest.get("nd5_1_alignment_confirmed", False)),
        project_freeze_confirmed=bool(
            manifest.get("project_freeze_completed", False)
        ),
        forecasting_authorized=bool(manifest.get("forecasting_authorized", False)),
        manifest_verified=manifest_verified,
        label_artifact_verified=label_verified,
        forecast_artifact_verified=forecast_verified,
        test_analyzed=bool(manifest.get("test_analyzed", True)),
        model_training_performed=bool(
            manifest.get("model_training_performed", False)
        ),
    )
    return gate, manifest


def validate_feature_allowlist(features: Iterable[str]) -> list[str]:
    features = list(features)
    forbidden = sorted(set(features).intersection(FORBIDDEN_FEATURES))
    if forbidden:
        raise ValueError(
            "Forbidden emerging-classifier feature(s): " + ", ".join(forbidden)
        )
    changed = sorted(set(features).difference(FEATURE_ALLOWLIST))
    if changed:
        raise ValueError(
            "Feature(s) outside the approved allowlist: " + ", ".join(changed)
        )
    contract = json.loads(CONTRACT_PATH.read_text(encoding="utf-8"))
    contract_features = contract.get("feature_columns", [])
    if set(features) != set(contract_features):
        raise ValueError(
            "Runtime feature list does not match forecast_feature_contract_ver2.json."
        )
    return features


def drop_na_labels(labels: pd.DataFrame, column: str = "target_emerging") -> pd.DataFrame:
    """Remove undefined/ineligible rows before classifier fit or evaluation."""
    if column not in labels.columns:
        raise ValueError(f"Missing target column: {column}")
    usable = labels.loc[labels[column].notna()].copy()
    if usable.empty:
        raise ValueError("No usable emerging labels after NA removal.")
    if not usable[column].isin([0, 1]).all():
        raise ValueError("Emerging target must contain only 0/1 or NA.")
    return usable


def calibration_na_report(
    gate: TrainingGate,
    manifest: dict,
) -> pd.DataFrame:
    support = manifest.get("support_summary", [])
    train = next(
        (row for row in support if str(row.get("split", "")).upper() == "TRAIN"),
        {},
    )
    validation = next(
        (
            row
            for row in support
            if str(row.get("split", "")).upper() == "VALIDATION"
        ),
        {},
    )

    reasons = []
    if not gate.nd51_aligned:
        reasons.append("ND5.1 alignment pending")
    if not gate.project_freeze_confirmed:
        reasons.append("project-level freeze pending")
    if not gate.label_artifact_verified:
        reasons.append("verified target table unavailable")
    if not gate.forecast_artifact_verified:
        reasons.append("forecast dataset hash mismatch or unavailable")

    return pd.DataFrame(
        [
            {
                "split": "VALIDATION",
                "status": "N/A",
                "probability_status": PROBABILITY_NA_REASON,
                "emerging_status": (
                    "score-only research; probability N/A"
                ),
                "n_total_manifest": int(manifest.get("positive_rows", 0))
                + int(manifest.get("negative_rows", 0))
                + int(manifest.get("undefined_rows", 0)),
                "n_usable_train": int(train.get("positive", 0))
                + int(train.get("negative", 0)),
                "n_positive_train": int(train.get("positive", 0)),
                "n_negative_train": int(train.get("negative", 0)),
                "n_usable_validation": int(validation.get("positive", 0))
                + int(validation.get("negative", 0)),
                "n_positive_validation": int(validation.get("positive", 0)),
                "n_negative_validation": int(validation.get("negative", 0)),
                "brier_score": pd.NA,
                "brier_skill_score": pd.NA,
                "log_loss": pd.NA,
                "oe_ratio": pd.NA,
                "calibration_intercept": pd.NA,
                "calibration_intercept_ci_low": pd.NA,
                "calibration_intercept_ci_high": pd.NA,
                "calibration_slope": pd.NA,
                "calibration_slope_ci_low": pd.NA,
                "calibration_slope_ci_high": pd.NA,
                "reliability_bin_count": 0,
                "reliability_n_samples": pd.NA,
                "reliability_n_events": pd.NA,
                "reason": "; ".join(reasons),
            }
        ]
    )


def write_calibration_report(
    output_path: Path = CALIBRATION_OUTPUT,
) -> pd.DataFrame:
    gate, manifest = verify_training_gate()
    report = calibration_na_report(gate, manifest)
    return report


def upsert_probability_na(output_path: Path = CALIBRATION_OUTPUT) -> pd.DataFrame:
    report = write_calibration_report(output_path)
    report["row_type"] = "probability_na"
    if output_path.is_file():
        existing = pd.read_csv(output_path)
        existing = existing.loc[
            existing.get("row_type", pd.Series(dtype=str)).fillna("").ne(
                "probability_na"
            )
        ].copy()
        unified = pd.concat([existing, report], ignore_index=True, sort=False)
    else:
        unified = report
    output_path.parent.mkdir(parents=True, exist_ok=True)
    unified.to_csv(output_path, index=False)
    return report


def write_run_manifest(
    gate: TrainingGate,
    train_rows: int,
    validation_rows: int,
    test_rows: int,
) -> dict:
    try:
        commit = subprocess.run(
            ["git", "-C", str(ROOT), "rev-parse", "HEAD"],
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
    except Exception:
        commit = None

    manifest = {
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "command": "python -m src.models.emergence_classifier --run-research",
        "git_commit": commit,
        "python": sys.version,
        "platform": platform.platform(),
        "seed": 42,
        "block_bootstrap_samples": 2000,
        "block_size": 4,
        "gate": gate.__dict__,
        "training_allowed": gate.training_allowed,
        "research_only": True,
        "test_rows_not_used": test_rows,
        "forecast_dataset_sha256": sha256(FORECAST_PATH),
        "label_table_sha256": sha256(LABEL_PATH),
        "script_sha256": sha256(Path(__file__).resolve()),
        "contract_sha256": sha256(CONTRACT_PATH),
        "train_rows": train_rows,
        "validation_rows": validation_rows,
        "probability_status": "N/A",
    }
    RUN_MANIFEST_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    RUN_MANIFEST_OUTPUT.write_text(
        json.dumps(manifest, indent=2),
        encoding="utf-8",
    )
    return manifest


def build_label_artifact(
    forecast_path: Path = FORECAST_PATH,
    output_path: Path = LABEL_PATH,
) -> pd.DataFrame:
    forecast = pd.read_parquet(forecast_path)
    work = forecast.loc[
        forecast["split"].str.upper().isin(["TRAIN", "VALIDATION"])
    ].copy()
    labels = build_emerging_labels(work)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    labels.to_parquet(output_path, index=False)
    return labels


def pooled_average_precision(frame: pd.DataFrame, score_col: str) -> float:
    y = frame["target_emerging"].to_numpy(dtype=int)
    if y.sum() == 0:
        return np.nan
    return float(average_precision_score(y, frame[score_col].to_numpy(dtype=float)))


def rank_with_tie_breakers(frame: pd.DataFrame, score_col: str) -> pd.Series:
    ordered = frame.sort_values(
        ["forecast_origin_utc", score_col, "historical_cumulative_posts", "candidate_id"],
        ascending=[True, False, False, True],
        kind="mergesort",
    )
    ranks = ordered.groupby("forecast_origin_utc", sort=False).cumcount().add(1)
    return ranks.reindex(frame.index)


def block_bootstrap_ap(frame: pd.DataFrame, score_col: str, samples: int = 2000, block: int = 4):
    origins = sorted(frame["forecast_origin_utc"].unique())
    groups = [
        frame.loc[frame["forecast_origin_utc"].eq(origin)].copy()
        for origin in origins
    ]
    rng = np.random.default_rng(42)
    estimates = []
    n = len(groups)
    for _ in range(samples):
        starts = rng.integers(0, n, size=int(np.ceil(n / block)))
        selected = [
            groups[index]
            for start in starts
            for index in (np.arange(start, start + block) % n)
        ]
        sample = pd.concat(selected[:n], ignore_index=True)
        estimate = pooled_average_precision(sample, score_col)
        if np.isfinite(estimate):
            estimates.append(estimate)
    if not estimates:
        return np.nan, np.nan
    return tuple(float(x) for x in np.quantile(estimates, [0.025, 0.975]))


def block_bootstrap_paired_ap(frame: pd.DataFrame, model_col: str, baseline_col: str,
                               samples: int = 2000, block: int = 4):
    origins = sorted(frame["forecast_origin_utc"].unique())
    groups = [
        frame.loc[frame["forecast_origin_utc"].eq(origin)].copy()
        for origin in origins
    ]
    rng = np.random.default_rng(42)
    estimates = []
    n = len(groups)
    for _ in range(samples):
        starts = rng.integers(0, n, size=int(np.ceil(n / block)))
        selected = [
            groups[index]
            for start in starts
            for index in (np.arange(start, start + block) % n)
        ]
        sample = pd.concat(selected[:n], ignore_index=True)
        model_ap = pooled_average_precision(sample, model_col)
        baseline_ap = pooled_average_precision(sample, baseline_col)
        if np.isfinite(model_ap) and np.isfinite(baseline_ap):
            estimates.append(model_ap - baseline_ap)
    if not estimates:
        return np.nan, np.nan
    return tuple(float(x) for x in np.quantile(estimates, [0.025, 0.975]))


def block_bootstrap_origin_metrics(
    frame: pd.DataFrame,
    model_col: str,
    baseline_col: str,
    samples: int = 2000,
    block: int = 4,
):
    origin_rows = []
    model_ranks = rank_with_tie_breakers(frame, model_col)
    baseline_ranks = rank_with_tie_breakers(frame, baseline_col)
    for _, origin in frame.groupby("forecast_origin_utc"):
        if origin["target_emerging"].sum() == 0:
            continue
        positive = origin["target_emerging"].eq(1)
        origin_rows.append({
            "model_ap": pooled_average_precision(origin, model_col),
            "baseline_ap": pooled_average_precision(origin, baseline_col),
            "model_rank": float(model_ranks.loc[origin.index].loc[positive].mean()),
            "baseline_rank": float(baseline_ranks.loc[origin.index].loc[positive].mean()),
        })
    origin_frame = pd.DataFrame(origin_rows)
    if origin_frame.empty:
        return {
            "paired_mean_ap_by_origin_ci": (np.nan, np.nan),
            "paired_mean_positive_rank_ci": (np.nan, np.nan),
            "model_mean_positive_rank_ci": (np.nan, np.nan),
            "baseline_mean_positive_rank_ci": (np.nan, np.nan),
        }

    rng = np.random.default_rng(42)
    ap_diffs = []
    rank_diffs = []
    model_rank_means = []
    baseline_rank_means = []
    n = len(origin_frame)
    for _ in range(samples):
        starts = rng.integers(0, n, size=int(np.ceil(n / block)))
        indexes = [
            index
            for start in starts
            for index in (np.arange(start, start + block) % n)
        ][:n]
        sample = origin_frame.iloc[indexes]
        ap_diffs.append(
            float(sample["model_ap"].mean() - sample["baseline_ap"].mean())
        )
        rank_diffs.append(
            float(sample["model_rank"].mean() - sample["baseline_rank"].mean())
        )
        model_rank_means.append(float(sample["model_rank"].mean()))
        baseline_rank_means.append(float(sample["baseline_rank"].mean()))

    def ci(values):
        return tuple(float(x) for x in np.quantile(values, [0.025, 0.975])) if values else (np.nan, np.nan)

    return {
        "paired_mean_ap_by_origin_ci": ci(ap_diffs),
        "paired_mean_positive_rank_ci": ci(rank_diffs),
        "model_mean_positive_rank_ci": ci(model_rank_means),
        "baseline_mean_positive_rank_ci": ci(baseline_rank_means),
    }


def block_bootstrap_mean_origin_ap(frame: pd.DataFrame, score_col: str,
                                   samples: int = 2000, block: int = 4):
    ap_by_origin = []
    for _, origin in frame.groupby("forecast_origin_utc"):
        if origin["target_emerging"].sum() > 0:
            ap_by_origin.append(pooled_average_precision(origin, score_col))
    ap_by_origin = np.asarray(ap_by_origin, dtype=float)
    if len(ap_by_origin) == 0:
        return np.nan, np.nan
    rng = np.random.default_rng(42)
    estimates = []
    n = len(ap_by_origin)
    for _ in range(samples):
        starts = rng.integers(0, n, size=int(np.ceil(n / block)))
        indexes = [
            index
            for start in starts
            for index in (np.arange(start, start + block) % n)
        ][:n]
        estimates.append(float(np.mean(ap_by_origin[indexes])))
    return tuple(float(x) for x in np.quantile(estimates, [0.025, 0.975]))


def block_bootstrap_max_abs(
    frame: pd.DataFrame,
    comparisons: list[tuple[str, str, str]],
    samples: int = 2000,
    block: int = 4,
):
    origins = sorted(frame["forecast_origin_utc"].unique())
    groups = [
        frame.loc[frame["forecast_origin_utc"].eq(origin)].copy()
        for origin in origins
    ]
    rng = np.random.default_rng(42)
    centered_differences = []
    centered_by_comparison = {name: [] for name, _, _ in comparisons}
    point_estimates = {}
    for name, model_col, baseline_col in comparisons:
        point_estimates[name] = (
            pooled_average_precision(frame, model_col)
            - pooled_average_precision(frame, baseline_col)
        )
    n = len(groups)
    for _ in range(samples):
        starts = rng.integers(0, n, size=int(np.ceil(n / block)))
        selected = [
            groups[index]
            for start in starts
            for index in (np.arange(start, start + block) % n)
        ]
        sample = pd.concat(selected[:n], ignore_index=True)
        bootstrap_differences = []
        for name, model_col, baseline_col in comparisons:
            model_ap = pooled_average_precision(sample, model_col)
            baseline_ap = pooled_average_precision(sample, baseline_col)
            if np.isfinite(model_ap) and np.isfinite(baseline_ap):
                bootstrap_delta = model_ap - baseline_ap
                centered = bootstrap_delta - point_estimates[name]
                bootstrap_differences.append(centered)
                centered_by_comparison[name].append(centered)
        if bootstrap_differences:
            centered_differences.append(
                max(abs(value) for value in bootstrap_differences)
            )
    if not centered_differences:
        return np.nan, {}
    threshold = float(np.quantile(centered_differences, 0.95))
    adjusted_cis = {}
    for name, _ in [(name, value) for name, value in point_estimates.items()]:
        values = np.asarray(centered_by_comparison[name], dtype=float)
        if values.size == 0:
            adjusted_cis[name] = (np.nan, np.nan)
        else:
            adjusted_cis[name] = (
                point_estimates[name] - threshold,
                point_estimates[name] + threshold,
            )
    return threshold, adjusted_cis


def grouped_top3_metrics(frame: pd.DataFrame, score_col: str, k: int = 3):
    ranks = rank_with_tie_breakers(frame, score_col)
    selected = ranks.le(k)
    y = frame["target_emerging"].to_numpy(dtype=int)
    positives = int(y.sum())
    tp = int(frame.loc[selected, "target_emerging"].sum())
    n_slots = int(selected.sum())
    return (
        tp / n_slots if n_slots else np.nan,
        tp / positives if positives else np.nan,
        tp,
        positives,
        n_slots,
    )


def train_and_evaluate() -> tuple[pd.DataFrame, pd.DataFrame]:
    gate, manifest = verify_training_gate()
    if not gate.forecast_artifact_verified:
        raise ValueError("Forecast dataset hash does not match the manifest.")
    if not gate.label_artifact_verified:
        raise ValueError("Emerging label table hash does not match the manifest.")

    test_rows = pd.read_parquet(
        FORECAST_PATH,
        columns=["split"],
    )
    test_row_count = int(test_rows["split"].str.upper().eq("TEST").sum())

    forecast = pd.read_parquet(
        FORECAST_PATH,
        filters=[("split", "in", ["train", "validation"])],
    )
    forecast = forecast.loc[
        forecast["split"].str.upper().isin(["TRAIN", "VALIDATION"])
    ].copy()
    labels = pd.read_parquet(LABEL_PATH)
    data = forecast.merge(
        labels,
        on=["forecast_origin_utc", "candidate_id", "split"],
        how="inner",
        validate="one_to_one",
    )

    usable = data["target_emerging"].notna()
    recomputed_top3 = data.sort_values(
        ["forecast_origin_utc", "historical_post_count", "candidate_id"],
        ascending=[True, False, True],
        kind="mergesort",
    )
    recomputed_top3["_historical_rank"] = (
        recomputed_top3.groupby("forecast_origin_utc", sort=False)
        .cumcount()
        .add(1)
    )
    recomputed_top3["_recomputed_top3"] = (
        recomputed_top3["_historical_rank"].le(3)
        & recomputed_top3["historical_post_count"].fillna(0).gt(0)
    )
    recomputed_top3["baseline_next_rank_score"] = (
        recomputed_top3["_historical_rank"].eq(4).astype(float)
    )
    recomputed_top3 = recomputed_top3.sort_index()
    recomputed_top3["_recomputed_top3"] = recomputed_top3["_recomputed_top3"].astype(bool)
    if not recomputed_top3["_recomputed_top3"].equals(
        recomputed_top3["historical_top3_hit"].fillna(False).astype(bool)
    ):
        raise ValueError("Historical Top-3 diagnostic mismatch.")
    if recomputed_top3.loc[
        recomputed_top3["target_emerging"].eq(1),
        "_recomputed_top3",
    ].any():
        raise ValueError("Positive emerging label found in historical Top-3.")
    data = recomputed_top3
    data = data.loc[usable & ~data["historical_top3_hit"]].copy()

    features = validate_feature_allowlist(list(FEATURE_ALLOWLIST))
    train = data["split"].str.upper().eq("TRAIN")
    validation = data["split"].str.upper().eq("VALIDATION")

    logistic = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scale", StandardScaler()),
        ("model", LogisticRegression(
            class_weight="balanced",
            C=1.0,
            max_iter=1000,
            random_state=42,
        )),
    ])
    logistic.fit(data.loc[train, features], data.loc[train, "target_emerging"].astype(int))
    val_score = logistic.predict_proba(
        data.loc[validation, features]
    )[:, 1]

    hgb = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("model", HistGradientBoostingClassifier(
            learning_rate=0.05,
            max_iter=100,
            max_leaf_nodes=15,
            l2_regularization=1.0,
            early_stopping=False,
            random_state=42,
        )),
    ])
    hgb.fit(data.loc[train, features], data.loc[train, "target_emerging"].astype(int))
    hgb_score = hgb.predict_proba(
        data.loc[validation, features]
    )[:, 1]

    val = data.loc[validation].copy()
    y = val["target_emerging"].astype(int).to_numpy()
    val["emerging_score"] = val_score
    val["hgb_emerging_score"] = hgb_score

    prevalence = float(y.mean())

    rng = np.random.default_rng(42)
    val["baseline_random_score"] = rng.random(len(val))

    val["baseline_historical_prominence_score"] = val["historical_prominence"]
    val["baseline_historical_growth_momentum_score"] = (
        val["historical_growth_momentum"].fillna(0)
    )

    score_columns = [
        ("logistic_balanced", "emerging_score"),
        ("hist_gradient_boosting", "hgb_emerging_score"),
        ("baseline_random", "baseline_random_score"),
        ("baseline_historical_prominence", "baseline_historical_prominence_score"),
        ("baseline_historical_growth_momentum", "baseline_historical_growth_momentum_score"),
        ("baseline_next_rank_after_top3", "baseline_next_rank_score"),
    ]

    metrics = []
    for name, score_col in score_columns:
        ap = pooled_average_precision(val, score_col)
        ap_low, ap_high = block_bootstrap_ap(val, score_col)

        precision, recall, tp, positives, n_slots = grouped_top3_metrics(
            val, score_col, k=3
        )
        ranks = rank_with_tie_breakers(val, score_col)
        positive_ranks = ranks.loc[val["target_emerging"].eq(1)]

        ap_by_origin = []
        for _, origin in val.groupby("forecast_origin_utc"):
            if origin["target_emerging"].sum() > 0:
                ap_by_origin.append(pooled_average_precision(
                    origin, score_col
                ))

        roc = roc_auc_score(y, val[score_col]) if len(np.unique(y)) > 1 else np.nan
        metrics.append({
            "model": name,
            "n_total": len(y),
            "n_positive": int(y.sum()),
            "n_negative": int(len(y) - y.sum()),
            "n_origins": val["forecast_origin_utc"].nunique(),
            "prevalence": prevalence,
            "average_precision": ap,
            "ap_ci_low": ap_low,
            "ap_ci_high": ap_high,
            "ap_lift_vs_prevalence": ap / prevalence if prevalence else np.nan,
            "ap_difference_vs_prevalence": ap - prevalence,
            "roc_auc_secondary": roc,
            "precision_at_3_global": precision,
            "recall_at_3_global": recall,
            "top3_true_positives": tp,
            "top3_slots": n_slots,
            "top3_positive_denominator": positives,
            "mean_positive_rank": float(positive_ranks.mean()) if len(positive_ranks) else np.nan,
            "mean_ap_by_origin": float(np.mean(ap_by_origin)) if ap_by_origin else np.nan,
            "tie_robust_positive_n": int(
                val.loc[val["tie_robust_positive"].fillna(False).eq(True),
                        "target_emerging"].sum()
            ),
            "tie_sensitive_positive_n": int(
                val.loc[val["tie_robust_positive"].eq(False),
                        "target_emerging"].sum()
            ),
            "probability_status": "N/A: calibration not performed",
            "test_row_count_not_used": test_row_count,
            "nd51_alignment_confirmed": gate.nd51_aligned,
            "project_freeze_confirmed": gate.project_freeze_confirmed,
        })

    report = pd.DataFrame(metrics)
    report["brier_score"] = pd.NA
    report["brier_skill_score"] = pd.NA
    report["log_loss"] = pd.NA
    report["oe_ratio"] = pd.NA
    report["calibration_intercept"] = pd.NA
    report["calibration_slope"] = pd.NA
    report["reliability_bin_count"] = 0

    baseline_cols = {
        "baseline_random": "baseline_random_score",
        "baseline_historical_prominence": "baseline_historical_prominence_score",
        "baseline_historical_growth_momentum": "baseline_historical_growth_momentum_score",
        "baseline_next_rank_after_top3": "baseline_next_rank_score",
    }
    for model_col in ["emerging_score", "hgb_emerging_score"]:
        model_name = (
            "logistic_balanced" if model_col == "emerging_score"
            else "hist_gradient_boosting"
        )
        origin_ci = block_bootstrap_origin_metrics(
            val, model_col, "baseline_historical_prominence_score"
        )
        ap_origin_low, ap_origin_high = block_bootstrap_mean_origin_ap(
            val, score_col=model_col
        )
        report.loc[
            report["model"].eq(model_name),
            "mean_ap_by_origin_ci_low",
        ] = ap_origin_low
        report.loc[
            report["model"].eq(model_name),
            "mean_ap_by_origin_ci_high",
        ] = ap_origin_high
        report.loc[
            report["model"].eq(model_name),
            "paired_mean_ap_by_origin_vs_prominence_ci_low",
        ] = origin_ci["paired_mean_ap_by_origin_ci"][0]
        report.loc[
            report["model"].eq(model_name),
            "paired_mean_ap_by_origin_vs_prominence_ci_high",
        ] = origin_ci["paired_mean_ap_by_origin_ci"][1]
        report.loc[
            report["model"].eq(model_name),
            "mean_positive_rank_ci_low",
        ] = origin_ci["model_mean_positive_rank_ci"][0]
        report.loc[
            report["model"].eq(model_name),
            "mean_positive_rank_ci_high",
        ] = origin_ci["model_mean_positive_rank_ci"][1]
        report.loc[
            report["model"].eq(model_name),
            "paired_mean_positive_rank_vs_prominence_ci_low",
        ] = origin_ci["paired_mean_positive_rank_ci"][0]
        report.loc[
            report["model"].eq(model_name),
            "paired_mean_positive_rank_vs_prominence_ci_high",
        ] = origin_ci["paired_mean_positive_rank_ci"][1]

        for baseline_name, baseline_col in baseline_cols.items():
            low, high = block_bootstrap_paired_ap(
                val, model_col, baseline_col
            )
            report.loc[
                report["model"].eq(model_name),
                f"paired_ap_diff_vs_{baseline_name}_ci_low",
            ] = low
            report.loc[
                report["model"].eq(model_name),
                f"paired_ap_diff_vs_{baseline_name}_ci_high",
            ] = high

    comparisons = [
        (
            "logistic_vs_baseline_random",
            "emerging_score",
            "baseline_random_score",
        ),
        (
            "logistic_vs_prominence",
            "emerging_score",
            "baseline_historical_prominence_score",
        ),
        (
            "logistic_vs_growth",
            "emerging_score",
            "baseline_historical_growth_momentum_score",
        ),
        (
            "logistic_vs_next_rank",
            "emerging_score",
            "baseline_next_rank_score",
        ),
        (
            "hgb_vs_baseline_random",
            "hgb_emerging_score",
            "baseline_random_score",
        ),
        (
            "hgb_vs_prominence",
            "hgb_emerging_score",
            "baseline_historical_prominence_score",
        ),
        (
            "hgb_vs_growth",
            "hgb_emerging_score",
            "baseline_historical_growth_momentum_score",
        ),
        (
            "hgb_vs_next_rank",
            "hgb_emerging_score",
            "baseline_next_rank_score",
        ),
    ]
    max_abs_adjustment, adjusted_cis = block_bootstrap_max_abs(
        val, comparisons
    )
    hgb_logistic_low, hgb_logistic_high = block_bootstrap_paired_ap(
        val, "hgb_emerging_score", "emerging_score"
    )
    comparison_row = {
        "row_type": "comparison",
        "model": "hgb_minus_logistic",
        "paired_hgb_minus_logistic_ap_ci_low": hgb_logistic_low,
        "paired_hgb_minus_logistic_ap_ci_high": hgb_logistic_high,
        "bootstrap_max_abs_95_threshold": max_abs_adjustment,
    }
    for name, ci in adjusted_cis.items():
        comparison_row[f"{name}_adjusted_ci_low"] = ci[0]
        comparison_row[f"{name}_adjusted_ci_high"] = ci[1]

    sensitivity_rows = []
    val["origin_year"] = val["forecast_origin_utc"].dt.year
    sensitivity_slices = [
        ("all", val),
        ("tie_robust_positive", val.loc[
            val["tie_robust_positive"].fillna(False).eq(True)
            | val["target_emerging"].eq(0)
        ]),
        ("tie_sensitive_positive", val.loc[
            val["tie_robust_positive"].eq(False)
            | val["target_emerging"].eq(0)
        ]),
    ]

    for slice_name, slice_frame in sensitivity_slices:
        if slice_frame.empty:
            continue
        for model_name, score_col in [
            ("logistic_balanced", "emerging_score"),
            ("hist_gradient_boosting", "hgb_emerging_score"),
        ]:
            ap = pooled_average_precision(slice_frame, score_col)
            ap_low, ap_high = block_bootstrap_ap(slice_frame, score_col)
            precision, recall, tp, positives, n_slots = grouped_top3_metrics(
                slice_frame, score_col, k=3
            )
            prevalence_slice = float(
                slice_frame["target_emerging"].mean()
            )
            sensitivity_rows.append({
                "slice": slice_name,
                "model": model_name,
                "n_total": len(slice_frame),
                "n_positive": int(slice_frame["target_emerging"].sum()),
                "prevalence": prevalence_slice,
                "average_precision": ap,
                "ap_ci_low": ap_low,
                "ap_ci_high": ap_high,
                "ap_lift_vs_prevalence": (
                    ap / prevalence_slice if prevalence_slice else np.nan
                ),
                "ap_difference_vs_prevalence": (
                    ap - prevalence_slice
                ),
                "precision_at_3_global": precision,
                "recall_at_3_global": recall,
                "top3_true_positives": tp,
                "top3_slots": n_slots,
            })

    report["row_type"] = "score"
    sensitivity = pd.DataFrame(sensitivity_rows)
    sensitivity["row_type"] = "sensitivity"
    probability_na = write_calibration_report(CALIBRATION_OUTPUT)
    probability_na["row_type"] = "probability_na"
    comparison = pd.DataFrame([comparison_row])

    unified = pd.concat(
        [report, sensitivity, comparison, probability_na],
        ignore_index=True,
        sort=False,
    )
    unified.to_csv(CALIBRATION_OUTPUT, index=False)
    write_run_manifest(
        gate,
        train_rows=int(train.sum()),
        validation_rows=int(validation.sum()),
        test_rows=test_row_count,
    )
    return report, val


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Gate and report emerging-classifier calibration."
    )
    parser.add_argument(
        "--write-na-report",
        action="store_true",
        help="Write the validation calibration report without fitting.",
    )
    parser.add_argument(
        "--run-research",
        action="store_true",
        help="Fit logistic/HGB on TRAIN and evaluate only VALIDATION.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.run_research:
        report, scored_validation = train_and_evaluate()
        print(report.to_string(index=False))
        print(f"wrote={CALIBRATION_OUTPUT}")
        print("probability_status=N/A: calibration not performed")
        print("test_rows_not_used=true")
        return 0

    gate, _ = verify_training_gate()
    if args.write_na_report:
        report = upsert_probability_na()
        print(
            f"probability_status={report.iloc[0]['probability_status']}"
        )
        print(f"training_allowed={gate.training_allowed}")
        print(f"wrote={CALIBRATION_OUTPUT}")
        return 0

    print(json.dumps(gate.__dict__, indent=2))
    print(f"training_allowed={gate.training_allowed}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
