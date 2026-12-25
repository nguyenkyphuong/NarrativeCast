# Deep research: when do semantic (text) representations improve forecasting of emerging narratives?

Please research broadly (papers from 2023 to 2026 first; older only if foundational). Give a DOI, arXiv id or URL for every claim, separate what a paper measured from what it speculates, and say so when evidence is missing. Do not invent references.

## Our setting
- Hacker News posts and comments, several years, weekly forecast origins. A narrative is a claim-like statement tracked over time; each post is matched to narratives with embeddings plus an LLM verifier.
- At origin T, candidates are narratives that already exist but are not prominent. Target: does the narrative become prominent (by number of distinct authors, relative to the whole pool) within 7, 14 or 28 days? Base rate about 4%. About 160 positives in training, 75 in test, 47 weekly test origins.
- Test average precision at 28 days: logistic on temporal features 0.245; plus social features 0.238; plus semantic features 0.236; TabPFN 0.227; mean-reversion formula 0.216; current level 0.157; Chronos-2 0.112.
- Semantic features tried: soft counts by embedding similarity, near-miss posts, back-projection of a narrative over 336 days of history, activity of neighbouring narratives, embedding geometry (drift, dispersion). 35 feature sets were tried on training data; none reliably beat temporal + social. For future author counts (Poisson deviance) the semantic model gained 3.2%, but plain counts over a longer history gained 2.2%, and the difference is not distinguishable from zero.
- With a stricter label (at least 1.5 times expected growth) average precision falls to 0.045, base rate 0.016.

## Questions
1. Which published studies compare text or semantic features against strong temporal baselines for popularity, trend, topic, meme, narrative or event forecasting, with time-ordered evaluation? For each: task, data size, baseline, effect size, uncertainty, and whether the gain survived strong baselines. Include negative results.
2. Under what conditions does text help: cold start or short history, new items, longer horizons, turning points, sparse counts, cross-community or cross-platform lead-lag, external news or events? Give evidence for each.
3. Which semantic signals are most promising here and have not been tried: LLM forecasters with retrieval, LLM-judged properties of a claim (novelty, controversy, actionability, link to scheduled events), stance or framing shift, external news as a leading signal, cross-narrative influence graphs, fine-tuned text encoders with a count-based objective, multimodal time-series-and-text foundation models?
4. LLM forecasters risk having seen the future in pre-training. How do recent papers control for this?
5. Which formulations give more statistical power than a rare binary label: count or growth forecasting over all items, ranking losses, hierarchical or pooled models, discrete-time hazard, pretraining on many auxiliary topics or subreddits?
6. How should prediction itself be improved with few positives: transfer from other communities, combining forecasts, zero-inflated or negative binomial models, Hawkes processes, tabular foundation models?
7. After a test set has been opened once, what are accepted ways to confirm a new method: fresh prospective data, another platform, an earlier untouched period?

## Output
A ranked shortlist of at most 6 experiments. For each: hypothesis, why it could work given our negative result, data and compute needed, expected effect size with source, the main leakage risk, and the result that would falsify it. End with a table of all references with links.
