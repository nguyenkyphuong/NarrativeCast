"""Frozen local clustering: extracted from notebook cell index 112."""
import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import linkage, fcluster
from scipy.spatial.distance import squareform

UNKNOWN_DISTANCE = 2.0
LOCAL_CONFIGS = {
    "complete_cosine_0.60": {
        "similarity": "cosine",
        "linkage": "complete",
        "threshold": 0.60
    },
    "penalized_average_full_hybrid_0.35": {
        "similarity": "full_hybrid",
        "linkage": "average",
        "threshold": 0.35
    }
}

def similarity_to_distance(matrix):

    distances = np.where(
        np.isfinite(matrix),
        1.0 - matrix,
        UNKNOWN_DISTANCE
    )

    distances = (
        distances + distances.T
    ) / 2

    np.fill_diagonal(distances, 0.0)

    return np.clip(
        distances,
        0.0,
        UNKNOWN_DISTANCE
    )

def build_tree(matrix, method):

    if len(matrix) <= 1:
        return None

    distance = similarity_to_distance(matrix)

    return linkage(
        squareform(distance, checks=True),
        method=method
    )

def cut_tree(tree, n, threshold):

    if n == 1:
        return np.zeros(1, dtype=int)

    labels = fcluster(
        tree,
        t=1.0 - threshold,
        criterion="distance"
    )

    return np.unique(
        labels,
        return_inverse=True
    )[1]

def build_weekly_matrices(
    posts,
    embeddings,
    semantic_scores=None
):

    posts = posts.reset_index(drop=True).copy()

    posts["post_id"] = (
        posts["post_id"].astype(str)
    )

    assert posts["post_id"].is_unique

    assert embeddings.shape == (
        len(posts), 384
    )

    assert np.isfinite(embeddings).all()

    post_index = {
        pid: i
        for i, pid in enumerate(posts["post_id"])
    }

    weekly = {}

    for week, indices in posts.groupby(
        "window_start",
        sort=True
    ).groups.items():

        indices = np.asarray(
            indices, dtype=int
        )

        indices = indices[
            np.argsort(
                posts.iloc[indices]["post_id"]
                .to_numpy(),
                kind="stable"
            )
        ]

        n = len(indices)

        vectors = embeddings[indices]

        cosine = np.clip(
            vectors @ vectors.T,
            -1.0,
            1.0
        ).astype(np.float64)

        cosine = (cosine + cosine.T) / 2

        np.fill_diagonal(cosine, 1.0)

        hybrid = np.full(
            (n, n),
            np.nan,
            dtype=np.float64
        )

        np.fill_diagonal(hybrid, 1.0)

        weekly[week] = {
            "indices": indices,

            "local_position": {
                int(global_idx): local_idx
                for local_idx, global_idx
                in enumerate(indices)
            },

            "matrices": {
                "cosine": cosine,
                "full_hybrid": hybrid
            }
        }

    if semantic_scores is not None:

        scores = semantic_scores.copy()

        for side in ["a", "b"]:

            scores[f"pos_{side}"] = (
                scores[f"post_id_{side}"]
                .astype(str)
                .map(post_index)
            )

        assert scores[
            ["pos_a", "pos_b"]
        ].notna().all().all()

        scores["pos_a"] = scores["pos_a"].astype(int)
        scores["pos_b"] = scores["pos_b"].astype(int)

        assert (
            scores["pos_a"] != scores["pos_b"]
        ).all()

        keys = np.sort(
            scores[["pos_a", "pos_b"]]
            .to_numpy(),
            axis=1
        )

        assert len(
            np.unique(keys, axis=0)
        ) == len(scores)

        weeks = posts["window_start"].to_numpy()

        assert (
            weeks[scores["pos_a"]]
            == weeks[scores["pos_b"]]
        ).all()

        assert np.isfinite(
            scores["score_s3_full_hybrid"]
        ).all()

        assert scores[
            "score_s3_full_hybrid"
        ].between(0, 1).all()

        for week, frame in scores.groupby(
            "week",
            sort=False
        ):

            data = weekly[week]

            local_a = frame["pos_a"].map(
                data["local_position"]
            ).to_numpy(int)

            local_b = frame["pos_b"].map(
                data["local_position"]
            ).to_numpy(int)

            values = frame[
                "score_s3_full_hybrid"
            ].to_numpy(float)

            matrix = data["matrices"]["full_hybrid"]

            matrix[local_a, local_b] = values
            matrix[local_b, local_a] = values

    return weekly

def cluster_weekly_stream(
    posts,
    weekly,
    config_id
):

    config = LOCAL_CONFIGS[config_id]

    labels = np.full(
        len(posts),
        -1,
        dtype=int
    )

    next_cluster_id = 0

    for week in sorted(weekly):

        data = weekly[week]
        indices = data["indices"]

        matrix = data["matrices"][
            config["similarity"]
        ]

        tree = build_tree(
            matrix,
            config["linkage"]
        )

        local_labels = cut_tree(
            tree,
            len(indices),
            config["threshold"]
        )

        labels[indices] = (
            local_labels + next_cluster_id
        )

        next_cluster_id += len(
            np.unique(local_labels)
        )

    assert (labels >= 0).all()

    audit = pd.DataFrame({
        "cluster_id": labels,
        "week": posts["window_start"]
    })

    assert audit.groupby(
        "cluster_id"
    )["week"].nunique().le(1).all()

    return labels
