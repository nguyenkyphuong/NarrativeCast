# NarrativeCast — Target Definition

## Status

- Task: ND5.3.
- Definition version: emerging_ver1.
- Configuration: D3_K3_D0.1_M2.
- Definition frozen at ND5.3 development level.
- Emerging classifier: CONDITIONAL GO for research.
- ND5.1 target semantics alignment: pending confirmation.
- Project-level freeze (ND5.9): pending.
- Forecasting authorization: false.
- TEST evaluation: not performed.

## 1. Scope

Reddit r/technology, Net Neutrality expanded_v1.
The definition uses the versioned V2 tracking assignments
and availability-aware forecast dataset.

Emerging refers to relative attention emergence among
narrative identities already known at the forecast origin.
It does not refer to semantic novelty, narrative birth,
virality across Reddit or causal influence.

## 2. Existing MVP targets

Future prominence regression and Top-K ranking remain
unchanged.

Prominence equals candidate POST count divided by all
valid in-scope POSTs in the corresponding window.

Future-unknown and provisional POSTs remain in the
denominator. COMMENT is excluded.

## 3. Temporal protocol

UTC Monday boundaries.
History: [origin - 7 days, origin).
Future: [origin, origin + 7 days).

The candidate set is fixed at origin using assignments
available by that origin.

Future identities come from rolling weekly assignments.
The implementation is not equivalent to freezing all
narrative representations at each forecast origin.

Formal alignment with ND5.1 is required before
project-level approval.

## 4. Emerging V1 definition

A known candidate is positive if all conditions hold:

1. Not in historical Top-3.
2. In future Top-3.
3. Future prominence minus historical prominence >= 0.10.
4. Future POST count >= 2.

K = 3.
Delta = 0.10 (ten percentage points).
Minimum future support = 2 POSTs.
Absolute count growth is not required.
Floating-point tolerance = 1e-12.

Ranking is restricted to origin candidates, using
count descending and candidate ID ascending.
Top-K membership requires positive POST count.

An origin is eligible when historical scope POST count
is at least five, following the existing forecast
feature contract.

Defined and eligible rows receive label 0 or 1.
Undefined or ineligible rows receive NA.
Future-unknown identities are outside the candidate
table and must not be converted into negative labels.

## 5. Threshold selection

Selection used TRAIN and VALIDATION only.
Sixty-four configurations were investigated:
K in {1, 3}, delta in {0.01, 0.025, 0.05, 0.10},
minimum support in {1, 2, 3, 5},
with and without absolute count growth.

K=3 aligns with the existing project ranking objective.
Delta=0.10 requires a substantial share increase.
Support=2 excludes single-POST positive events while
retaining more temporal support than support=3.

D3 retains relative prominence semantics.
Requiring absolute growth would remove only three
of the 329 development positives.

Thresholds are empirical project choices, not
universally optimal scientific constants.

## 6. Label support

| Metric | TRAIN | VALIDATION |
|---|---:|---:|
| All candidate rows | 56886 | 29534 |
| Eligible and defined rows | 44959 | 28931 |
| Positive | 230 | 99 |
| Negative | 44729 | 28832 |
| NA | 11927 | 603 |
| Positive origins | 126 | 48 |
| Positive narratives | 70 | 58 |
| Tie-robust positives | 200 | 86 |
| Tie-sensitive positives | 30 | 13 |

The proposed support screen was passed.
It is a practical screening rule, not proof of
statistical sufficiency or model performance.

## 7. Future-unknown accounting

Assignment-level reconciliation passed on 215 usable
TRAIN/VALIDATION origins and 73890 candidate rows.

TRAIN:
- Future POSTs: 5232.
- Future-unknown POSTs: 539 (10.302%).
- Global Top-1 known coverage: 98.780%.
- Global Top-3 slot coverage: 96.137%.

VALIDATION:
- Future POSTs: 1277.
- Future-unknown POSTs: 101 (7.909%).
- Global Top-1 known coverage: 98.039%.
- Global Top-3 slot coverage: 97.351%.

Coverage concerns observed narrative identities under
V2 assignments. It is not prediction accuracy.

## 8. Classifier feasibility and evaluation

Decision: CONDITIONAL GO for separate classifier research.

Positive rates:
TRAIN approximately 0.512%.
VALIDATION approximately 0.342%.

Chronological TRAIN fold evaluation positives:
2015: 53; 2016: 18; 2017: 84.

ND5.6 should compare against simple baselines and report
precision, recall, average precision / PR-AUC and
temporal evaluation support.

Accuracy is not sufficient for this imbalanced task.

Model fitting and learned preprocessing must use TRAIN.
Validation may be used for model selection, thresholds
and calibration according to a declared temporal plan.

Since VALIDATION also informed label selection, it is
development evidence rather than an untouched final
generalization estimate.

If probabilities are reported, assess calibration using
Brier score and reliability diagnostics with adequate
temporally separated evidence.

If calibration is not defensible, report score only
and mark probability output N/A.

If classifier performance is insufficient, report
Emerging Classification N/A with justification.
Preserve the existing prominence and ranking MVP.

No model was trained or authorized by ND5.3.

## 9. Limitations

- Extreme class imbalance.
- Sparse weekly scope volume, particularly in 2016.
- Small future denominators may inflate prominence.
- Stable ID tie-breaking is deterministic but may affect
  labels; 43 of 329 positives are not tie-robust.
- Candidate-relative ranking excludes future-unknown IDs.
- Assignment reconciliation does not establish semantic
  correctness or independent upstream leakage freedom.
- Scope selection was retrospective.
- No independent TEST semantic labels.
- No TEST results used for threshold selection.

## 10. Artifact contract

Label table: data/features/emerging_labels_ver1.parquet.
Label builder: src/datasets/build_emerging_labels_ver1.py.
Tests: tests/test_emerging_labels_ver1.py.
Manifest: data/features/emerging_label_manifest_ver1.json.

Join keys: forecast_origin_utc, candidate_id, split.

Only target_emerging is the Emerging classification
target. NA must remain missing and be excluded from
supervised evaluation.

historical_top3_hit and tie_robust_positive are
diagnostic columns, not newly authorized model features.

The existing feature allowlist remains unchanged.
No future or target-derived diagnostic may enter X.

The label table contains TRAIN/VALIDATION only.
Applying this frozen definition to TEST requires
separate authorized evaluation after project freeze.

## 11. Research evidence

- exploratory_train_ver1_20261203T041805152440Z.json
- sensitivity_train_validation_ver1_20261203T052254044196Z.json
- future_unknown_audit_ver1_20261203T053704089329Z.json
- nd5_3_acceptance_ver1.json

Research reports are stored in reports/results/nd5_3.
