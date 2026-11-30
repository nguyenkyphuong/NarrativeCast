"""Frozen chronological tracking; notebook indices 62 and 89."""
import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment
from src.narrative.narrative_representation_ver2 import normalize_vector
EMA_ALPHA = 0.30
REGISTRY_MAX_PROTOTYPES = 3

class NarrativeTrackerV2:
    def __init__(self, posts, embeddings, representation_banks):
        self.rep_posts = posts.reset_index(drop=True).copy()
        self.X_train = embeddings
        self.rep_weeks = pd.to_datetime(self.rep_posts["window_start"], utc=True)
        self.rep_week_ends = pd.to_datetime(self.rep_posts["window_end"], utc=True)
        self.integrated_weekly_banks = {}
        for config, bank in representation_banks.items():
            weekly = {}
            for cid, item in bank.items():
                weekly.setdefault(item["week_start"], []).append((cid, item))
            self.integrated_weekly_banks[config] = {
                week: sorted(items, key=lambda x: x[0]) for week, items in weekly.items()
            }


    def select_registry_prototypes(self, indices):
        indices = np.asarray(sorted(set(map(int, indices))), dtype=int)
        vectors = self.X_train[indices]
        similarity = vectors @ vectors.T
        selected = [int(similarity.mean(axis=1).argmax())]
        while len(selected) < min(REGISTRY_MAX_PROTOTYPES, len(indices)):
            coverage = similarity[:, selected].max(axis=1)
            coverage[selected] = np.inf
            selected.append(int(coverage.argmin()))
        return indices[selected]

    def build_registry_entry(self, current_members, current_week, available_at):
        current_members = np.asarray(current_members, dtype=int)
        centroid = normalize_vector(self.X_train[current_members].mean(axis=0))
        return {'centroid': centroid, 'prototypes': self.select_registry_prototypes(current_members), 'first_seen': current_week, 'last_seen': current_week, 'available_at': available_at, 'total_posts': len(current_members), 'observed_weeks': 1}

    def update_registry_entry(self, entry, current_members, current_week, available_at):
        current_members = np.asarray(current_members, dtype=int)
        observed_centroid = normalize_vector(self.X_train[current_members].mean(axis=0))
        entry['centroid'] = normalize_vector((1 - EMA_ALPHA) * entry['centroid'] + EMA_ALPHA * observed_centroid)
        prototype_pool = np.concatenate([entry['prototypes'], current_members])
        entry['prototypes'] = self.select_registry_prototypes(prototype_pool)
        entry['last_seen'] = current_week
        entry['available_at'] = available_at
        entry['total_posts'] += len(current_members)
        entry['observed_weeks'] += 1

    def build_matching_matrix(self, current_items, registry, historical_ids, representation):
        n_current = len(current_items)
        n_history = len(historical_ids)
        if n_history == 0:
            return np.empty((n_current, 0), dtype=np.float32)
        if representation == 'centroid':
            current_centroids = np.stack([item['centroid'] for item in current_items])
            historical_centroids = np.stack([registry[nid]['centroid'] for nid in historical_ids])
            return np.clip(current_centroids @ historical_centroids.T, -1.0, 1.0)
        historical_proto = np.full((n_history, REGISTRY_MAX_PROTOTYPES), -1, dtype=int)
        for i, nid in enumerate(historical_ids):
            members = registry[nid]['prototypes']
            historical_proto[i, :len(members)] = members
        valid = historical_proto >= 0
        safe_indices = np.maximum(historical_proto, 0)
        historical_vectors = self.X_train[safe_indices].reshape(-1, self.X_train.shape[1])
        result = np.empty((n_current, n_history), dtype=np.float32)
        for i, item in enumerate(current_items):
            current_vectors = self.X_train[item['prototype_indices']]
            similarities = (current_vectors @ historical_vectors.T).reshape(len(current_vectors), n_history, REGISTRY_MAX_PROTOTYPES)
            similarities = np.where(valid[None, :, :], similarities, -np.inf)
            result[i] = similarities.max(axis=(0, 2))
        return np.clip(result, -1.0, 1.0)

    def resolve_matching(self, matrix, historical_ids, threshold, method):
        n_current, n_history = matrix.shape
        matches = {}
        if n_history == 0:
            return matches
        if method == 'many_to_one':
            for row in range(n_current):
                best_col = int(matrix[row].argmax())
                best_score = float(matrix[row, best_col])
                if best_score >= threshold:
                    matches[row] = (historical_ids[best_col], best_score)
            return matches
        utility = np.full((n_current, n_history + n_current), threshold - 1e-07, dtype=np.float64)
        utility[:, :n_history] = np.where(matrix >= threshold, matrix, -2.0)
        rows, columns = linear_sum_assignment(-utility)
        for row, col in zip(rows, columns):
            if col >= n_history:
                continue
            if matrix[row, col] >= threshold:
                matches[int(row)] = (historical_ids[col], float(matrix[row, col]))
        return matches

    def create_integrated_entry(self, members, week, available_at):
        entry = self.build_registry_entry(members, week, available_at)
        entry['history'] = list(map(int, members))
        entry['anchor_prototypes'] = entry['prototypes'].copy()
        entry['anchor_centroid'] = entry['centroid'].copy()
        entry['first_evidence_at'] = available_at
        entry['confirmed_at'] = available_at if len(members) >= 3 else None
        return entry

    def update_integrated_entry(self, entry, members, week, available_at):
        self.update_registry_entry(entry, members, week, available_at)
        entry['history'].extend(map(int, members))
        if entry['confirmed_at'] is None:
            enough_posts = entry['total_posts'] >= 3
            enough_weeks = entry['observed_weeks'] >= 2
            if enough_posts or enough_weeks:
                entry['confirmed_at'] = available_at

    def build_integrated_score_matrices(self, items, registry, historical_ids, representation):
        adaptive = self.build_matching_matrix(items, registry, historical_ids, representation)
        if not historical_ids:
            return {'adaptive': adaptive, 'history_max': adaptive.copy(), 'hybrid_memory': adaptive.copy()}
        query_indices = np.concatenate([item['prototype_indices'] for item in items])
        query_lengths = np.array([len(item['prototype_indices']) for item in items])
        query_starts = np.r_[0, np.cumsum(query_lengths)[:-1]]
        historical_arrays = [np.asarray(registry[nid]['history'], dtype=int) for nid in historical_ids]
        history_lengths = np.array([len(indices) for indices in historical_arrays])
        history_starts = np.r_[0, np.cumsum(history_lengths)[:-1]]
        history_ends = np.cumsum(history_lengths)
        historical_indices = np.concatenate(historical_arrays)
        similarities = np.clip(self.X_train[query_indices] @ self.X_train[historical_indices].T, -1.0, 1.0)
        query_history = np.maximum.reduceat(similarities, query_starts, axis=0)
        history_max = np.maximum.reduceat(query_history, history_starts, axis=1)
        history_top3 = np.empty_like(history_max)
        for j, (start, end) in enumerate(zip(history_starts, history_ends)):
            values = query_history[:, start:end]
            k = min(3, values.shape[1])
            top_values = np.partition(values, values.shape[1] - k, axis=1)[:, -k:]
            history_top3[:, j] = top_values.mean(axis=1)
        anchor_arrays = [registry[nid]['anchor_prototypes'] for nid in historical_ids]
        anchor_lengths = np.array([len(indices) for indices in anchor_arrays])
        anchor_starts = np.r_[0, np.cumsum(anchor_lengths)[:-1]]
        anchor_indices = np.concatenate(anchor_arrays)
        anchor_similarity = np.clip(self.X_train[query_indices] @ self.X_train[anchor_indices].T, -1.0, 1.0)
        anchor_by_query = np.maximum.reduceat(anchor_similarity, query_starts, axis=0)
        anchor_max = np.maximum.reduceat(anchor_by_query, anchor_starts, axis=1)
        hybrid = 0.2 * anchor_max + 0.4 * history_top3 + 0.4 * adaptive
        matrices = {'adaptive': adaptive, 'history_max': history_max, 'hybrid_memory': hybrid}
        for matrix in matrices.values():
            assert matrix.shape == adaptive.shape
            assert np.isfinite(matrix).all()
        return matrices

    def replay_integrated(self, cluster_config, representation, matching_score, threshold, stop_before=None):
        weekly = self.integrated_weekly_banks[cluster_config]
        registry = {}
        labels = np.full(len(self.rep_posts), -1, dtype=int)
        confirmed_labels = np.full(len(self.rep_posts), -1, dtype=int)
        next_id = 0
        observations = []
        lifecycle = []
        for week in sorted(weekly):
            if stop_before is not None and week >= stop_before:
                break
            current = weekly[week]
            items = [item for _, item in current]
            available_at = week + pd.Timedelta(days=7)
            historical_ids = sorted(registry)
            for nid in historical_ids:
                entry = registry[nid]
                assert entry['available_at'] <= week
                assert (self.rep_week_ends.iloc[entry['history']] <= week).all()
            if matching_score == 'adaptive':
                matrix = self.build_matching_matrix(items, registry, historical_ids, representation)
            else:
                matrices = self.build_integrated_score_matrices(items, registry, historical_ids, representation)
                matrix = matrices[matching_score]
            matches = self.resolve_matching(matrix, historical_ids, threshold, 'many_to_one')
            updates = {}
            weekly_observations = []
            new_ids = set()
            for row, (cid, item) in enumerate(current):
                members = item['members']
                assert (labels[members] == -1).all()
                if row in matches:
                    nid, score = matches[row]
                    gap_weeks = (week - registry[nid]['last_seen']).days // 7
                    event = 'REAPPEARANCE' if gap_weeks > 1 else 'CONTINUATION'
                    updates.setdefault(nid, []).extend(members.tolist())
                else:
                    nid = next_id
                    next_id += 1
                    registry[nid] = self.create_integrated_entry(members, week, available_at)
                    new_ids.add(nid)
                    score = np.nan
                    gap_weeks = 0
                    event = 'BIRTH'
                    lifecycle.append({'narrative_id': nid, 'event': 'BIRTH', 'available_at': available_at, 'first_evidence_at': available_at})
                labels[members] = nid
                weekly_observations.append({'local_cluster_id': cid, 'narrative_id': nid, 'members': members, 'event': event, 'match_score': score, 'gap_weeks': gap_weeks})
            for nid, members in updates.items():
                self.update_integrated_entry(registry[nid], members, week, available_at)
            observed_ids = sorted(new_ids | set(updates))
            for nid in observed_ids:
                entry = registry[nid]
                if entry['confirmed_at'] == available_at:
                    lifecycle.append({'narrative_id': nid, 'event': 'CONFIDENCE_CONFIRMED', 'available_at': available_at, 'first_evidence_at': entry['first_evidence_at']})
            for observation in weekly_observations:
                nid = observation['narrative_id']
                members = observation['members']
                entry = registry[nid]
                confirmed = entry['confirmed_at'] is not None
                if confirmed:
                    assert entry['confirmed_at'] <= available_at
                    confirmed_labels[members] = nid
                observations.append({'week': week, 'available_at': available_at, 'local_cluster_id': observation['local_cluster_id'], 'narrative_id': nid, 'event': observation['event'], 'posts': len(members), 'match_score': observation['match_score'], 'gap_weeks': observation['gap_weeks'], 'confidence_state': 'CONFIRMED' if confirmed else 'PROVISIONAL', 'first_evidence_at': entry['first_evidence_at'], 'confirmed_at': entry['confirmed_at']})
        all_members = [idx for entry in registry.values() for idx in entry['history']]
        expected_mask = np.ones(len(self.rep_posts), dtype=bool) if stop_before is None else (self.rep_weeks < stop_before).to_numpy()
        assert np.array_equal(np.sort(all_members), np.flatnonzero(expected_mask))
        assert (labels[expected_mask] >= 0).all()
        assert (labels[~expected_mask] == -1).all()
        assert np.all((confirmed_labels == -1) | (confirmed_labels == labels))
        for nid, entry in registry.items():
            history = np.asarray(entry['history'], dtype=int)
            assert (labels[history] == nid).all()
            assert set(entry['anchor_prototypes']).issubset(set(history))
        return (labels, confirmed_labels, pd.DataFrame(observations), pd.DataFrame(lifecycle), registry)
