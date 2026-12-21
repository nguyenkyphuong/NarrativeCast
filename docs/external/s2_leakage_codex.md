## Verdict

**Two confirmed temporal leakage paths.** The topic model’s chronological split is sound for forecast months, but upstream cleaning can introduce future information before training or scoring.

### Findings

| Severity | File:line | Finding and concrete fix |
|---|---|---|
| **LEAK** | `clean.py:61–63,104–108`, `candidates.py:79–88,117–126` | `find_roots()` removes forward parent links only in its local array. The original `parent` survives in cleaned output. Consequently, candidate selection and topic scoring can read a later post as parent, including across weekly origins within a month. **Fix:** persist sanitized parents, setting `parent >= id` to zero. Enforce temporal ordering on context joins too. |
| **LEAK** | `clean.py:76–85,95–100` | Centered rolling median uses up to **10 subsequent records**. Future records can change a repaired timestamp and move a post across an origin. **Fix:** use a causal estimator based exclusively on preceding IDs, or quarantine anomalous timestamps. Add prefix-invariance tests. |
| **BUG** | `clean.py:95–108`, `dataset.py:33` | IDs are deduplicated for root computation, but original files are independently emitted. Cross-file duplicate IDs can multiply context joins and vocabulary counts. Final `unique("id")` can arbitrarily select conflicting versions. **Fix:** canonicalize globally before cleaning, assert unique IDs and reject conflicting copies. |
| **BUG** | `topic.py:145–153,241–242` | Cached models are reused solely because `held.csv` exists. Scores are reused solely because IDs match. Changes to labels, timestamps, context, calibration or hyperparameters can silently preserve obsolete results, potentially including previously leaked scores. **Fix:** fingerprint dependencies and invalidate affected models, subsequent checkpoints and scores. |
| **BUG** | `topic.py:199–215` | Threshold selection evaluates individual sorted rows rather than complete probability ties. Applying `p >= threshold` can therefore yield lower precision than selected. AP is also tie-order dependent. **Fix:** evaluate cumulative metrics only at the last member of each distinct score group. |
| **BUG** | `topic_eval.py:65–69,99–104` | Sampling excludes training-label IDs, while recall extrapolation uses counts including them. Additionally, the report trusts historical `kept` values without checking current scores. **Fix:** use the identical eligible population for sampling and weighting, and validate committed sample membership against current predictions. |
| **MINOR** | `candidates.py:49–56,107–131`, `docs/02_data.md:15,44` | The expansion statistic measures co-occurrence with seed AI terms, not candidate membership as documented. December 2022 also contributes vocabulary counts despite being described as context-only. Monthly counts below five are discarded before aggregation. **Fix:** align implementation and documentation, specifying the actual denominator and historical window. |
| **MINOR** | `topic.py:167–181`, `docs/02_data.md:49–55` | Held labels fit Platt calibration and select the initial threshold, then measure performance on those same labels. This can inflate reported quality. **Fix:** describe these as calibration-set diagnostics and reserve independent evaluation for G1. |

### Quantifying the centered-window leak

`clean.py:82` uses a 21-record window containing ten preceding records, the current record and ten subsequent records.

- Up to **10 records immediately preceding each chronological cutoff** can have different median estimates when future records are removed, assuming ID order follows creation order.
- The 600-second tolerance controls whether correction occurs. It does **not** bound lookahead or timestamp displacement.
- Synthetic example with timestamps `0,10,…,90,90000,110,…,200`. The anomalous record is repaired to **50** using the prefix and **110** using the complete window. At origin `T=100`, its inclusion changes.

The documentation reports 90 repaired posts and 3,561 moved comments (`docs/02_data.md:32–33`). Actual affected forecast counts cannot be established from code alone.

### Areas with no direct leakage found

| Area | Assessment |
|---|---|
| Vocabulary expansion — `candidates.py:107–131` | **No direct leak.** Current-month counts enter history only after candidate selection. Valid ancestor links never traverse replies. The unsanitized parent issue remains. |
| Root traversal — `clean.py:51–73` | **No forward-ID traversal.** Every retained edge points to a smaller ID. Timestamp ordering is not independently verified. |
| Training and calibration — `topic.py:116–186` | **No direct future-label leak.** Both training and held samples require `t < start`. Checkpoints advance chronologically. |
| Scoring — `topic.py:218–253` | **No direct leak from April 2023 onward.** January–March 2023 use the April model, so those warm-up months are retrospectively scored. This is acceptable only because forecast origins begin afterward. |
| Deduplication — `dataset.py:14–23` | **No direct leak.** Sorting by `(t,id)` and retaining the first occurrence is causal, assuming correct timestamps and canonical IDs. |
| Quality and evaluation — `quality.py:77–159`, `topic_eval.py:24–35` | **No explicit test-driven selection found.** Quality reports full-period aggregates but does not feed them into filtering. Evaluation sampling excludes July 2025 onward. |

**Common probability threshold:** `topic.py:157–173` selects it once using weighted held labels from January–March 2023, with `root % 4 == 0`, after fitting both calibration stages. The target is 0.90. Documentation reports 0.764. Subsequent periods reuse that limit.

**Test-boundary caveat:** `configs/default.yaml:20,47` permits the January 2026 model to learn from July–December 2025 labels if present. This is causal under rolling-origin evaluation, but violates a frozen July 2025 holdout. If July 2025 is strictly locked, cap all training and calibration labels at `dev_end_epoch`.

**Recommended regression tests:** extend `tests/test_data.py:93–117,159–174` with a moved-parent example, timestamp-repair prefix invariance, and an end-to-end synthetic comparison of outputs before `T` with and without future posts and labels. Existing tests do not establish those guarantees.

Static review only. I read only the requested files, accessed nothing under `data/`, and made no changes.