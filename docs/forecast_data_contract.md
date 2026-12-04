# NarrativeCast — Forecast Data Contract & Gate Decision Record

**Status:** PENDING GROUP APPROVAL (Gate = `FALSE` — No model training permitted until approved)  
**Owner:** Trung (Coordinated with Phương on target definition)  
**Transition From:** ND4.6 / ND4.8 (Narrative Tracking & Manifest V2)  
**Date:** 2026-12-05  

---

## 1. Executive Summary & Purpose
This document formalizes the **Forecasting Data Contract** and **Modeling Protocol** for NarrativeCast before any training runs are executed. It resolves structural anomalies identified during narrative tracking (`manifest V2`), establishes an unbiased target definition (`rolling-weekly target`), locks the feature MVP and ranking horizon $K$, and enforces strict anti-leakage boundaries across `TRAIN`, `VAL`, and `TEST` splits.

---

## 2. Manifest V2 Audit & Eligibility Verification

Based on the narrative tracking audit (`tracking_review.csv` and `baseline_feasibility_report.md`), the following data integrity checks govern eligible forecasting origins ($t$):

* **Manifest Version:** `Manifest V2` (dynamic narrative state tracking across weekly windows $W_t$).
* **Support & Positive Cases:**
  * Minimum active narrative support per eligible origin: $\ge 5$ active narratives with $\ge 3$ posts/week to avoid degenerate zero-variance ranking windows.
  * Positive cases ($y_{i,t} = 1$): Defined strictly as narratives achieving top-$K$ dominance in the target window $W_{t+1}$ while satisfying minimum growth/volume thresholds.
* **Ties Handling:**
  * Boundary ties at rank $K$ (e.g., identical post volume/engagement score at rank $K$ and $K+1$) are resolved deterministically using secondary tie-breakers: `(1) unique_authors DESC`, `(2) total_engagement DESC`, `(3) narrative_id ASC`.
  * Windows where $> 20\%$ of candidate narratives are tied at zero activity are flagged as low-signal and excluded from evaluation.
* **Future-Unknown & Leakage Prevention:**
  * Any narrative emerging *de novo* in $W_{t+1}$ with zero historical footprint in $W_{\le t}$ (`future-unknown`) is excluded from the candidate ranking pool at origin $t$ (cannot be predicted from historical features without oracle leakage).
  * All text embeddings, cluster centroids, and normalization statistics must be computed strictly using data $\le t$.
* **TEST Split Eligibility Confirmation:**
  * **Verified Eligible TEST Origins:** **23 TEST origins** pass all eligibility criteria (sufficient active narrative support, non-degenerate target distribution, and complete feature availability).
  * **Strict Non-Peeking Rule:** The `TEST` split (23 origins) is strictly locked. **No target modifications, hyperparameter tuning, or model selection decisions may use `TEST` results.**

---

## 3. Target Definition Agreement: Rolling-Weekly Target

To eliminate selection bias and survivorship artifacts inherent to a static `frozen registry`, the team agrees on the following target formulation:

* **Adopted Target:** **Rolling-Weekly Target (`rolling_weekly_top_k`)** computed dynamically per origin $t$ over the lookahead horizon $h = 1$ week ($W_{t+1}$).
* **Rationale:**
  * A `frozen registry` leaks future narrative existence into early windows and penalizes emergent narratives formed mid-timeline.
  * Designing and validating the rolling-weekly target strictly on `TRAIN` and `VAL` preserves temporal causality and mirrors real-world deployment.
* **Target Formulation:**
  * For each eligible narrative $i$ active at origin $t$, compute its realized dominance score $S_{i, t+1}$ in window $W_{t+1}$ (based on normalized discussion volume and unique author participation).
  * Binary label: $y_{i, t+1} = \mathbb{I}[\text{rank}(S_{i, t+1}) \le K]$.

---

## 4. Locked Protocol Parameters ($K$, Feature MVP & Training Rules)

| Parameter / Component | Locked Specification | Notes & Constraints |
| :--- | :--- | :--- |
| **Forecasting Horizon ($h$)** | `1 week` ($W_t \rightarrow W_{t+1}$) | Single-step weekly lookahead |
| **Ranking Cutoff ($K$)** | `K = 3` (Primary) / `K = 5` (Secondary diagnostic) | Evaluated via `NDCG@K`, `Precision@K`, `MAP@K` |
| **History Lookback Window** | `L = 4 weeks` ($W_{t-3}, \dots, W_t$) | Captures short-term momentum and velocity |
| **Feature MVP (Baseline Set)** | 1. **Temporal Volume & Velocity:** post count, $\Delta$ volume (1w, 2w), acceleration<br>2. **Author Dynamics:** unique authors, author growth rate, concentration<br>3. **Semantic Trajectory:** centroid drift ($\cos$), intra-cluster dispersion, embedding norm<br>4. **Cross-Platform / Domain Context:** platform share, survival age (weeks) | Strictly computed from $W_{\le t}$; no post-hoc features |
| **Split Protocol** | Chronological split (`TRAIN` / `VAL` / `TEST`) | `TEST` = 23 eligible origins (locked) |
| **Training Permission Gate** | **`FALSE` (Locked)** | Training scripts must assert `gate.approved == True` before execution |

---

## 5. Gate Decision Record (GO / NO-GO Checklist)

* [x] **Data Audit:** `Manifest V2` verified; support, positive cases, ties, and future-unknown rules specified.
* [x] **TEST Set Verification:** Confirmed **23 eligible TEST origins**; zero-peeking policy enforced.
* [x] **Target Alignment:** `rolling-weekly target` selected over `frozen registry` (designed on `TRAIN`/`VAL`).
* [x] **Protocol Lock:** $K$, Feature MVP, and evaluation metrics (`NDCG@K`, `MAP@K`) documented.
* [ ] **Group Sign-Off (GO/NO-GO):** Pending review and approval from team members (Trung, Phương, and project leads).

> **Decision Rule:** Until all team members approve this contract in the group review, `configs/forecast.yaml` remains in draft state with `training_gate: false`. **Do not launch model training while `training_gate` is `false`.**
