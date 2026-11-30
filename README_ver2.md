# NarrativeCast V2 — production implementation candidate

Source: `production_source_review_ver1.txt`, notebook indices 110, 112, 60, 62, 89.
Locked manifest SHA256: `16785eb4728f2d4f734e240c780d33a2dd58bbe14a5534631553d660cb0b8f06`.

Copy only the included versioned files into the NarrativeCast project root. Existing files must not be overwritten unless identical. No baseline files are included. Run from the project root:

```bash
python -m pytest tests/test_tracking_ver2.py -q
```

## API

`src.tracking.build_assignments_ver2.build_temporal_assignments_ver2(posts, embeddings, embedding_ids, candidate="V2", semantic_scores=None, cache_dir=None)` returns assignments, observations, lifecycle and registry. Input posts must already be scoped, have unique `post_id`, complete UTC Monday `window_start` and `window_end`, and be in the same order as normalized float32 384-dimensional embeddings. For fresh V2 scoring also include `content_clean`. Existing semantic score tables must include pair identities, week, cosine and directional STS/NLI scores; the pipeline validates candidate coverage and frozen fusion. Use only scores of the pinned models and identical preprocessing; external artifact provenance must be verified by caller. New inference requires CUDA FP16; cache is independent of research checkpoints. V1 and cached-score V2 replay can run on CPU. `replay_from_local` can test tracking in isolation using existing local cluster labels.

`tracking_ver2.yaml` records locked settings; modules implement those fixed constants and do not dynamically read YAML. This is intentional for equivalence testing.

No independent semantic labels on VAL/TEST; this package is not yet certified equivalent to the notebook on 7,331 posts. Smoke tests use synthetic data only. Scope loading, embedding loading and forecast handoff are not integrated yet. Lifecycle includes birth and confirmation; observations include continuation/reappearance. GAP calendar expansion is deferred to downstream handoff. No retroactive confirmation. Avoid supplying incomplete weeks.
