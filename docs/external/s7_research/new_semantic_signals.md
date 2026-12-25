# New semantic signals for forecasting emerging narratives, and LLM use without look-ahead

Scope: questions 3 and 4 of `prompts/outbox/s7_deep_research.md`. Compiled 2026-12-25.

Reading level, marked after each source:
- **[P]** = I had the full PDF text and read the abstract plus the passages and tables found by keyword search. I did not read these papers end to end.
- **[A]** = abstract only.
- **[Card]** = model card, official repository page or live API response.

No paper below was read in full from start to finish. All numbers are the authors' own; I reproduced none of them. Where a search snippet showed an older version of a paper, the number here comes from the version I opened.

## Which untried semantic signals are most promising, ranked?

### Takeaway
No published study I found shows any of these signals improving a rare-event forecast like ours over a strong temporal baseline. The best-supported candidates are external release events, narrative-level co-engagement networks built on normalised claims, and LLM-judged properties used as features. Published gains over reasonable baselines are mostly small (about 2-5% error), so on 75 test positives they would probably not be distinguishable from zero.

### Cited Findings

**Ranked summary** (rank is my judgement; the evidence follows)

| Rank | Signal | Best measured effect | Baseline it beat | Strength for our case | Look-ahead risk |
|---|---|---|---|---|---|
| 1 | External release/news events linked to a narrative | 57-92% of explained traffic spikes matched to events; filtered news cut electricity RMSE 337.1 to 280.4 | No forecasting baseline (traffic); same model without news (electricity) | Indirect, but adds information our series lacks | Low if timestamps come from registries; high with web search |
| 2 | Cross-narrative / co-engagement network on normalised claims | AUC 0.87 vs 0.74-0.80 for the next-best methods at 7 days | Weak temporal baselines (AUC 0.50) | Closest task, but cross-platform | Low |
| 3 | LLM-judged claim properties as tabular features | RMSE -1.6% to -2.8%; Spearman 0.28-0.33 to 0.36-0.39 | Tree regressors on post features | Same design as ours, no history baseline | Medium to high unless model predates the row |
| 4 | LLM forecaster, averaged with a numeric model | MASE 0.645 to 0.619 (about 4%) | TimesFM-2.5 | Real but small | Highest |
| 5 | Fine-tuned encoder trained on counts or residuals | Residual text branch: beats unimodal in 35/36 settings, size varies widely | Unimodal deep backbones | Needs far more rows than our positives | Low with an old or dated encoder |
| 6 | Stance / framing shift, controversy | Early-discussion features add a few accuracy points for controversy | Post text + time | Different target; no direct evidence | Low to medium |
| 7 | Multimodal time-series-and-text foundation model | Text swap changes MSE by under 0.5% | n/a (audit) | Evidence is against it | Medium to high |

