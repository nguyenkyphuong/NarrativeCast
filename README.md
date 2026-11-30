# NarrativeCast

Predicting Emerging Narratives in Social Media Using Temporal Semantic Representations

## Project Status

Research project in development.

## Goal

NarrativeCast aims to investigate whether temporal semantic representations of social-media discussions can help predict which narrative will become dominant in a future time window.

## Current Phase

Dataset research and inspection.

## Current status — ND4 completed

Narrative Tracking V2 is implemented and validated.

- 7,331 Reddit posts
- 630 global narratives
- 2,857 local clusters
- 150,634 forecasting records
- 361 forecast origins
- 11 historical features
- Production equivalence and forecasting causality audits passed

### Forecasting handoff

Use:
- `data/features/forecast_dataset_ver2.parquet`
- `data/features/forecast_feature_contract_ver2.json`
- `data/features/forecast_dataset_manifest_ver2.json`

Only use features listed in the feature contract.
Fit models and preprocessing on TRAIN only.
Use validation for model selection and reserve TEST for final evaluation.

ND5 is the next phase. Model training authorization
remains pending team approval.

See `README_ver2.md` for the V2 tracking implementation.
