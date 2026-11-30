"""Independent orchestration on an already scoped, embedding-aligned stream."""
import numpy as np
import pandas as pd
from src.narrative.discover_narratives_ver2 import build_weekly_matrices, cluster_weekly_stream, LOCAL_CONFIGS
from src.narrative.narrative_representation_ver2 import RepresentationBuilder
from src.narrative.semantic_scoring_ver2 import generate_candidates, SemanticScorerV2, compute_features
from src.tracking.track_narratives_ver2 import NarrativeTrackerV2

CONFIGS = {"V1": "complete_cosine_0.60", "V2": "penalized_average_full_hybrid_0.35"}


def validate_stream(posts, embeddings, embedding_ids):
    posts = posts.reset_index(drop=True).copy()
    posts["post_id"] = posts["post_id"].astype(str)
    if posts.empty:
        raise ValueError("Expected at least one post")
    if not posts.post_id.is_unique or not np.array_equal(posts.post_id.to_numpy(), np.asarray(embedding_ids).astype(str)):
        raise ValueError("Post IDs must be unique and aligned to embeddings")
    if embeddings.shape != (len(posts), 384) or embeddings.dtype != np.float32 or not np.isfinite(embeddings).all() or not np.allclose(np.linalg.norm(embeddings, axis=1), 1, atol=1e-5):
        raise ValueError("Expected finite unit-normalized float32 embeddings (N,384)")
    for col in ["window_start", "window_end"]:
        posts[col] = pd.to_datetime(posts[col], utc=True)
    w = posts.window_start
    if w.isna().any() or not (w.dt.dayofweek.eq(0) & w.eq(w.dt.normalize())).all() or not posts.window_end.eq(w + pd.Timedelta(days=7)).all():
        raise ValueError("Expected complete UTC Monday weeks")
    if "publish_datetime_utc" in posts:
        t = pd.to_datetime(posts.publish_datetime_utc, utc=True)
        if not ((t >= w) & (t < posts.window_end)).all():
            raise ValueError("Post outside observation window")
    return posts


def local_cluster(posts, embeddings, candidate="V2", semantic_scores=None, cache_dir=None):
    if candidate not in CONFIGS:
        raise ValueError("Expected locked candidate V1 or V2")
    if candidate == "V2":
        if semantic_scores is None:
            if cache_dir is None:
                raise ValueError("Provide verified semantic scores or a GPU cache directory")
            scores = generate_candidates(posts, embeddings)
            semantic_scores = SemanticScorerV2(posts, scores, cache_dir).score()
        # Verify candidate universe and frozen fusion before accepting supplied scores.
        expected = generate_candidates(posts, embeddings)
        keys = ["post_id_a", "post_id_b"]
        def canonical(frame):
            a = frame.post_id_a.astype(str).to_numpy()
            b = frame.post_id_b.astype(str).to_numpy()
            out = frame.copy()
            out["post_id_a"] = np.where(a <= b, a, b)
            out["post_id_b"] = np.where(a <= b, b, a)
            return out.sort_values(keys).reset_index(drop=True)
        a, b = canonical(expected), canonical(semantic_scores)
        if not a[keys].equals(b[keys]) or not np.allclose(a.cosine.to_numpy(float), b.cosine.to_numpy(float), atol=1e-6, rtol=0):
            raise ValueError("Semantic candidate universe mismatch")
        probability_cols = ["sts_ab", "sts_ba"] + [f"{label}_{direction}" for label in ("entailment", "contradiction", "neutral") for direction in ("ab", "ba")]
        values = b[probability_cols].to_numpy(float)
        if not np.isfinite(values).all() or not ((values >= 0) & (values <= 1)).all():
            raise ValueError("Invalid directional semantic scores")
        for direction in ("ab", "ba"):
            cols = [f"{label}_{direction}" for label in ("entailment", "contradiction", "neutral")]
            if not np.allclose(b[cols].sum(axis=1), 1.0, atol=1e-5):
                raise ValueError("Invalid NLI probability sum")
        calculated = compute_features(b)["score_s3_full_hybrid"]
        if not np.allclose(calculated, b["score_s3_full_hybrid"], atol=1e-6, rtol=0):
            raise ValueError("Frozen semantic fusion mismatch")
    else:
        semantic_scores = None
    weekly = build_weekly_matrices(posts, embeddings, semantic_scores)
    return cluster_weekly_stream(posts, weekly, CONFIGS[candidate])


def replay_from_local(posts, embeddings, embedding_ids, local_labels, candidate="V2", stop_before=None):
    posts = validate_stream(posts, embeddings, embedding_ids)
    config = CONFIGS[candidate]
    bank = RepresentationBuilder(posts, embeddings).build_bank(local_labels)
    tracker = NarrativeTrackerV2(posts, embeddings, {config: bank})
    return tracker.replay_integrated(config, "prototype_max", "adaptive", 0.65, stop_before=stop_before)


def build_temporal_assignments_ver2(posts, embeddings, embedding_ids, candidate="V2", semantic_scores=None, cache_dir=None):
    posts = validate_stream(posts, embeddings, embedding_ids)
    local = local_cluster(posts, embeddings, candidate, semantic_scores, cache_dir)
    labels, confirmed, observations, lifecycle, registry = replay_from_local(posts, embeddings, embedding_ids, local, candidate)
    assignments = posts[["post_id", "window_start", "window_end"]].copy()
    assignments["available_at"] = assignments.window_end
    assignments["local_cluster_id"] = local
    assignments["narrative_id"] = labels
    assignments["confirmed_narrative_id"] = confirmed
    assignments["confidence_state"] = np.where(confirmed >= 0, "CONFIRMED", "PROVISIONAL")
    return assignments, observations, lifecycle, registry
