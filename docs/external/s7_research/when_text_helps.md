# When does text improve forecasting beyond strong temporal baselines?

## Which studies compare text with strong temporal baselines, and how large is the effect?

### Takeaway
With time-ordered evaluation and a strong numeric baseline, the usual result is no gain or a gain of a few percent. The large gains I found come from weak baselines, from a numeric or count signal that travels with the text, from item identity, or from cases with no usable history. I found no study with our exact setup: claim-level narratives, a rare "becomes prominent" label, a tuned temporal baseline and rolling origins.

### Cited Findings

"Read" says what I opened. *Full* = the full text was downloaded and the abstract, design, main tables and relevant sections were read, not every appendix. "n.f." = I did not find it in the parts I read, which does not mean the paper omits it.

**A. Social media, topics and memes**

| Study | Task and data | Split | Temporal baseline and its strength | Effect of text | Uncertainty | Did the gain survive? | Read |
|---|---|---|---|---|---|---|---|
| Dogan et al. 2025/26, [arXiv 2510.05761](https://arxiv.org/abs/2510.05761) | Reddit meme virality; 46,578 memes, 25 subreddits; 4.73% viral | Time-ordered (train 21 Mar-15 May 2025, test 16-31 May) | XGBoost on engagement dynamics: strong | PR-AUC at 120 min: text only 0.11 (BERT 0.13), all content 0.13, network 0.35, **temporal alone 0.54**, everything 0.65 | No CI for these comparisons found | **Not isolated.** No "all minus text" run in the table; the jump from 0.54 to 0.65 mixes network and content | Full |
| Cheng et al. 2014 (foundational), [arXiv 1403.4608](https://arxiv.org/abs/1403.4608) | Will a Facebook photo cascade double? | Split type not checked | Reshare speed features: strong | Temporal features alone are within 0.025 of the full model (accuracy 0.795, AUC 0.877). Caption word-category features: accuracy 0.49-0.52, i.e. chance | n.f. | **No** for text. Content here is image and caption features, not modern embeddings | Full |
| Ofer et al. 2023, [arXiv 2305.04133](https://arxiv.org/abs/2305.04133) | PubMed topic popularity 5 years ahead | Step-forward temporal CV; plus a topic-level split | Lag regression (weak); CatBoost on time and metadata features (fairly strong) | Adding embeddings of the topic *name*: MAE 75.6 to 58.5 (about -23%); R² of % change 0.306 to 0.447 | No CI in the table | **Yes in time, no on unseen topics**: R² falls from 0.86 to 0.748, and the authors report "no clear benefit". They also warn that the encoder was trained on 2018 data | Full PDF text |
| Xu et al., CIKM 2025 (BuzzProphet), [arXiv 2510.08481](https://arxiv.org/abs/2510.08481) | Weibo hashtag views; 7,532 hashtags | Time-ordered 80/20 | **None**: inputs are hashtag text and posting time, with no earlier counts | LLM rationales lower CatBoost RMSE 1.035 to 1.018 (1.64%); the best headline case is 2.83% | Fixed seed 42; no CI in the table | **Untested** against history. It is text against text | Full |
| Somvanshi et al. 2026 (ViralityNet), [arXiv 2605.02358](https://arxiv.org/abs/2605.02358) | Reddit post virality; test 118,331 posts, 9.7% positive | **Random stratified**, stated as deliberate | None (no early engagement) | Wikipedia attention spikes on top of text: PR-AUC +0.005 without year, +0.003 with year. Year alone gives +0.012 | Bootstrap CIs; full and text+year overlap | **Essentially no** for the external signal | Full |
| Sahu et al. 2026 (MMG-Pop), [arXiv 2606.27539](https://arxiv.org/abs/2606.27539) | Final state of Reddit and Bluesky threads | 80/10/10; I found no statement that it is time-ordered | Timing and reply-tree inputs inside one neural model | Removing text raises Like Score error 16.5% but "only mildly" affects structure. Max Width MSE: full 0.713, without text 0.730, without timing 0.864 | 3 seeds, mean and SD | **Depends on target**: text matters for approval, timing for the number of participants | Full |
| Xu et al., CVPR 2025 (SMTPD), [arXiv 2503.04446](https://arxiv.org/abs/2503.04446) | Daily YouTube popularity to day 30 | n.f. | First-day popularity: very strong | Adding first-day popularity cuts MAE from 1.673 to 0.713 for the same multimodal model | n.f. | Shows how strong early counts are. No counts-only row found, so the text increment is unknown | Full |
| Ng et al. 2021, [arXiv 2109.11024](https://arxiv.org/abs/2109.11024) | Daily volume per topic on Twitter and YouTube, 1 week ahead; 18 and 12 topics | Time-ordered; test only 21 days for Venezuela | ARIMA, Hawkes, persistence, and an LSTM on own history (TAP-Endo) | Ensemble with news, conflict and Reddit *volumes* vs own-history LSTM, RMSE: Venezuela Twitter 22,472 vs 24,206 (-7%), YouTube 165.6 vs 171.7 (-4%); **CPEC Twitter 2,950 vs 2,560 (+15%, worse)**, YouTube 116.0 vs 114.1 (worse) | None in Table V | **Mixed**, 2 of 4. The signal is counts of topic-matched items, not semantics | Full |

**B. Events, economics and finance**

| Study | Task and data | Split | Temporal baseline and its strength | Effect of text | Uncertainty | Did the gain survive? | Read |
|---|---|---|---|---|---|---|---|
| Mueller & Rauh, "The Hard Problem" ([working paper PDF](https://bw.bse.eu/wp-content/uploads/2021/03/1244-file.pdf); published version [JEEA, not opened](https://doi.org/10.1093/jeea/jvac025)) | Conflict outbreak; 190 countries, more than 4 million articles | Sequential non-overlapping samples | Random forest on 3 time-since-violence variables: strong | **All cases**: text 0.84, history 0.92, both 0.92. **Hard cases (no fatalities for 10 years)**: text 0.79 [0.72, 0.86], history 0.53 [0.44, 0.63], both 0.79 [0.71, 0.86] | Bootstrap 95% CI | **No overall; yes, large, where history is empty.** In hard cases history is close to chance | Working-paper text, key sections |
| Walterskirchen & Häffner 2025/26 ([OSF preprint](https://osf.io/preprints/osf/4mbzn_v2); published [DOI](https://doi.org/10.1177/07388942261422045), publisher page returned 403) | Conflict fatalities; two news corpora; 5 families of text features | Time-ordered: train to 2019, test on the second half of 2020 (short) | Lagged fatalities, and a structural model: strong (R² 0.8-0.9) | "Simply adding text features... does not significantly improve" performance; differences "marginal". BERT is the best text feature alone (R² near 0.8) but does not improve the baselines | n.f. | **No.** The best standalone text feature mostly re-encodes the trend | Preprint text, key sections |
| Ning & Zhu 2026, [arXiv 2610.32379](https://arxiv.org/abs/2610.32379) | Australian electricity prices; notices (61 days) and news (135 days) | Time-ordered, after the LLM's knowledge cutoff | LightGBM without text; **same model plus document counts**; market benchmarks | News: counts alone -3.03% MAE, LLM embeddings -3.55%; **beyond counts only -0.53%, not significant**. Notices: 0.14-0.52% beyond counts for two of three representations | Daily Diebold-Mariano tests, Holm-adjusted; block bootstrap | **Mostly no.** The price-only LEAR model beats every news-text model (-22.1% vs the no-text model) | Full |
| Yu et al. 2024, "Same Company, Same Signal" [arXiv 2412.18029](https://arxiv.org/abs/2412.18029) | Volatility after earnings calls; 1,800 calls, 90 firms, 20 quarters | Test results by quarter, 2021-2023 | Mean of the same firm's past post-earnings volatility: training-free but strong | Overall MSE: firm's own mean **0.252**; *random* vector per firm 0.265; random vector per call 0.323. Transcript models are not clearly better | No CI found | **No.** Transcript embeddings mostly encode which firm it is | Full |
| Kalamara et al. 2020, [Bank of England WP 865](https://www.bankofengland.co.uk/-/media/boe/files/working-paper/2020/making-text-count-economic-forecasting-using-newspaper-text.pdf) | UK macro variables, 3-9 months ahead, 3 newspapers | Rolling out-of-sample | AR(1), and a factor model: moderate to strong | Significant RMSE gains for some target-model pairs; most of the gain falls in and just after the financial crisis | Diebold-Mariano, with small-sample correction | **Yes, concentrated at turning points.** The table lists only significant pairs, so many comparisons were made | PDF text, key sections |

**C. Multimodal time-series models and their critiques**

| Study | Setting | Split | Effect of text | Uncertainty | Verdict | Read |
|---|---|---|---|---|---|---|
| Zhang et al. 2025, [arXiv 2506.21611](https://arxiv.org/abs/2506.21611) | 16 datasets, 7 domains, strong unimodal models including Chronos | Original splits, otherwise last 20% | Unimodal wins 6 of 16 datasets on MSE and 7 of 16 on MAE | Paired t-test, unimodal vs aligned Chronos: p = 0.789 (MSE), 0.247 (MAE) | **No average gain.** "Strong inverse relationship" between unimodal strength and gain from text | Full |
| Sridhar et al. 2026, "Semantics or Structure?", [arXiv 2608.22321](https://arxiv.org/abs/2608.22321) | 3 models on Time-MMD, 9 domains | Benchmark splits | Empty, constant, shuffled or cross-domain text changes mean MSE by less than 0.5% (largest +0.16%). Reported lifts of 1.9% and 7.5% come from a numeric column shipped with the text | 10,000 bootstrap resamples, 3 seeds, 8 backbones | **Gain vanishes** once that column is controlled | Full |
| Nguyen et al. 2026 (REST-TS), [arXiv 2606.19413](https://arxiv.org/abs/2606.19413) | Same benchmark; text trained only on the numeric model's residual | Benchmark splits | Beats the numeric-only model in 35 of 36 configurations; up to -53.9% MSE (Economy) | No CI found | **Contested.** I did not find a check that removes the numeric column identified above | Full |
| Chung et al., "When Does Text Help?" (UTIF), Dec 2026, [arXiv 2612.33984](https://arxiv.org/abs/2612.33984) | 7 Time-MMD domains | Chronological 70/10/20 | Always using text **raises** normalised MSE by 2.44%. A gate that decides when to use text recovers 91.5% of the loss, ending **+0.21% worse** than numbers only in that ablation | Moving-block bootstrap; the CI for always-text just touches zero | **Not in the controlled ablation**, although the full system ranks first on average | Full |
| Kim et al. 2024, [arXiv 2411.06735](https://arxiv.org/abs/2411.06735) | Weather and medical series with daily text | n.f. | The proposed hybrid "failed to surpass the NLinear baseline" (authors). But simple text embeddings added to NLinear lower weather RMSE by 2.9% at 1 day and 12.3% at 7 days | No CI in the tables | **Mixed.** The weather text contains forecasts, so it carries real future information | Full |
| Xu et al. 2025 (Fidel-TS), [arXiv 2509.24789](https://arxiv.org/abs/2509.24789) | Sensor data with scheduled events and weather text | Built to be leak-free | Removing or randomising text gives "a significant increase in MSE" for their model; random text is about as bad as none | n.f. | **Yes, when the text describes scheduled or future conditions** | Abstract, design and ablation |

**D. Evaluation warnings**
- In cascade prediction, random splits inflate a leading model's score by up to 151.3% (CasFlow on APS) against a fully time-ordered protocol, and the ranking of models changes. In the authors' toy study, several complex models then fall below a simple MLP — [arXiv 2510.25348](https://arxiv.org/abs/2510.25348) (full text; it does not test text features).
- A 2026 protocol paper on emerging research topics names flow (count-based) methods as "the only live channel" among those it tested, and states that it did **not** compare embedding methods, so it is not evidence against text — [arXiv 2610.34245](https://arxiv.org/abs/2610.34245) (abstract and selected sections).

### Inferences
- Our result (28-day average precision 0.245 temporal, 0.238 with social, 0.236 with semantic) matches the pattern in groups B and C. It is not an anomaly that needs a special excuse.
- Our count result has a close published parallel. We found 3.2% from the semantic model against 2.2% from longer plain counts; the electricity study found 3.55% against 3.03%. In both, most of the apparent text gain is activity volume.
- Three controls recur in the credible papers and transfer to us: (1) a count-only reference built from the same matched posts, (2) shuffled or time-shifted text, (3) a random vector per narrative to test whether embeddings only encode identity.
- Realistic effect size against a strong baseline is about 0-3% relative error. With 75 test positives we could not detect that.

### Gaps
- No study found that forecasts claim-level narrative prominence with text against a tuned temporal baseline on Hacker News or Reddit.
- Publication bias probably inflates the positive results; I found no meta-analysis.
- Most 2026 items are preprints. I did not check peer-review status or replicate any number.

## Under what conditions does text help, and which of them exist in our setting?

### Takeaway
The best-supported condition is missing or uninformative history. Turning points and text about scheduled future events come next. Longer horizons and sparse counts have mixed support. Our candidates already have a count history, which is the condition where text helps least, but some may be close to a cold start.

### Cited Findings

| Condition | Evidence for | Evidence against or limits | Strength | In our setting? |
|---|---|---|---|---|
| **No history (cold start, new items)** | RAID: with full history LightGBM ranks best (average rank 2.1) and the text-retrieval model 3.9; with zero history the text model ranks 1.3 — [arXiv 2606.16925](https://arxiv.org/abs/2606.16925). MoTime: retrieval by text beats an average baseline on most of 6 datasets — [arXiv 2505.15072](https://arxiv.org/abs/2505.15072) | MoTime uses 30 random series per dataset and a weak average baseline. Ofer found no embedding gain on unseen topics — [arXiv 2305.04133](https://arxiv.org/abs/2305.04133). RAID calls LLMs prompted directly for volumes prone to "scale hallucination" | Strong | **Excluded by design.** Candidates must already exist |
| **History exists but says nothing** | Conflict hard cases: text 0.79 vs history 0.53; beyond 30 months since the last conflict, text alone beats history — [Mueller & Rauh](https://bw.bse.eu/wp-content/uploads/2021/03/1244-file.pdf). A follow-up reports text relatively better, and able to win at very low recall, for onsets after 60+ months of peace, though worse on average there — [Data & Policy](https://www.cambridge.org/core/product/AADA08BD5FC80EDD01E5CEBA7434F6E0/core-reader) (partly read) | Country level, millions of articles, decades of data | Strong in its domain | **Possibly**, for dormant narratives or ones with 2-4 authors. Not yet measured |
| **Weak numeric model** | Models with higher numeric error gain more from text — [arXiv 2506.21611](https://arxiv.org/abs/2506.21611) | This is a warning, not an opportunity | Strong | **No.** Our baseline is strong |
| **Turning points** | UK macro forecast gains "happen around turning points" — [BoE WP 865](https://www.bankofengland.co.uk/-/media/boe/files/working-paper/2020/making-text-count-economic-forecasting-using-newspaper-text.pdf). Escalation class accuracy: text-only 82% vs best model 71%, but no-escalation 52% vs 87% — [Data & Policy](https://www.cambridge.org/core/product/AADA08BD5FC80EDD01E5CEBA7434F6E0/core-reader) | One crisis drives the UK result. The text-only model may simply raise more alarms | Moderate | **Yes in principle**, but our stricter growth label showed no gain (average precision 0.045 with and without semantics, 33 positives) |
| **Text holds information the series lacks** | Synthetic test: text helps most when it alone reveals a change at the forecast boundary, not when the change is already visible — [arXiv 2506.21611](https://arxiv.org/abs/2506.21611). Aligned event and weather text helps — [arXiv 2509.24789](https://arxiv.org/abs/2509.24789) | Synthetic, or physical systems with known schedules | Moderate to strong | **Mostly absent.** Our features summarise the same posts that produce the counts |
| **Longer horizon** | MoTime: larger gains at longer horizons for 3 datasets. Weather: 2.9% at 1 day to 12.3% at 7 days — [arXiv 2411.06735](https://arxiv.org/abs/2411.06735). UK macro: many significant gains at 9 months | MoTime's Tianchi data shows the opposite | Mixed | **Weak.** Our difference is about 0 at 7, 14 and 28 days |
| **Sparse counts** | MoTime authors: modalities help most "when the signal is weak, whether due to shortness or sparsity" | They say sparsity was not studied systematically | Weak | **Yes**, but no gain seen so far |
| **External news or attention** | Ng et al.: gains in 2 of 4 platform-context pairs. Reddit virality is best predicted in news-driven subreddits — [arXiv 2605.02358](https://arxiv.org/abs/2605.02358) | Increment only +0.003 to +0.005 PR-AUC under a random split; worse than own history in the other 2 pairs | Weak to mixed | **Plausible and untested** by us as an outside source |
| **Cross-community or cross-platform lead-lag** | Ng et al. use Reddit volume as an input for Twitter and YouTube. A lead-lag benchmark exists for arXiv accesses to citations and for GitHub — [arXiv 2511.03877](https://arxiv.org/abs/2511.03877) (partly read) | These are count signals, not text; that benchmark uses random splits | Weak | **Untested.** Needs a second platform |
| **More training data** | Gain from text grows with dataset size — [arXiv 2506.21611](https://arxiv.org/abs/2506.21611) | Correlation over a small set of datasets | Moderate | **No.** About 160 training positives |

### Inferences
- We lack most of the favourable conditions: candidates have history, the baseline is strong, positives are few, and the text adds no outside information. That is a sourced explanation for the negative result.
- The most defensible follow-up is a stratified comparison by history length, time since last activity and author count. It mirrors the conflict result. Our test set is already open, so on test it would be exploratory only; training-period origins are the place to form the hypothesis.
- To give text a fair chance, change the *information*, not the encoder: outside news, scheduled events, or a task that includes newborn narratives. A stronger embedding of the same posts is the least promising route.
- For a cold-start task, the baseline must include a base rate for new narratives and early author counts. Beating a global average would not be convincing.

### Gaps
- I did not measure how many of our candidates have short or dormant history. This decides whether the "uninformative history" row applies.
- No direct evidence found on cross-community *semantic* lead-lag for narratives with a strong count baseline.

## Does the value of text shrink as history grows, and has it been measured?

### Takeaway
Yes, in several studies that measured it directly, but it is not universal. Two multimodal benchmarks varied history length and found little or no general effect. The better predictor seems to be how *informative* the history is, not how long it is.

### Cited Findings
**Direct measurements that support shrinking**
- Conflict: as onsets close to a previous conflict are excluded (0 to 120 months), the history model's AUC "drops most dramatically" while text falls slowly; the lines cross at about 30 months — [Mueller & Rauh, Fig. 4](https://bw.bse.eu/wp-content/uploads/2021/03/1244-file.pdf).
- Reddit memes: from 30 to 420 minutes of observation, the text share of SHAP importance falls from about 11% to 8% (Spearman -0.95, p = 0.0003, 8 windows) and the temporal share rises from about 18% to 58% — [arXiv 2510.05761](https://arxiv.org/abs/2510.05761). This is importance, not the accuracy lost by removing text.
- Facebook cascades: "the actual content being reshared gets less important with increasing k" (reshares observed); almost all content features tend to zero — [arXiv 1403.4608](https://arxiv.org/abs/1403.4608). This is feature correlation, on image and caption features.
- Items with full history vs none: the same text-based model moves from average rank 3.9 to 1.3 — [arXiv 2606.16925](https://arxiv.org/abs/2606.16925). Two end points only, and the competitors differ in what they can use at zero history.

**Direct measurements that do not support it**
- MoTime set out to test this hypothesis and reports that it "holds only in specific datasets, rather than universally"; MovieLens is the exception that supports it. The authors note that short series had less weight in training — [arXiv 2505.15072](https://arxiv.org/abs/2505.15072).
- Cutting context to 50% and 25% on five datasets showed "only slight correlation" between context length and gain from text — [arXiv 2506.21611](https://arxiv.org/abs/2506.21611).

**Related, on popularity rather than history**
- For predicting which passages readers highlight, the text model's edge over a position baseline (+0.044 average precision, 95% CI 0.030 to 0.058) shrinks on the most popular documents because the baseline improves there — [arXiv 2606.11654](https://arxiv.org/abs/2606.11654).

### Inferences
- The two groups are compatible. The supporting studies move from almost no information to a lot; the non-supporting ones shorten series that still carry signal.
- For us, "age of the narrative" is probably a poorer stratifier than "how well the temporal model does on this kind of narrative".
- The report can say "the value of text tends to fall as history becomes informative". It should not say this is a general law.

### Gaps
- No study found that plots the text increment in average precision against history length with confidence intervals, for topics or narratives. A clean version on our data would be a small original contribution, if power allows.
- The meme and cascade studies give importance measures, not ablation curves.