**1. External news or release events**
- A prototype that extracts events from online discussion matched 57% to 92% of manually explained traffic spikes across three CDNs. The authors say it is "not a complete forecasting solution". It is recall on selected spikes; I found no false-alarm rate or forecasting baseline — [Langlet et al. 2025, arXiv 2509.20123](https://arxiv.org/abs/2509.20123) [P]
- Adding news helped only after relevance filtering. Electricity RMSE was 337.1 with numbers only, 407.9 with unfiltered news and 280.4 with filtered news; Bitcoin was 4.46, 4.02 and 3.67 — [Wang et al., NeurIPS 2024, arXiv 2409.17515](https://arxiv.org/abs/2409.17515) [P]. A text search of that paper found no discussion of the LLM's training cutoff or leakage.
- Better context matters: replacing Time-MMD's text with newly generated event text cut one LLM's MASE from 0.906 to 0.840 — [TimesX, arXiv 2607.06973](https://arxiv.org/abs/2607.06973) [P]
- Hacker News and AI tooling are linked, but the published direction is HN to GitHub. 138 launches gained on average 121 stars in 24 hours and 289 in a week — [Kraishan 2025, arXiv 2511.04453](https://arxiv.org/abs/2511.04453) [P]. A study of 2,195 HN stories and 1,814 repositories found increases in forks, stars and contributors after posting — [arXiv 2506.12643](https://arxiv.org/abs/2506.12643) [A]
- Timestamped event sources respond without a login (checked today): [Hugging Face model `createdAt`](https://huggingface.co/api/models/Qwen/Qwen3-8B), [PyPI `upload_time`](https://pypi.org/pypi/openai/json) (501 dated `openai` releases since 2020), [GitHub release `published_at`](https://api.github.com/repos/cline/cline/releases?per_page=2), [Wikipedia daily pageviews from 2023](https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/GitHub_Copilot/daily/20230101/20230103) [Card]

**2. Cross-narrative influence and co-engagement networks**
- Closest published task: predict whether a narrative reaches at least 10 posts on another platform within 3, 7 or 14 days (5.7M posts, 2024 US election). AUC at 7 days: discourse network 0.87; with platform-transition features 0.94; platform transitions alone 0.79; fused networks 0.74; text similarity 0.72; Hawkes 0.56; popularity baseline and engagement LSTM 0.50 — [Gerard et al. 2025, arXiv 2510.09464](https://arxiv.org/abs/2510.09464) [P]
- In the same table, normalising posts into claims before building the user network raised 7-day AUC from 0.80 to 0.87 and 3-day AUC from 0.79 to 0.88. This is the clearest measured gain from a semantic step that I found [P, same source]
- Caveats: the temporal baselines are at chance, so the gain over a strong temporal model is unknown. The authors warn that election data may not be typical [P, same source]
- A Hawkes-plus-graph model covers mutual influence across 159 trending topics — [arXiv 2504.15072](https://arxiv.org/abs/2504.15072) [A]. I did not find a clean comparison with a strong temporal baseline in the parts I read.
- Foundational: ECOWEB models keywords as species competing for attention and reports better long-range forecasts than existing methods — [Matsubara et al., WWW 2015](https://www.dm.sanken.osaka-u.ac.jp/~yasushi/publications/ecoweb.pdf) [A]

**3. LLM-judged properties of a claim, used as features**
- BuzzProphet asks an LLM about topic, audience and timing, then feeds the rationales to a regressor (7,532 Weibo hashtags, chronological 80/20 split). With o3-mini, LightGBM RMSE went from 1.058 to 1.028 and Spearman from 0.277 to 0.361; CatBoost from 1.035 to 1.018 and 0.332 to 0.387 — [Xu et al., CIKM 2025, arXiv 2510.08481](https://arxiv.org/abs/2510.08481) [P]
- In the same paper, direct numeric prediction by LLMs was far worse (RMSE 1.60-1.81, Spearman 0.02-0.08), and Llama3-8B rationales gave little or no gain (random forest RMSE got worse, 1.053 to 1.063). Small open models may not be enough [P, same source]
- LLM-proposed categorical features, refined from the tabular model's own ranking errors, added to TF-IDF and embeddings on three datasets — [Barlier & Skrlj 2026, arXiv 2609.21894](https://arxiv.org/abs/2609.21894) [P]. A text search found no temporal split, and the tasks are not forecasts over time.
- Negative for novelty: LLM-judged novelty of research ideas correlated negatively with later real impact (rho = -0.29, p < 0.01, 200 generated ideas) — [HindSight, arXiv 2603.15164](https://arxiv.org/abs/2603.15164) [P]
- LLM prediction of highly cited statistics papers is described as "stable and competitive", but the authors say they do not aim for a strictly forward-looking system, so leakage is not excluded — [arXiv 2601.13627](https://arxiv.org/abs/2601.13627) [P]

**4. LLM forecasters, with or without retrieval**
- On TimesX (about 2.5K samples), a plain average of TimesFM-2.5 and Gemini-2.0-Flash was best (MASE 0.619). TimesFM-2.5 alone scored 0.645, GPT-4o 0.643 and DeepSeek-V3 0.708. Having an LLM revise the numeric forecast was worse than averaging (0.653-0.720) — [arXiv 2607.06973](https://arxiv.org/abs/2607.06973) [P]
- On 400 ForecastBench question-dates, only one of four search-based agents (BLF, Gemini-3.1-Pro) significantly beat an LLM-free crowd-plus-base-rate baseline: +3.4 Brier Index overall, +4.5 on dataset questions. The other three did not differ significantly from it — [Murphy 2026, arXiv 2604.18576](https://arxiv.org/abs/2604.18576) [P]
- In the original ForecastBench study, expert forecasters beat the best LLM (p < 0.001, 200 questions) — [Karger et al., ICLR 2025, arXiv 2409.19839](https://arxiv.org/abs/2409.19839) [A]
- Context is Key: LLM forecasters beat quantitative models when essential context is supplied, and lose that dominance without it. The context is hand-crafted to be necessary — [arXiv 2410.18959](https://arxiv.org/abs/2410.18959) [P]

**5. Fine-tuned text encoders with a count-based or residual objective**
- Hacker News titles: fine-tuned RoBERTa reached test AUC 0.685 for "at least 100 points" on a temporal split. The SBERT+RoBERTa ensemble fell from 0.714 (random split) to 0.693 (temporal), and the best SBERT weight fell from 0.35 to 0.10. Personal blog, not peer reviewed; I saw no author or timing baseline — [Dubach 2026](https://philippdubach.com/posts/social-media-success-prediction-bert-models-for-post-titles/) (page read; not all of it)
- REST-TS trains the text branch only on the residual of the numeric forecast. It beat the numeric-only backbone in 35 of 36 backbone-domain settings — [arXiv 2606.19413](https://arxiv.org/abs/2606.19413) [P]
- Text gains grow with training size across 16 datasets (correlation 0.45 for MAE, 0.32 for MSE), the opposite of "text rescues small data" — [Zhang et al., arXiv 2506.21611](https://arxiv.org/abs/2506.21611) [P]
- For news comment volume, early arrival rate was the best predictor and article content had "surprisingly little influence" — [He et al. 2020, arXiv 2008.06414](https://arxiv.org/abs/2008.06414) [A]

**6. Stance, framing shift and controversy**
- Foundational: on six subreddits, early-discussion features often improved controversy prediction over post text and time. Structure transferred across communities better than content. Random splits, balanced classes — [Hessel & Lee, NAACL 2019, arXiv 1904.07372](https://arxiv.org/abs/1904.07372) [P]. The target is controversy, not growth.

**7. Multimodal time-series-and-text models**
- Swapping the text for empty, constant, shuffled or cross-domain text changed mean MSE by under 0.5% in all three tested models, including AURORA. The gain reported in the literature came from an extra numeric column — [Sridhar et al., ICML 2026 workshop, arXiv 2608.22321](https://arxiv.org/abs/2608.22321) [P]
- Across 16 datasets, unimodal models were best on 6 (MSE) or 7 (MAE); the paired test against unimodal Chronos was not significant (p = 0.789 and 0.247). Text helped when it was unique rather than redundant with the series — [arXiv 2506.21611](https://arxiv.org/abs/2506.21611) [P]

### Inferences
- **Why release events rank first.** Our negative result fits the "redundant text" condition: features built from the same posts repeat what the counts already say. Releases are outside the series. This is reasoning, not a measured result for Hacker News.
- **What would make the event signal semantic.** The claim to test is the link between event and narrative. Compare matched events, all events regardless of match, and randomly re-linked events. If the last two do as well, the gain is from the calendar, not semantics.
- **Causal event lists.** The entity list must be built as of T. A list of tools chosen today leaks which ones became important. Hugging Face `createdAt` can also differ from the announcement date.
- **Network signal.** The paper's network links users, so a gain could count as social rather than semantic. Repeat its ablation (raw posts vs normalised claims) to separate the two. First check that this is not already covered by our social and neighbour-activity features.
- **LLM properties.** Prefer descriptive questions (is it testable, does it name a product, does it call for action, does it refer to a dated event) over "will this grow?". Do not expect novelty to be positive.
- **Expected size.** If gains are like the published 2-5% error reductions, 75 test positives are unlikely to separate them from zero. Evaluate on counts over all narratives and treat AP as secondary.

### Gaps
- No study found that tests release or news events as leading signals for Hacker News narrative growth.
- No study found that tests stance or framing shift against a volume-only baseline with time-ordered evaluation.
- No study found that fine-tunes a text encoder with a Poisson or negative binomial loss for future discussion volume on a temporal split.
- No study found that measures LLM-judged controversy, actionability or link to scheduled events as growth predictors.

## How do recent papers detect or control pre-training look-ahead, and how large is the bias?

### Takeaway
Only two controls remove the problem by design: evaluating after the model's cutoff, and using models trained only on earlier text. Masking, prompting and date-filtered search each leave leakage. Measured size varies from no clear inflation to about a doubling of the signal, so it has to be checked for each task.

### Cited Findings

**Measured size**

| Study | Setting | Measured effect |
|---|---|---|
| [ChronoGPT v3, arXiv 2510.11677](https://arxiv.org/abs/2510.11677) [P] | Llama-3.1-8B and Qwen3-8B vs a dated 8B model, stock returns | Look-ahead is 13% of pre-cutoff Sharpe; one-sided 95% upper bound 46% |
| [DatedGPT, arXiv 2603.11838](https://arxiv.org/abs/2603.11838) [P] | 61,000 headlines, 1.3B models | Extra 26.4 bp per SD (t = 10.65) on top of a clean 28.3 bp |
| [Lookahead Propensity, arXiv 2512.23847](https://arxiv.org/abs/2512.23847) [P] | Llama-3.3-70B, returns and capex | One SD more recall adds about 32% (returns) and 12% (capex) to the LLM effect; vanishes after cutoff |
| [TimesX, arXiv 2607.06973](https://arxiv.org/abs/2607.06973) [P] | 120 search-trend series, split at June 2024 | LLM error rises 12-15% after cutoff; numeric models under 2% |
| [El Lahib et al., arXiv 2602.00758](https://arxiv.org/abs/2602.00758) [A] | Date-filtered web search, gpt-oss-120b | Brier 0.10 with leaky pages vs 0.24 clean; major leakage for 71% (Google) and 81% (DuckDuckGo) of questions |
| [arXiv 2609.20554](https://arxiv.org/abs/2609.20554) [A] | Time-series models by annual vintage | Later vintages usually *reduced* accuracy; higher MSE in 18 of 20 US comparisons |
| [ChronoBERT, arXiv 2502.21206](https://arxiv.org/abs/2502.21206) [P] | News to next-day returns | Dated models match a much larger Llama; bias called "modest" |

**Controls and their limits**
- *Post-cutoff evaluation.* No recall was seen after the cutoff, while instructions to respect a date and masking both failed before it — [Lopez-Lira et al., arXiv 2504.14765](https://arxiv.org/abs/2504.14765) [P]. Stated cutoffs are "more of a guideline than a guarantee"; later post-training data can leak — [Paleka et al., arXiv 2506.00723](https://arxiv.org/abs/2506.00723) [P]
- *Embeddings are not exempt.* Embeddings of prompts with the value left out still predicted inflation and unemployment — [arXiv 2504.14765](https://arxiv.org/abs/2504.14765) [P]
- *Entity masking.* GPT-4o identified the firm, quarter and year of a fully masked earnings call — [arXiv 2504.14765](https://arxiv.org/abs/2504.14765) [P]. Masking also removes real signal: raw text beat anonymised text for credit downgrades, and look-ahead did not explain the gap — [arXiv 2511.15364](https://arxiv.org/abs/2511.15364) [A]. Earlier work found anonymised headlines did better in-sample, which the authors attribute to distraction — [Glasserman & Lin, arXiv 2309.17322](https://arxiv.org/abs/2309.17322) [P]. These two disagree on whether masking helps.
- *Chronologically trained models.* See ChronoGPT, DatedGPT and SciTBERT below. A survey compares both strategies — [arXiv 2612.05165](https://arxiv.org/abs/2612.05165) [A]
- *Recall probe.* Ask the model about the outcome given only entity and date, then test whether recall strengthens the forecast — [arXiv 2512.23847](https://arxiv.org/abs/2512.23847) [P]
- *Simple before/after-cutoff comparison is not enough.* Four flagship models "failed" it on questions they could not have memorised, because models know more about times near their cutoff. The authors ask for a matched clean control — [TMLR 11/2026, arXiv 2608.02985](https://arxiv.org/abs/2608.02985) [A, plus Figure 1 caption]
- *Retrieval.* The retriever itself can carry future associations; TF-IDF or an older embedding model is the suggested safe option — [arXiv 2506.00723](https://arxiv.org/abs/2506.00723) [P]. A four-layer defence still left post-cutoff information in 1.5% of retained results — [arXiv 2604.18576](https://arxiv.org/abs/2604.18576) [P]. Claim-level checking needs both filtered retrieval and supervision — [arXiv 2602.17234](https://arxiv.org/abs/2602.17234) [A]

### Inferences
- **Our main risk is in training rows, not in the test score.** A model with a cutoff before 2026 cannot have seen test outcomes. It may have seen 2023-2025 outcomes, so its features can look too good in training, get too much weight, and then fail on test. That would hurt us rather than flatter us, and could itself produce a false negative.
- **Safest protocol.** Score each row with a model whose cutoff is before that row's origin, and use the same model for train and test. Next best: drop training rows before the cutoff.
- **Cheap audit.** Run the recall probe (narrative text plus date, no history) and compare a dated small model with the main model on the same rows.
- **Retrieval from our own archive avoids web leakage**, because posts carry their own timestamps. The retriever is still a modern embedding model, so repeat with BM25 or MiniLM.
- **The existing pipeline has the same exposure.** `docs/DECISIONS.md` records Qwen3-Embedding-4B for representation and a Qwen3-14B verifier. I found no stated cutoff on the Qwen3-8B or Qwen3-Embedding-0.6B cards; I did not check the 4B and 14B cards.

### Gaps
- All size estimates except TimesX and the search audit come from finance. I found none for social media narratives.

## Which open models have documented training cutoffs suited to 2023 to mid-2025 training and a 2026 test?

### Takeaway
Llama 3.1 or 3.3 (December 2023) is the best practical choice: rows from January 2024 on are after its stated cutoff, and so is all of 2026. For full coverage from 2023, use dated model families, which are small and weaker.

### Cited Findings

| Model | Documented cutoff | Clean training rows (by stated cutoff) | 2026 test clean? |
|---|---|---|---|
| [Llama 3.1](https://raw.githubusercontent.com/meta-llama/llama-models/main/models/llama3_1/MODEL_CARD.md), [Llama 3.3 70B](https://raw.githubusercontent.com/meta-llama/llama-models/main/models/llama3_3/MODEL_CARD.md) [Card] | December 2023 | 01/2024 to 06/2025 | Yes |
| [phi-4](https://huggingface.co/microsoft/phi-4) [Card] | June 2024 and earlier, for public data | 07/2024 to 06/2025 | Yes |
| [gpt-oss-20b / 120b](https://arxiv.org/abs/2508.10925) [P] | June 2024 | 07/2024 to 06/2025 | Yes |
| [Gemma 3](https://ai.google.dev/gemma/docs/core/model_card_3) [Card] | August 2024 | 09/2024 to 06/2025 | Yes |
| [Olmo 3 7B Instruct](https://huggingface.co/allenai/Olmo-3-7B-Instruct), [Olmo 3.1 32B Instruct](https://huggingface.co/allenai/Olmo-3.1-32B-Instruct) [Card]; [paper](https://arxiv.org/abs/2512.13961) [P] | December 2024 (Common Crawl to 31/12/2024) | 01/2025 to 06/2025 | Yes |
| [Gemma 4 31B](https://huggingface.co/google/gemma-4-31B-it) [Card] | January 2025 | 02/2025 to 06/2025 | Yes |
| [ChronoGPT / ChronoGPT-Instruct / ChronoBERT v1](https://huggingface.co/manelalab/chrono-gpt-instruct-v1-20231231) [Card] | One per year, 1999 to 2024 | All, using the vintage before each row | Yes |
| [DatedGPT](https://huggingface.co/datedgpt/datedgpt-2023-base) [Card] | One per year, 2013 to 2024 | All, using the vintage before each row | Yes |
| [SciTBERT](https://arxiv.org/abs/2610.12207) [A]; [2023 weights](https://huggingface.co/gebhart/scitbert-2023) [Card] | One per year, 2013 to 2025 | All, using the vintage before each row | Yes |

- ChronoGPT-Instruct v1 has about 1.55B parameters and a 1,792-token context — [model card](https://huggingface.co/manelalab/chrono-gpt-instruct-v1-20231231) [Card]. DatedGPT has about 1.3B and a 2,048-token context — [model card](https://huggingface.co/datedgpt/datedgpt-2023-base) [Card]
- The December 2026 ChronoGPT paper describes 27 vintages (1999-2025) at 8B with reasoning — [arXiv 2510.11677](https://arxiv.org/abs/2510.11677) [P]. The authors' [Hugging Face account](https://huggingface.co/manelalab) listed only v1 models today (26 vintages each of three families) [Card]
- SciTBERT is trained on papers, patents and educational web text, and has a separate citation-tuned version for embeddings — [arXiv 2610.12207](https://arxiv.org/abs/2610.12207) [A]

### Inferences
- Llama 3.1 8B fits one small GPU, but BuzzProphet saw almost no gain from Llama3-8B rationales. Llama 3.3 70B has the same cutoff and more capacity, at higher cost. A null result with 8B alone would not rule out the signal.
- SciTBERT or ChronoBERT are the natural clean encoders for signal 5 and for checking the current embedding results.

### Gaps
- No cutoff found on the cards I checked for Qwen3-8B, Qwen3-Embedding-0.6B, Qwen3.5-9B, OLMo 2, SmolLM3, ModernBERT or Mistral Small. This was a keyword search of each card, so it is not proof that none is published elsewhere.
- DatedGPT's vintage label is unclear: the paper says cutoffs run to 2024, but a figure caption says the 2024 model uses data "before 2024". Resolve this before use.
- Stated cutoffs are the developers' claims. I tested none of them.

## Which signals are feasible with about 100-200 positives and one or two GPUs?

### Takeaway
Signals that add one to about five pre-specified columns are feasible (events, network proximity, LLM properties, LLM forecast average). Anything that learns text weights from the rare label is not; it must be trained on counts for all narratives or on individual posts.

### Cited Findings
- Text gains were larger with more training data, not less — [arXiv 2506.21611](https://arxiv.org/abs/2506.21611) [P]
- The Hacker News DistilBERT baseline used 90,000 posts and about 20 minutes on a T4 — [Dubach 2026](https://philippdubach.com/posts/social-media-success-prediction-bert-models-for-post-titles/)
- The discourse-network result used a random forest on proximity features — [arXiv 2510.09464](https://arxiv.org/abs/2510.09464) [P]
- Equal-weight averaging needs no fitted parameters and was the best TimesX method — [arXiv 2607.06973](https://arxiv.org/abs/2607.06973) [P]

### Inferences

| Signal | Data needed | Compute | Feasible? | Result that would falsify it |
|---|---|---|---|---|
| Release events | HF, PyPI, GitHub, pageviews; entity list built as of T | CPU, API calls | Yes | Matched events do no better than all events or random links |
| Claim co-engagement network | Existing author hashes and narrative links | CPU | Yes | No gain over temporal + social, or raw-post network equals claim network |
| LLM properties | Narrative text at T plus past posts | One GPU for 8B-14B; more for 70B | Yes, with at most about 5 fixed questions | Same gain when properties are shuffled across narratives |
| LLM forecast average | Same, plus count history in the prompt | As above, several samples per row | Yes, on post-cutoff rows | Average no better than the numeric model alone |
| Encoder on counts/residuals | All posts or all narrative-weeks | One GPU | Only with the pooled target | Shuffled text gives the same deviance |
| Stance / framing shift | Stance label per post | One GPU | Yes, as one or two columns | No gain over volume |
| Multimodal foundation model | Paired series and text | One or two GPUs | Possible, not advised | Text swap changes nothing |

- **Row count.** About 160 training positives at a 4% base rate implies about 4,000 training rows, and 75 test positives about 1,900 test rows. That is roughly 6,000 narrative-origin prompts, small next to the 296,331 phi-4 pairs recorded in `docs/DECISIONS.md` (estimated there at 11-14 GPU hours). Longer prompts will be slower per item; time a small sample first.
- **Text-shuffle control.** Every semantic feature should be re-run with text permuted across narratives within the same origin. The 2608.22321 audit shows that gains can survive this, which means they are not semantic.
- **Suggested order.** (1) events, (2) claim network, (3) LLM properties with Llama 3.1/3.3 on rows from 2024, (4) equal-weight LLM average. Fix features, model and test in writing first. The 2026 test set has already been opened, so any gain on it is exploratory until confirmed on fresh data.

### Gaps
- I found no published power analysis for semantic features at this number of positives.
- No timing was run here for any model on the project's data.
