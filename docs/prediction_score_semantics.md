# Emerging prediction score and probability semantics

## Event

The emerging event is candidate-relative: a candidate known at `origin`, not in
the historical Top-3, enters the future Top-3 in `[origin, origin + 7 days)`,
gains at least 0.10 in prominence, and has at least 2 future POSTs.

## Population

The population is restricted to eligible origins with at least 5 historical
POSTs and candidates known at origin. The implementation uses the
rolling-weekly protocol. Future unknown identities are not added to the
candidate table and are not converted into negative labels. A row with an
undefined target or ineligible origin is NA and is removed from both training
and evaluation.

Whether to train on every eligible row or only on rows outside the historical
Top-3 is a frozen-evaluation-plan decision. This repository uses only rows
outside the historical Top-3 for the emerging population: historical Top-3
rows are guaranteed negatives under the event definition and are diagnostic
only. `historical_top3_hit` is never a feature.

## Evaluation plan

- Baseline ranking: random, `historical_prominence`,
  `historical_growth_momentum`, and next rank after the historical Top-3.
- Metrics: AP/PR-AUC relative to prevalence, precision@k and recall@k by origin,
  with ROC-AUC only secondary. Accuracy is not used.
- Split: fit/preprocessing on TRAIN only; select and evaluate in chronological
  VALIDATION only. TEST is not used for selection or calibration.
- Temporal fitting: rolling-origin out-of-fold predictions on TRAIN are the
  feasible calibration source. VALIDATION is used once only.
- Paired comparison and uncertainty: circular moving-block bootstrap, block
  size 4, 2000 samples, 95% CI. Sensitivity includes tie-robust positives,
  tie-sensitive positives, and per-year slices.
- Publication threshold: do not publish probability unless temporally
  separated calibration evidence is adequate, calibration CI is narrow and near
  ideal, O/E is near 1, and Brier skill score is positive. Otherwise
  `emerging_probability` is NA.
- Score threshold: `emerging_score` may exist independently. Lack of probability
  does not imply lack of score.

No immutable commit hash or timestamp proves this plan was committed before
the research fit; the repository was checked only after fitting had already
occurred. Therefore the plan is recorded for transparency, not as
pre-registered confirmatory evidence.

## Calibration report

If probability publication is later authorized, report Brier score, Brier skill
score against prevalence, log loss, O/E, calibration intercept/slope with CI,
and reliability by at most 5 quantile bins with sample and event counts.
No isotonic calibration is used for this sample size.

## Current status

`emerging_probability: N/A`

`emerging_score: development-validation score only`

The label table was built from the verified TRAIN/VALIDATION forecast dataset
and exported to `data/features/emerging_labels_ver1.parquet`. Validation was
scored only after fitting on TRAIN. The population contains 28,779 usable rows
outside the historical Top-3, of which 99 are positive.

In development validation:

- Logistic pooled AP: 0.029171, 95% block-bootstrap CI [0.019243, 0.052709],
  8.48x prevalence.
- HGB pooled AP: 0.032022, 95% block-bootstrap CI [0.020863, 0.060344],
  9.31x prevalence.
- Global Top-3: logistic 4 hits / 153 slots; HGB 7 hits / 153 slots.
  Baseline Top-3 hits are prominence 6, growth momentum 5, next-rank-after-Top-3
  3, and random 1.
- This means Top-3 precision does not show a clear advantage over historical
  prominence, despite the pooled AP advantage.
- The 8 paired pooled-AP differences are positive, and their unadjusted 95%
  block-bootstrap intervals do not cross zero. This does not by itself establish
  multiplicity-adjusted robustness.
- The eight unadjusted intervals are positive for all pooled-AP comparisons,
  but the centered bootstrap max-adjusted threshold is 0.025855. Some adjusted
  intervals cross or approach zero, so the comparisons are not confirmed as
  uniformly robust.
- HGB minus logistic pooled-AP paired CI is [-0.013611, 0.023141], so HGB and
  logistic are not statistically separated.
- Mean AP by origin is 0.090382 for logistic and 0.094511 for HGB.
  The paired mean AP by origin versus prominence is included in the unified CSV.
- Mean rank of positive labels is 65.19 for logistic and 63.18 for HGB.
  Their block-bootstrap CIs are included in the unified CSV.
- The 8 pooled-AP comparisons use centered bootstrap max-\(|\Delta^*-\hat\Delta|\)
  adjustment. The corrected simultaneous threshold and adjusted CI bounds are
  in the `comparison` row; they should be interpreted as exploratory.
- Sensitivity for tie-sensitive positives is not informative: it is a 13-positive
  subset and also inherits small-sample instability.
- Mean AP by origin and mean positive rank have block-bootstrap CIs in the
  unified CSV. Their paired comparisons against prominence are included.
- TEST contains `64,214` rows, but was not used as model input or for
  evaluation. This is "not used", not "not read".

The ND5.1 target-semantics alignment and project-level freeze are not confirmed.
This was a research-only run: `training_allowed=false`. The run manifest is
`reports/results/emerging_classifier_run_manifest.json`.

No probability is published. No isotonic or logistic calibration was performed,
and no temporally separated rolling-origin calibration estimate exists on
TRAIN. Cosine similarity, normalized score and `future_share`/
`target_prominence` remain scores or forecast outputs, never probabilities.

Validation labels informed target definition, so these are development evidence,
not a final generalization estimate. Score, baseline, pairwise comparison,
tie/validation sensitivity and probability-N/A status are consolidated in
`reports/results/calibration_validation.csv`.
VALIDATION contains only 2018, so there is no cross-year validation sensitivity.
