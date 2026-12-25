# Better prediction with rare positives and many short, sparse series

Scope: questions 5 and 6 of `prompts/outbox/s7_deep_research.md`. Researched 2026-12-25.

Reading status used below:
- **[FT]** = full text downloaded; I read the passages and tables cited, not every page.
- **[ABS]** = only the abstract or a landing page was read.
- "My calculation" and "judgement" mark things that no source states.

Project numbers (0.245, 0.216, and so on) come from the prompt file and were not re-checked.

## Ranked modelling choices (synthesis)

### Takeaway
The best-supported step is to train on the count or growth of every item, derive the probability of the label from the predicted distribution, and average that with the existing logistic model. Expect modest gains. No source shows a large gain on sparse items, and none shows one for true growth in a setting like ours.

### Cited Findings
The evidence for each row is cited in the sections below. Expected effects are judgement unless a source is named.

| Rank | Choice | Evidence | Expected effect here | Evidence strength |
|---|---|---|---|---|
| 1 | **Model future author counts for all item-origins** with one pooled model (Poisson, negative binomial or Tweedie; current level as offset). Convert to P(label) and **average with the direct logistic** | [Rauschenberger & Glaab 2023](https://doi.org/10.1080/02664763.2023.2233057) [FT]: combined model significantly beats logistic on a dichotomised outcome | Small to moderate gain in average precision (AP); more likely to show up in calibration and stability | Good on principle, indirect on domain |
| 2 | **Equal-weight average of a few different models** (logistic, mean-reversion formula, pooled count model, TabPFN) | [M5](https://doi.org/10.1016/j.ijforecast.2021.11.013) [FT preprint], [combination review](https://arxiv.org/abs/2205.04216) [FT], [VIEWS 2022](https://doi.org/10.1080/03050629.2022.2029856) [ABS] | About 1-2% error reduction in M5 against the best single entry; mainly a robustness gain | Good |
| 3 | **Make growth its own target**: log ratio of future to *shrunk* current level, measured against the past peak as well as the current value, with the mean-reversion formula as offset | [Klavans 2020](https://arxiv.org/abs/2004.13159) [FT], [Ofer 2023](https://arxiv.org/abs/2305.04133) [FT], [Cheng 2014](https://arxiv.org/abs/1403.4608) [FT] | Cannot be quantified. It fixes what is measured, and it may lower the headline AP | Moderate |
| 4 | **Transfer temporal dynamics from other topics or communities**, shrinking the target model towards the source model | [Shulman 2016](https://arxiv.org/abs/1603.09436) [FT], [angleTL](https://arxiv.org/abs/2210.12759) [FT] | Potentially the largest gain, because it adds real positives, but it costs the most data work | Moderate, not tested on rare growth |
| 5 | **Two-stage state model with simulation** (dormant / active / prominent transitions, then count given state) | [Randahl & Vegelius 2024](https://arxiv.org/abs/2410.12374) [FT] | 7% lower CRPS than the best simple benchmark in conflict data | Moderate, one interim result |
| 6 | **Hawkes parameters as extra features**, not as the forecaster | [Mishra 2016](https://arxiv.org/abs/1608.04862) [FT] | No gain on the "will it double" task; large gain on final size | Weak for our label |
| Low | Zero-shot time-series foundation models | [Utushkin & D'yakonov 2026](https://neurips.cc/virtual/2026/175143) [ABS], [2610.00589](https://arxiv.org/abs/2610.00589) [FT] | Little or none for ranking; matches our Chronos-2 result | Good, negative |
| Low | Swapping the classifier for TabPFN, or resampling the classes | [2605.21742](https://arxiv.org/abs/2605.21742) [FT], [2505.16226](https://arxiv.org/abs/2505.16226) [FT] | None expected for AP; matches our TabPFN result | Moderate |
| Low | Discrete-time hazard on the same information | [Cole & Wu 2009](https://ideas.repec.org/p/pra/mprapa/24688.html) [ABS] | About zero, unless it brings in fresher rows | Moderate, negative |

### Inferences
- **Suggested single experiment (ranks 1 to 3 together).**
  - Fit a pooled negative binomial or Tweedie model on all item-origins, with log of the shrunk current level as offset.
  - Simulate the joint future counts of the whole pool many times.
  - Apply the exact label rule in each draw. This gives P(prominent) and P(growth of at least 1.5 times) from one model.
  - Average the first with the logistic model on the rank or log-odds scale.
- **Why simulation fits this label.** Prominence is relative to the whole pool, so the threshold itself is random. Simulation carries that uncertainty; a per-item count forecast does not.
- **Falsifier.** On rolling training folds, the blend does not beat logistic on AP, or the growth-target model does not beat the mean-reversion formula on growing items, with a block bootstrap over origins.
- **Main leakage risks.** Estimating shrinkage, dispersion or blend weights on data after T; using count windows that have not closed by T; letting source-community data run past T.

### Gaps
- No source reports AP for a setting like ours (about 4% base rate, about 160 positives, weekly narrative counts). All expected effects here are extrapolations.
- With 75 test positives, small AP gains will probably not be distinguishable from zero. I did not run a power analysis on project data.

## Which targets give more statistical power than a rare binary label, and is there evidence for forecasting counts and then deriving top-K by simulation?

### Takeaway
Counts or continuous growth carry much more information than a rare yes/no label, and one direct study finds that using both beats using the binary label alone. Deriving a top-K ranking by simulating counts is a published method, but its measured gains on real data are small and a plain historical average nearly matched it.

### Cited Findings
**Binary versus numerical target**
- Rauschenberger & Glaab combine logistic regression on the binary outcome with linear regression on the underlying number, converted to a probability. The combination gave significantly better predictions than logistic regression on simulated and clinical data — [J. Applied Statistics 2023](https://doi.org/10.1080/02664763.2023.2233057) [FT]
- In that clinical data the gain held for most imputations, and also for area under the ROC and precision-recall curves. Positives were about a third of patients, so it is not a rare-event test — [same](https://doi.org/10.1080/02664763.2023.2233057) [FT]
- The authors credit linear regression with efficiency and logistic with robustness. They say counts could be modelled with a Poisson or negative binomial, but did not test that — [same](https://doi.org/10.1080/02664763.2023.2233057) [FT]

**Counts to top-K by simulation**
- Heuton et al. (ICML 2025) rank sites from samples of a joint count model. They show that ranking by the per-site mean is suboptimal for their metric, the fraction of best possible reach (BPR). Their real tasks use a negative binomial mixed-effects model — [arXiv 2503.05622](https://arxiv.org/abs/2503.05622) [FT]
- Training directly for top-K improved test BPR over maximum likelihood by 0.04 in Cook County and by less than 0.01 in Massachusetts. Their hybrid objective gained up to 0.05 on crane sightings — [same](https://arxiv.org/abs/2503.05622) [FT]
- Simple history was hard to beat. In Cook County a 5-year average scored 0.80, the likelihood-trained model 0.78, the hybrid 0.80 and direct training 0.82. On cranes the figures were 0.38, 0.38, 0.39 and 0.41 — [same, Table C.2](https://arxiv.org/abs/2503.05622) [FT]
- With small validation sets, selecting models on the top-K metric led to overfitting, so the authors selected on likelihood subject to a top-K floor — [same, App. C.2](https://arxiv.org/abs/2503.05622) [FT]

**Two-stage count models**
- An observed Markov model (state transitions, then counts given state, simulated forward) scored CRPS 45.9 on conflict fatalities in 2018-2023. The best simple benchmark scored 49.36 and all-zero 56.84 — [arXiv 2410.12374](https://arxiv.org/abs/2410.12374) [FT; interim evaluation written by the model's authors]
- In the same table several Poisson, negative binomial and Tweedie regressions did far worse than all-zero (CRPS 111 to 142, and some diverged into the millions). A count likelihood alone does not guarantee a good forecast — [same](https://arxiv.org/abs/2410.12374) [FT]

**Discrete-time hazard**
- Shumway argues that single-period models are inconsistent and reports better out-of-sample bankruptcy forecasts from a hazard model that also adds market variables — [J. Business 2001](https://doi.org/10.1086/209665) [ABS]
- Cole & Wu find the hazard advantage on US bank failures comes from more recent information. With the same information, a one-period probit was slightly more accurate — [MPRA 24688](https://ideas.repec.org/p/pra/mprapa/24688.html) [ABS]

**Balanced growth label**
- Cheng et al. ask whether a cascade will reach the median final size, which is equivalent to doubling. This makes the classes balanced by construction; they report accuracy 0.795 and AUC 0.877 — [arXiv 1403.4608](https://arxiv.org/abs/1403.4608) [FT; foundational]

### Inferences
- **Size of the information loss (my calculation, not from a source).** For a normal outcome with a small shift, a binary cut keeps a share φ(c)²/(p(1−p)) of the information. That is 64% at a 50% base rate, 18% at 3.7% and 10% at 1.6%. Our counts are skewed and noisy, so treat this as a direction, not a forecast of AP gain.
- Hazard modelling is mostly a way of adding rows. Our weekly origins already do that, so little extra is expected. It can still tie the 7, 14 and 28 day horizons together consistently.
- A ranking or top-K loss tuned on about 160 positives is risky, given the overfitting Heuton et al. report. Prefer a likelihood objective and use AP only as a check.
- The project's own result (semantic features gained 3.2% Poisson deviance but no AP) fits the pattern that better count forecasts do not automatically give better rankings.

### Gaps
- I found no study comparing binary, count, rank and hazard targets on the same rare-event ranking task.
- I did not search ranking losses in depth, and found no power comparison for them.

## What do pooled models, transfer, combination, count distributions, Hawkes processes, tabular and time-series foundation models add on sparse counts?

### Takeaway
Gains shrink sharply as series get sparser: M5 winners were over 20% better overall but only about 3% better at the most detailed levels. Pooling and simple averaging are safe, in-domain models beat zero-shot foundation models for ranking, and the choice of count distribution matters mainly in the far upper tail.

### Cited Findings
**Pooled (global) models**
- M5: the winner's error was 22.4% below the best benchmark on average. For the top 50 teams the average gain was 40% at the top level but only 3% at levels 10 to 12, the product and product-store levels — [M5 accuracy paper](https://doi.org/10.1016/j.ijforecast.2021.11.013) [FT, [preprint](https://statmodeling.stat.columbia.edu/wp-content/uploads/2021/10/M5_accuracy_competition.pdf)]
- Against Croston's method, the winner gained 77.9% at the top level and 4.5% at product-store level — [same](https://doi.org/10.1016/j.ijforecast.2021.11.013) [FT preprint]
- Damato et al. (2025-2026) compare five local and seven global models on five intermittent datasets. On short monthly series (18 to 72 points) no global model was consistently better than the best local ones. On mean forecasts global models led only on M5 — [arXiv 2601.14031](https://arxiv.org/abs/2601.14031) [FT]
- A simulation study finds that non-linear global models are competitive when series are short and heterogeneous — [arXiv 2012.12485](https://arxiv.org/abs/2012.12485) [ABS]. This is in tension with Damato et al., who attribute the difference partly to how similar and how long the series are.

**Count distributions**
- The best head (negative binomial, hurdle-shifted negative binomial or Tweedie) varied by dataset. The choice mattered mainly at the highest quantiles, where Tweedie often had an edge. On M5 the negative binomial was best on every metric — [arXiv 2601.14031](https://arxiv.org/abs/2601.14031) [FT]
- The M5 winner averaged LightGBM models trained with a Tweedie likelihood — [M5 paper](https://doi.org/10.1016/j.ijforecast.2021.11.013) [FT preprint]

**Forecast combination**
- An equal-weight average of the five best level-specific M5 submissions was about 2% more accurate than the winner overall, and 0.9% at product-store level. The five were chosen after the fact — [M5 paper](https://doi.org/10.1016/j.ijforecast.2021.11.013) [FT preprint]
- A 50-year review reports that equal weights often beat estimated weights, because weight estimation adds error — [arXiv 2205.04216](https://arxiv.org/abs/2205.04216) [FT, searched for this point]
- In a conflict-escalation competition, a simple ensemble beat the average individual model — [Vesco et al. 2022](https://doi.org/10.1080/03050629.2022.2029856) [ABS]

**Transfer from other communities**
- Shulman et al. train popularity classifiers on one site and test on another (Last.fm, Flickr, Goodreads, Twitter). With temporal features only, accuracy stayed within 5% of same-site training — [arXiv 1603.09436](https://arxiv.org/abs/1603.09436) [FT; foundational]
- Non-temporal features did not transfer: accuracy fell substantially, and even the sign of some effects flipped between sites — [same](https://arxiv.org/abs/1603.09436) [FT]
- angleTL shrinks a target model towards source models. In a biobank task (target n = 5,600) the multi-source version raised R² by 109% on average over target-only, against about 64% for the best source model used alone. The authors argue it guards against negative transfer. The outcome was continuous, not rare — [arXiv 2210.12759](https://arxiv.org/abs/2210.12759) [FT]

**Hawkes processes**
- On final size of news cascades, a hybrid of Hawkes parameters and features cut mean relative error after 1 hour to 0.11, against 0.17 for either alone — [arXiv 1608.04862](https://arxiv.org/abs/1608.04862) [FT]
- On "will this cascade double", features alone reached 0.79 and 0.81 accuracy, Hawkes alone 0.66 and 0.70, hybrid 0.79 and 0.82. The authors call the hybrid gain not significant. Cascades had at least 25 retweets and splits were random, not by time — [same](https://arxiv.org/abs/1608.04862) [FT]

**Time-series foundation models**
- Closest match to our problem: daily listens for 2.8M tracks, ranking 20K fresh items. At the top of the ranking, no model beat persistence by more than 0.003 NDCG@100. Outside the previous day's top 100, zero-shot models added 0.015-0.022 and an in-domain boosted model 0.030-0.036 — [NeurIPS 2026 workshop](https://neurips.cc/virtual/2026/175143) [ABS; the full paper was behind a browser check]
- The same study finds zero-shot models better than LightGBM on scaled point error for sparse, mature series (MASE 0.71-0.74 against 0.79) but not on quantile loss. On a sparser video dataset only the in-domain model gave a consistent ranking gain over persistence — [same](https://neurips.cc/virtual/2026/175143) [ABS]
- On simulated intermittent demand, TimesFM-3, Chronos-2 and others behaved much like the empirical distribution of the history. An all-zero forecast had the lowest MASE. The simulated series were independent over time, which favours simple benchmarks — [arXiv 2610.00589](https://arxiv.org/abs/2610.00589) [FT]
- Counter-evidence: on weekly Wikipedia pageviews dated after model release, the best pretrained model had 28% lower MASE than the best classical method. The authors link this to Wikipedia being prominent in the pretraining data — [arXiv 2609.10357](https://arxiv.org/abs/2609.10357) [FT]

**Tabular foundation models**
- For prior-fitted networks such as TabPFN, AUC falls as imbalance grows (0.877 to 0.746 on one dataset with 25 training rows when positives go from 50% to 10%). Moving the decision threshold worked best, helped by good calibration — [arXiv 2605.21742](https://arxiv.org/abs/2605.21742) [FT]
- An open-environment evaluation finds TabPFN v2 suited to small, class-balanced, covariate-shifted tasks, with tree models preferred in general — [arXiv 2505.16226](https://arxiv.org/abs/2505.16226) [ABS]

### Inferences
- Threshold moving cannot change AP, because AP depends only on order. The main published fix for TabPFN under imbalance therefore does not help our metric.
- The listening study suggests where to look for gains: items *below* the current top, where persistence is weak. Report AP separately for near-threshold and far-from-threshold candidates.
- The transfer evidence favours pretraining on **temporal** features from other Hacker News topics or subreddits, and warns against expecting text or social effects to transfer.
- A small regularised pooled model suits our data better than a deep global one. Short series and few positives are the regime where deep global models showed no clear edge.

### Gaps
- I found no study of transfer across subreddits or topics for rare growth prediction. The transfer evidence is either popularity classification into halves or a biomedical continuous outcome.
- I found no independent test of fine-tuned Chronos-2 on sparse counts, and no benchmark of TabPFN against logistic regression on AP with about 160 positives.
- I found no Hawkes evaluation on topic-level streams as sparse as ours.

## What does the literature report for true growth rather than persistence, and how is regression to the mean handled?

### Takeaway
True growth is much harder to predict than level, and small items are the worst case. I found no emerging-topic paper that models regression to the mean explicitly; the better ones handle it indirectly, by measuring growth from the past peak, predicting percent change, or matching items on current level or speed.

### Cited Findings
**Level versus growth**
- Ofer et al. forecast the popularity of 125 life-science topics 5 years ahead. For level, a lag baseline already reaches R² 0.973 and the best model 0.991. For percent change, the lag baseline drops to 0.004, boosted trees reach 0.306, and trees plus text embeddings 0.447 — [arXiv 2305.04133](https://arxiv.org/abs/2305.04133) [FT]
- When whole topics were held out, the embeddings gave no clear benefit. The authors also note survivorship bias, since only topics still active today were included — [same](https://arxiv.org/abs/2305.04133) [FT]

**Exceptional growth**
- Klavans et al. define exceptional growth as over 8% a year for three years, **measured from the peak year, not the forecast year**. This stops a rebound after a dip from counting as growth — [arXiv 2004.13159](https://arxiv.org/abs/2004.13159) [FT]
- In computing, precision was 42.9% and recall 64.5% (172 growing communities out of 3,261). That test covers only communities with at least 20 papers — [same, Table 6](https://arxiv.org/abs/2004.13159) [FT]
- With small communities included, neither of their models reached the accuracy target in any year. They warn that 5 papers growing to 7 already counts as exceptional — [same](https://arxiv.org/abs/2004.13159) [FT]
- They also warn that clusters built with later data leak future information, and treat only forecasts made after the clustering year as actionable — [same](https://arxiv.org/abs/2004.13159) [FT]
- A later neural model from the same line of work says the earlier probit had about 10% precision and claims large gains. It splits by cluster rather than by time — [ETO blog](https://eto.tech/blog/predicting-areas-of-extreme-growth-with-map-of-science/) [page read; its results table was not visible to me]
- An early-warning rule for AI topics, frozen on 2017-2021, predicted a threefold rise by 2023-2025 with 27% precision and 63% recall against a 13.5% base rate (30 positives). False positives were mostly topics growing fast in 2022 that then plateaued — [arXiv 2606.12828](https://arxiv.org/abs/2606.12828) [FT]

**Conflict escalation, a close analogue**
- The VIEWS organisers report that most models in their earlier competition on *changes* in fatalities were beaten by a no-change forecast on common metrics, and that models tend to be surprised by outbreaks in previously peaceful places — [arXiv 2407.11045](https://arxiv.org/abs/2407.11045) [FT]

**Matching instead of modelling**
- Shulman et al. find that popularity prediction is easy mainly because of early speed. Comparing only items with similar speed reduces the role of temporal features and lowers accuracy — [arXiv 1603.09436](https://arxiv.org/abs/1603.09436) [FT]

### Inferences
- **Our growth result is weak but not out of line.** AP 0.045 at a 0.016 base rate is about 2.8 times chance. The AI-topic rule's precision is 2.0 times its base rate. The metrics differ, so this is only a rough comparison.
- **The headline label mixes two tasks**: crossing the threshold from just below, and real growth. Klavans and Ofer both show that scores depend heavily on which one is measured, so report them separately.
- **Practical handling of regression to the mean:**
  1. Replace the raw current count with an empirical-Bayes shrunk level.
  2. Define growth against both that level and the recent peak.
  3. Require a minimum absolute count, so that small-number noise is not labelled growth.
  4. Keep the mean-reversion formula as the mandatory baseline.
  5. Report results within bands of current level.
- A changed growth label must be fixed before looking at any fresh test data. Otherwise it is a choice made on the test set.

### Gaps
- No emerging-topic paper I opened names or estimates regression to the mean. The shrinkage advice above is standard statistics, not a tested result from this literature.
- In arXiv 2606.12828 I found no persistence or recent-growth baseline, so its skill beyond momentum is unknown.
- The final evaluation article for the 2023/24 VIEWS challenge was not found; only interim figures are used here.
