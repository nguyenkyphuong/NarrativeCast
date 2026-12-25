# Confirming a new method after the test set was opened, and data that could serve

Checked on 2026-12-25. "Opened" means the page, abstract or file was read directly. Items seen only in a search result are listed under Gaps, not Findings.

## What is accepted practice for confirmation after a test set was used once?

### Takeaway
A used test set can still describe results, but a method designed after seeing it needs data that did not influence the design. No source I opened gives an official ranking of the options. My ranking: (1) prospective data under a dated, frozen protocol; (2) an untouched period of the same platform, refitted forward in time; (3) another platform, as a test of generality; (4) a reusable-holdout mechanism, which does not suit 75 positives and a test set that was already read directly.

### Cited Findings
- **Single use is the norm.** Hofman et al. (2023) write that the test set "is meant to be used once and only once", and call continued optimisation after test evaluation "over-hyping", a form of leakage. — [arXiv 2311.18807](https://arxiv.org/pdf/2311.18807)
- **Two-step pre-registration.** The same paper proposes one registration before training and one before testing. Its template asks how test data will be built and whether new data will be collected (A.5), and "Have you in any way previously accessed the test data?" (B.3). It says a continuous stream of new data is the ideal. — [arXiv 2311.18807](https://arxiv.org/pdf/2311.18807)
- **Reusable holdout.** Dwork et al. (2015, foundational) show that adaptive reuse can overfit the holdout, and give an algorithm that validates many adaptively chosen hypotheses with guarantees. — [arXiv 1506.02629](https://arxiv.org/abs/1506.02629)
- The holdout is never accessed directly; a separate differentially private algorithm answers queries. The number of uses grows roughly with the square of the number of holdout points. — [Google Research blog](https://research.google/blog/the-reusable-holdout-preserving-validity-in-adaptive-data-analysis/)
- **How bad is reuse in practice?** A meta-analysis of over 100 Kaggle competitions found little evidence of substantial overfitting from test reuse. — [Roelofs et al., NeurIPS 2019](https://papers.nips.cc/paper/9117-a-meta-analysis-of-overfitting-in-machine-learning)
- **New test set, same recipe.** Recht et al. (2019) rebuilt CIFAR-10 and ImageNet test sets by following the original process. Accuracy fell 3-15% and 11-14%, yet gains on the old sets carried over. The authors attribute the drops to slightly harder images, not adaptivity. — [arXiv 1902.10811](https://arxiv.org/abs/1902.10811)
- **Leakage is common.** A survey found errors in 17 fields, affecting 329 papers in the arXiv version. In civil war prediction, papers claiming complex models beat logistic regression failed to reproduce. — [arXiv 2207.07048](https://arxiv.org/abs/2207.07048)
- **Reporting.** TRIPOD+AI (2024, clinical prediction) asks authors to identify differences between development and evaluation data in setting, eligibility, outcome and predictors (item 16), compare predictor and outcome distributions (20c), and state protocol access and registration (18c, 18d). It gives no time-split guidance in the part read. — [PMC11019967](https://pmc.ncbi.nlm.nih.gov/articles/PMC11019967/)
- **Checking prospective results as they arrive.** Choe and Ramdas give confidence sequences for the average score difference between two forecasters. They stay valid at data-dependent stopping times; the main theorems need bounded scores. — [arXiv 2110.00115](https://arxiv.org/abs/2110.00115)
- **LLM forecasters.** Paleka et al. (2025) describe logical leakage, retrieval leakage and unreliable cutoff dates in backtests. They treat a model's release date as a strict upper bound on its knowledge, and suggest a buffer of a few months after a stated cutoff. — [arXiv 2506.00723](https://arxiv.org/pdf/2506.00723)

### Inferences
- **Reusable holdout does not fit here.** It must mediate access from the start, whereas the 2026 scores were read directly. With 75 positives, the protective noise would probably swamp differences of about 0.01 AP. Average precision is also not a simple mean over independent samples, and weekly origins are dependent.
- **The Kaggle result is weak comfort.** It does not cover a small, dependent, rare-event test like ours. It supports calling new 2026 results "exploratory", not confirmatory.
- **2026 can still be used** to explain errors and, once labelled as development data, to train a model that is confirmed elsewhere.
- **Prospective timing.** Project data end on 2026-12-20, so weekly origins from 2026-12-21 are the clean start. The figures below assume the 2026 rate (75 positives in 47 origins, about 1.6 per origin) and scale the S6 paired-AP interval half-width (about 0.012) by the square root of the origin count. They are rough and ignore dependence.

| Weekly origins from 2026-12-21 | Last 28-day outcome known | Expected positives | Approx. 95% half-width for paired AP difference |
|---|---|---|---|
| 4 | 2027-02-08 | 6 | 0.04 |
| 8 | 2027-03-08 | 13 | 0.03 |
| 12 | 2027-04-05 | 19 | 0.024 |
| 26 | 2027-07-12 | 41 | 0.016 |

- A few prospective weeks can demonstrate honesty (dated forecasts, later scored) but cannot establish a 0.01 AP gain. Seven-day outcomes, or a per-narrative count score over all narratives, give more information sooner.
- **Suggested protocol:** freeze code, model weights, thresholds, one primary metric, one comparison and the reading rule; record a hash with an outside timestamp; score once; report every confirmation attempt, including failures.

### Gaps
- I found no source that ranks prospective, cross-platform and earlier-period confirmation for social-media forecasting.
- A BMJ guide appears in search results as classing a time split of one dataset as internal validation. I did not open it, so do not cite it from here.
- Hewamalage et al., "Forecast evaluation for data scientists" (arXiv 2203.10716), looks relevant but was seen only in search results.

## Which untouched public datasets are feasible, and how can each be obtained?

### Takeaway
Hacker News 2019 to November 2022 is the only candidate that is long, dense, openly licensed, already compatible with the pipeline and downloadable within a day (about 4.2 GB). Prospective Hacker News is the cleanest evidence but slow. Reddit is the strongest second platform technically, but its permission status is unresolved.

### Cited Findings

Roles: (i) confirmation set, (ii) extra training data, (iii) leading signal for Hacker News. Role ratings are my judgement.

| Dataset | Period and volume | Access, late 2026 | Licence or terms | Time / author | Size | Free within a day? | (i) | (ii) | (iii) |
|---|---|---|---|---|---|---|---|---|---|
| **Hacker News 2019-2022** | 15.4M items (3.13M, 3.67M, 4.15M, 4.45M per year) [1] | Direct Parquet by month [2] | ODC-By on the mirror; original content keeps its authors' rights [2] | Yes / yes | 4.2 GB [1] | Yes | Good, with caveats | Good | No |
| **Hacker News from 2026-12-21** | About 3.9M items per year at the 2025 rate [1] | Official API, "currently no rate limit" [3] | API repo is MIT [3]; that covers the repo, not clearly the posts | Yes / yes | Small | No, must wait | Best | No | No |
| **Reddit, Arctic Shift torrents** | 2005-06 to 2026-11 [4] | Academic Torrents, monthly [4] | No licence stated on the pages opened [4][5] | Yes / yes [6] | 3.8 TB to 2025-12 [4] | Full dump no; a few subreddits perhaps | Good technically, terms unresolved | Good technically | Worth testing |
| **Reddit, Hugging Face mirror** | Posts to 2026-02; comments only to 2022-07 [7][8] | Direct Parquet [7] | "other" [7] | Yes / yes [7] | 1.3 TB; recent months of posts 5-6 GB each [7][8] | A few months of posts | Weak, no recent comments | Possible | Posts only |
| **Bluesky, tiagozip** | Since 2022-11, 300M+ posts, monthly export [9] | Gated: login, accept terms, share account details [9] | Custom: research allowed, no redistribution, honour removals within 7 days [9] | Yes / yes [9] | 323 GB in total [9] | One month perhaps, only if the user accepts the gate | Moderate | Weak | Worth testing |
| **Bluesky, Indiana University** | 2023-08 to present, updated daily [10] | Request form [10] | Not stated [10] | Not verified | Not stated | No, approval needed | Moderate | Weak | Possible |
| **Mastodon crawl (Zenodo)** | Collected early 2026 to 2026-03-07, "millions" of posts [11] | Open download [12] | No licence in metadata [11][12] | Not verified | 9.85 GB posts [12] | Yes | Poor, too short | Poor | Poor |
| **Mastodon AI posts** | 463,849 rows, 278,481 tagged "aiart" [13] | Direct download [13] | CC BY 4.0 [13] | **No time or author column** in the listed schema [13] | 38 MB [13] | Yes | Unusable | Unusable | Unusable |
| **Lobsters** | Since 2012-07-03; volume not verified [14] | robots.txt disallows all paths for generic agents and signals ai-input=no, ai-train=no [15]. The administrator is happy to run suitable database queries [14] | Content licence not stated [14] | Yes / yes, in JSON | Unknown | Only with permission | Probably too small | Weak | Possible, by request |
| **Stack Exchange** | To 2025-12-31 (archive.org) [16]; to 2026-03-31 (community mirror) [17] | Unofficial community copies [16][17] | LICENSE file present, not read [16] | Expected, not verified | 91.6 GB, all sites [16] | Probably, single sites | Poor for recent years | Possible for older years | Poor |
| **Lemmy (lemmy.world)** | Volume not verified | Public API answered without login [18] | Terms have no explicit scraping or research rule; privacy policy not read [19] | Not verified | No full archive found | Not as a complete history | Poor | Poor | Poor |
| **GitHub events (GH Archive)** | Since 2011-02-12, hourly files [20] | Direct HTTP; 2026-12-20 file present [20] | Not verified | Not verified | One hour was 4.7 MB (direct check) | Some months | Poor, different kind of activity | Weak | Plausible |

Sources: [1] [stats.csv](https://huggingface.co/datasets/open-index/hacker-news/resolve/main/stats.csv); [2] [dataset card](https://huggingface.co/datasets/open-index/hacker-news); [3] [HN API](https://github.com/HackerNews/API); [4] [Arctic Shift links](https://github.com/ArthurHeitmann/arctic_shift/blob/master/download_links.md); [5] [Arctic Shift repo](https://github.com/ArthurHeitmann/arctic_shift); [6] [Arctic Shift API docs](https://github.com/ArthurHeitmann/arctic_shift/blob/master/api/README.md); [7] [open-index/arctic](https://huggingface.co/datasets/open-index/arctic); [8] [its stats.csv](https://huggingface.co/datasets/open-index/arctic/resolve/main/stats.csv); [9] [tiagozip/bluesky](https://huggingface.co/datasets/tiagozip/bluesky); [10] [IU catalogue](https://researchdatacatalog.iu.edu/concern/data_sets/1b894441-3bff-4077-bd3d-4c03eb86676c?locale=en); [11] [HF copy of the crawl](https://huggingface.co/datasets/Zenodo-ML/Mastodon-Parquet-Instance-Crawl-18900311); [12] [Zenodo record](https://zenodo.org/records/18900311); [13] [everyinfra Mastodon](https://huggingface.co/datasets/everyinfra/mastodon-ai-posts-dataset); [14] [Lobsters about](https://lobste.rs/about); [15] [Lobsters robots.txt](https://lobste.rs/robots.txt); [16] [archive.org item](https://archive.org/details/stackexchange_20251231); [17] [2026-03-31 mirror](https://huggingface.co/datasets/flymin/stackexchange_20260331); [18] [lemmy.world API](https://lemmy.world/api/v3/site); [19] [lemmy.world terms](https://legal.lemmy.world/tos); [20] [GH Archive](https://www.gharchive.org/).

Further facts:
- **Mirror freshness.** The Hacker News mirror was last updated on 2026-08-23, so later data must come from the official API. — [dataset card](https://huggingface.co/datasets/open-index/hacker-news)
- **Reddit policy.** In 2024 Reddit said research and non-commercial access would continue, but that large-scale access would be limited to trusted actors who agree to its policies. — [TechCrunch](https://techcrunch.com/2024/05/09/reddit-locks-down-its-public-data-in-new-content-policy-says-use-now-requires-a-contract/)
- **Reddit collection method.** Arctic Shift says its data come from the official API. Since 2023-11, content is fetched again after 36 hours, so stored scores date from about 36 hours after posting. — [file notes](https://github.com/ArthurHeitmann/arctic_shift/blob/master/file_content_explanations.md)
- **Reddit small pulls.** The Arctic Shift API returns up to 100 items per request (up to 1000 with "auto"), has no uptime guarantee, and asks heavy users to use the dumps. — [API docs](https://github.com/ArthurHeitmann/arctic_shift/blob/master/api/README.md)
- **Stack Overflow has collapsed.** Undeleted questions fell from 17,938 in December 2024 to 3,314 in December 2025 and 1,442 in July 2026. — [PPC Land, citing Stack Exchange Data Explorer](https://ppc.land/stack-overflow-drops-to-1-442-questions-in-july-down-99-from-2014-peak/)
- **Stack Exchange poisoning.** Dumps from 2025-06-30 include watermarking or poisoning; the uploader says this does not appear to affect 2025-12-31. — [archive.org item](https://archive.org/details/stackexchange_20251231)
- **GH Archive reliability.** A December 2026 Google post says completeness "has declined sharply" and the current design cannot be sustained. — [Google Open Source Blog](https://opensource.googleblog.com/2026/12/celebrating-15-years-of-gh-archive.html?m=0)
- **GitHub payloads.** Events lost several fields on 2025-10-07, which creates a break in the series. — [GitHub changelog](https://blog.github.com/changelog/2025-08-08-upcoming-changes-to-github-events-api-payloads/)
- **Lead-lag evidence.** For R and Python projects, posts first appear on Twitter and Hacker News, "then move more towards Reddit". — [Fang et al., CHASE 2023](https://par.nsf.gov/servlets/purl/10439400)

### Inferences
- **Reddit as a leading signal is doubtful.** The one relevant study found points the other way: Hacker News tends to come before Reddit. It covers open-source projects, not claims, so a small lag test on training data is needed before any large download.
- **Another platform is a different question.** Success there shows that the procedure generalises; failure does not show that the Hacker News result was false.
- **Posts only are not enough.** Our target counts distinct authors across posts and comments, so the Hugging Face Reddit mirror cannot reproduce it after July 2022.
- **Processing, not download, is the bottleneck for 2019-2022.** Its 15.4M items are close to the project's 2023-2026 volume and need topic filtering, embedding and LLM verification. Time a small sample first.

### Gaps
- **Reddit terms were not read.** reddit.com and redditinc.com could not be fetched and the help page returned 403. Search results mention approval requirements, a July 2026 terms update and API closures; these are unverified. Whether a course project may use third-party dumps is unresolved.
- **Subreddit volumes are unknown.** The Arctic Shift API returned "Technical difficulties" on the day of checking.
- The size of one recent month of the Reddit torrent was not verified.
- Stack Exchange's official terms page could not be fetched. The size breakdown extracted from the archive.org page looked wrong, so only the 91.6 GB total is reported.
- Bluesky's official documentation on historical backfill could not be read (the page came back empty).
- **Lobsters access note.** One Lobsters JSON listing page was fetched in the same command as robots.txt, before the disallow rule had been read. It is the source of the "yes / yes" field entry. No further listing pages were requested. Do not crawl the site; ask the administrator.

## What weaknesses does an earlier period (2019 to 2022) have, given models trained later?

### Takeaway
It is usable as supporting evidence, not as a clean replacement for prospective data. The main problems are that every model in the pipeline may have learned what happened next, that the topic mix was very different before ChatGPT, and that testing on 2019-2022 after training on 2023-2025 reverses time.

### Cited Findings
- **Models cannot reliably ignore what they know.** Three open-weight LLMs, including Qwen3 Instruct, all failed a "fake date" test on macroeconomic forecasts for 2005-2025, which suggests they do not reliably ignore post-cutoff information. The authors call the test a signal, not proof. — [arXiv 2601.07992](https://arxiv.org/html/2601.07992v1)
- **The size of the bias varies.** ChronoBERT and ChronoGPT, trained only on text available at each date, matched a much larger Llama model in stock-return prediction. The authors conclude that lookahead bias is modest there, and specific to model and application. — [arXiv 2502.21206](https://arxiv.org/abs/2502.21206)
- **It can also be measurable.** DatedGPT, twelve 1.3B models with annual cutoffs from 2013 to 2024, found a lookahead premium of 26.4 basis points per standard deviation, significant at the 1% level. — [arXiv 2603.11838](https://arxiv.org/abs/2603.11838)
- **Later training does not always help.** For financial time-series foundation models, vintages trained past the forecast origin generally reduced accuracy in the U.S.-trained setting. — [arXiv 2609.20554](https://arxiv.org/abs/2609.20554)
- **Project example.** The second verifier, phi-4, has a data cutoff of June 2024 and earlier, so all of 2019-2022 lies inside its possible training period. — [model card](https://huggingface.co/microsoft/phi-4)
- **Topic shift.** Approximate Hacker News comment hits per year, from my queries to the public search API on 2026-12-25 — [HN Algolia API](https://hn.algolia.com/api):

| Exact query | 2019 | 2020 | 2021 | 2022 | 2023 | 2025 |
|---|---|---|---|---|---|---|
| "LLM" | 2 | 6 | 6 | 397 | 24,480 | 244,978 |
| "AI" | 14,958 | 16,319 | 18,897 | 74,619 | 114,523 | 308,632 |
| "programming" | 28,356 | 53,180 | 61,863 | 75,360 | 96,104 | 134,207 |

### Inferences
- **Where leakage enters.** Three places: the embedding model, the LLM that words and verifies claims, and the topic filter, which was trained on 2023-2026 labels. Numeric count features are not affected by model knowledge, but they inherit errors from post-to-narrative matching.
- **The bias probably favours semantic features**, because they carry the model's knowledge while the temporal baseline does not. A null result in 2019-2022 would therefore be fairly convincing; a gain would need the checks below.
- **Avoid reversed time.** Do not score 2019-2022 with a model fitted on 2023-2025. Lock the *procedure* (features, hyperparameters, thresholds), refit it on about 2019-2021 and test on 2022. This confirms the recipe, not the fitted coefficients, and respects the project's train-before-test rule.
- **End origins early enough.** The project already holds December 2022 as history. Outcome windows should close by 2022-11-30, before that data and before ChatGPT's release.
- **Usable length.** With 336 days of history needed, the first full origin is about December 2019. A 2022 test then gives roughly 44 origins, similar to the 47 already used, so the interval would be about as wide as before (±0.012 AP if the positive rate is similar, which is untested).
- **Checks to add:** repeat with the older MiniLM embedding already kept as a control; compare gains on narratives with and without named later events; repeat without LLM-derived features; keep the verifier limited to "does this post state this claim?" and never ask it what will happen.
- **It is untouched, not unknown.** The researchers know how 2019-2022 turned out (for example COVID-19 and remote work), so the claim list must come from the frozen pipeline, never by hand.

### Gaps
- I found no study measuring lookahead bias in sentence embeddings used for social-media topic or narrative forecasting. The evidence above is from finance and macroeconomics.
- The number of eligible narratives and positives in 2019-2022 is unknown. Counting them needs a pipeline run; decide the go/no-go rule beforehand and look only at counts, not model scores.
- Search-API hit counts are approximate. The jump in "AI" between 2021 and 2022 was not investigated.
- The keyword counts above are a small look at the 2019-2022 period. They show volume only, not outcomes, but should be declared in any protocol.
