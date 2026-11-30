"""Frozen observed cluster representation, notebook index 60."""
import numpy as np
import pandas as pd
MAX_PROTOTYPES = 3
def normalize_vector(vector):

    norm = np.linalg.norm(vector)

    assert norm > 0

    return vector / norm

class RepresentationBuilder:
    def __init__(self, posts, embeddings):
        self.rep_posts = posts.reset_index(drop=True).copy()
        self.X_train = embeddings

    def build_representation(self, member_indices):
        member_indices = sorted(member_indices, key=lambda i: self.rep_posts.iloc[i]['post_id'])
        member_indices = np.asarray(member_indices, dtype=int)
        vectors = self.X_train[member_indices]
        centroid = normalize_vector(vectors.mean(axis=0))
        similarities = vectors @ vectors.T
        medoid_local = int(similarities.mean(axis=1).argmax())
        medoid_idx = member_indices[medoid_local]
        selected = [medoid_local]
        while len(selected) < min(MAX_PROTOTYPES, len(member_indices)):
            max_similarity = similarities[:, selected].max(axis=1)
            max_similarity[selected] = np.inf
            next_local = int(max_similarity.argmin())
            selected.append(next_local)
        prototype_indices = member_indices[selected]
        return {'members': member_indices, 'size': len(member_indices), 'centroid': centroid, 'medoid_idx': int(medoid_idx), 'prototype_indices': prototype_indices, 'centroid_coherence': float((vectors @ centroid).mean()), 'min_centroid_similarity': float((vectors @ centroid).min())}

    def build_bank(self, labels):
        labels = np.asarray(labels)
        if len(labels) != len(self.rep_posts) or (labels < 0).any():
            raise ValueError("Invalid local labels")
        weeks = pd.to_datetime(self.rep_posts["window_start"], utc=True)
        ends = pd.to_datetime(self.rep_posts["window_end"], utc=True)
        bank = {}
        for cid in np.unique(labels):
            members = np.flatnonzero(labels == cid)
            if weeks.iloc[members].nunique() != 1 or ends.iloc[members].nunique() != 1:
                raise ValueError("Cluster spans multiple weeks")
            item = self.build_representation(members)
            item["week_start"] = weeks.iloc[members[0]]
            item["available_at"] = ends.iloc[members[0]]
            bank[int(cid)] = item
        return bank
