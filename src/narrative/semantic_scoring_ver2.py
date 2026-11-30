"""Frozen bidirectional semantic scoring; notebook index 110."""
import gc
import hashlib
import json
from pathlib import Path
from time import perf_counter
import numpy as np
import pandas as pd
from scipy.special import expit, softmax
from tqdm.auto import tqdm
CANDIDATE_GATE = 0.50
CHECKPOINT_SIZE = 1024
MODEL_SPECS = {
    "sts": {
        "name": "cross-encoder/stsb-roberta-base",
        "revision":
            "d576534b67143e2c70ee9966d7fdbf5835728d13"
    },
    "nli": {
        "name": "cross-encoder/nli-deberta-v3-small",
        "revision":
            "fa2804872c3b4bd748f38c0185cc85775361e735"
    }
}
IDENTITY_COLS = [
    "candidate_id",
    "post_id_a",
    "post_id_b"
]

def validate_test_checkpoint(frame, block, model_key):

    if len(frame) != len(block):
        return False

    if not frame["candidate_id"].is_unique:
        return False

    if not frame[IDENTITY_COLS].reset_index(
        drop=True
    ).equals(
        block[IDENTITY_COLS].reset_index(drop=True)
    ):
        return False

    if model_key == "sts":

        cols = ["sts_ab", "sts_ba"]

    else:

        cols = [
            f"{label}_{direction}"
            for label in [
                "entailment",
                "contradiction",
                "neutral"
            ]
            for direction in ["ab", "ba"]
        ]

    required = cols + [
        f"{model_key}_token_count",
        f"{model_key}_truncated"
    ]

    if not set(required).issubset(frame.columns):
        return False

    values = frame[cols].to_numpy(float)

    if not np.isfinite(values).all():
        return False

    if not (
        (values >= 0) & (values <= 1)
    ).all():
        return False

    if model_key == "nli":

        for direction in ["ab", "ba"]:

            prob_cols = [
                f"{label}_{direction}"
                for label in [
                    "entailment",
                    "contradiction",
                    "neutral"
                ]
            ]

            if not np.allclose(
                frame[prob_cols].sum(axis=1),
                1.0,
                atol=1e-5
            ):
                return False

    return True


def generate_candidates(posts, embeddings):
    """Candidate IDs are local to this scoring call; pair identities are post IDs."""
    posts = posts.reset_index(drop=True)
    ids = posts["post_id"].astype(str).to_numpy()
    frames = []
    for week, indices in posts.groupby("window_start", sort=True).groups.items():
        indices = np.asarray(indices, dtype=int)
        vectors = embeddings[indices]
        similarity = np.clip(vectors @ vectors.T, -1.0, 1.0)
        similarity = (similarity + similarity.T) / 2.0
        a, b = np.triu_indices(len(indices), k=1)
        scores = similarity[a, b]
        keep = scores >= CANDIDATE_GATE
        ia, ib = indices[a[keep]], indices[b[keep]]
        frames.append(pd.DataFrame({"idx_a": ia, "idx_b": ib, "post_id_a": ids[ia],
            "post_id_b": ids[ib], "week": week, "cosine": scores[keep]}))
    cols = ["idx_a", "idx_b", "post_id_a", "post_id_b", "week", "cosine"]
    result = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame(columns=cols)
    result.insert(0, "candidate_id", [f"SEM_{i:07d}" for i in range(len(result))])
    return result


def compute_features(frame):
    s = frame.copy()
    s["sts_mean"] = (s["sts_ab"] + s["sts_ba"]) / 2
    s["sts_min"] = np.minimum(s["sts_ab"], s["sts_ba"])
    s["entailment_max"] = np.maximum(s["entailment_ab"], s["entailment_ba"])
    s["entailment_mean"] = (s["entailment_ab"] + s["entailment_ba"]) / 2
    s["contradiction_max"] = np.maximum(s["contradiction_ab"], s["contradiction_ba"])
    s["neutral_mean"] = (s["neutral_ab"] + s["neutral_ba"]) / 2
    s["score_s0_cosine"] = s["cosine"]
    s["score_s1_sts"] = s["sts_mean"]
    s["score_s2_sts_entailment"] = 0.75*s["sts_mean"] + 0.25*s["entailment_max"]
    s["score_s3_full_hybrid"] = np.clip(0.40*s["cosine"] + 0.40*s["sts_mean"] + 0.20*s["entailment_max"] - 0.10*s["contradiction_max"], 0.0, 1.0)
    return s


class SemanticScorerV2:
    def __init__(self, posts, candidates, cache_dir):
        self.DEVICE = "cuda"
        self.BATCH_SIZE = 64
        self.MAX_LENGTH = 512
        self.test_content_lookup = posts.assign(post_id=posts.post_id.astype(str)).set_index("post_id")["content_clean"].to_dict()
        self.candidates = candidates.copy()
        # Cache key binds inputs, models and scoring settings.
        h = hashlib.sha256()
        h.update(candidates.to_json(orient="records", date_format="iso", double_precision=15).encode())
        h.update(json.dumps(self.test_content_lookup, sort_keys=True, ensure_ascii=True).encode())
        h.update(json.dumps({"models": MODEL_SPECS, "length": 512, "batch":64, "precision":"float16", "checkpoint":1024, "schema":2}, sort_keys=True).encode())
        self.TEST_CACHE_DIR = Path(cache_dir) / h.hexdigest()
        self.TEST_CACHE_DIR.mkdir(parents=True, exist_ok=True)
        self.test_blocks = []
        for tier, mask in [("priority", candidates.cosine >= 0.60), ("expansion", candidates.cosine < 0.60)]:
            frame = candidates.loc[mask].sort_values("candidate_id").reset_index(drop=True)
            for start in range(0, len(frame), CHECKPOINT_SIZE):
                self.test_blocks.append((f"{tier}_{start//CHECKPOINT_SIZE:05d}", frame.iloc[start:start+CHECKPOINT_SIZE].reset_index(drop=True)))

    def score(self):
        result = self.candidates.copy()
        if result.empty:
            for col in ["sts_ab", "sts_ba", *[f"{label}_{d}" for label in ("entailment", "contradiction", "neutral") for d in ("ab", "ba")]]:
                result[col] = pd.Series(dtype=float)
            return compute_features(result)
        for key in MODEL_SPECS:
            self.run_test_model(key)
            frames = []
            for block_id, block in self.test_blocks:
                frame = pd.read_parquet(self.test_checkpoint_path(key, block_id))
                if not validate_test_checkpoint(frame, block, key):
                    raise ValueError("Invalid score checkpoint")
                frames.append(frame)
            result = result.merge(pd.concat(frames, ignore_index=True), on=IDENTITY_COLS, how="left", validate="one_to_one")
        return compute_features(result)

    def test_checkpoint_path(self, model_key, block_id):
        return self.TEST_CACHE_DIR / f'{model_key}_{block_id}.parquet'

    def test_checkpoint_valid(self, model_key, block_id, block):
        path = self.test_checkpoint_path(model_key, block_id)
        if not path.exists():
            return False
        try:
            return validate_test_checkpoint(pd.read_parquet(path), block, model_key)
        except Exception:
            return False

    def infer_test_pairs(self, tokenizer, model, pairs, batch_size, max_length):
        import torch
        logits_list = []
        lengths = []
        position = 0
        while position < len(pairs):
            batch = pairs[position:position + batch_size]
            first = [x[0] for x in batch]
            second = [x[1] for x in batch]
            raw = tokenizer(first, second, add_special_tokens=True, truncation=False, padding=False, return_attention_mask=False, verbose=False)
            batch_lengths = [len(ids) for ids in raw['input_ids']]
            del raw
            inputs = None
            output = None
            oom = False
            try:
                inputs = tokenizer(first, second, truncation='longest_first', max_length=max_length, padding=True, pad_to_multiple_of=8, return_tensors='pt')
                inputs = {k: v.to(self.DEVICE) for k, v in inputs.items()}
                with torch.inference_mode():
                    output = model(**inputs).logits
                logits = output.detach().float().cpu().numpy()
            except torch.cuda.OutOfMemoryError:
                oom = True
            finally:
                del inputs
                del output
            if oom:
                gc.collect()
                torch.cuda.empty_cache()
                if batch_size <= 1:
                    raise RuntimeError('GPU OOM at batch size 1')
                batch_size = max(1, batch_size // 2)
                print('Reduced batch size:', batch_size)
                continue
            assert np.isfinite(logits).all()
            logits_list.append(logits)
            lengths.extend(batch_lengths)
            position += len(batch)
        return (np.concatenate(logits_list, axis=0), np.asarray(lengths, dtype=int), batch_size)

    def score_test_block(self, block, tokenizer, model, model_key, batch_size, max_length, label_mapping=None):
        text_a = block['post_id_a'].map(self.test_content_lookup).tolist()
        text_b = block['post_id_b'].map(self.test_content_lookup).tolist()
        assert all((isinstance(x, str) for x in text_a + text_b))
        ab, lengths_ab, batch_size = self.infer_test_pairs(tokenizer, model, list(zip(text_a, text_b)), batch_size, max_length)
        ba, lengths_ba, batch_size = self.infer_test_pairs(tokenizer, model, list(zip(text_b, text_a)), batch_size, max_length)
        frame = block[IDENTITY_COLS].copy()
        if model_key == 'sts':
            frame['sts_ab'] = expit(ab.reshape(-1))
            frame['sts_ba'] = expit(ba.reshape(-1))
        else:
            ab = softmax(ab, axis=1)
            ba = softmax(ba, axis=1)
            for label, index in label_mapping.items():
                frame[f'{label}_ab'] = ab[:, index]
                frame[f'{label}_ba'] = ba[:, index]
        frame[f'{model_key}_token_count'] = np.maximum(lengths_ab, lengths_ba)
        frame[f'{model_key}_truncated'] = frame[f'{model_key}_token_count'] > max_length
        assert validate_test_checkpoint(frame, block, model_key)
        return (frame, batch_size)

    def run_test_model(self, model_key):
        pending = [(block_id, block) for block_id, block in self.test_blocks if not self.test_checkpoint_valid(model_key, block_id, block)]
        print(f'{model_key.upper()} existing checkpoints:', len(self.test_blocks) - len(pending), '/', len(self.test_blocks))
        if not pending:
            return
        import torch
        from transformers import AutoTokenizer, AutoModelForSequenceClassification
        if not torch.cuda.is_available():
            raise RuntimeError("GPU required for new FP16 scores")
        spec = MODEL_SPECS[model_key]
        tokenizer = AutoTokenizer.from_pretrained(spec['name'], revision=spec['revision'])
        model = AutoModelForSequenceClassification.from_pretrained(spec['name'], revision=spec['revision']).half().to(self.DEVICE)
        model.eval()
        max_length = min(self.MAX_LENGTH, tokenizer.model_max_length)
        max_length = max_length // 8 * 8
        print('Model:', spec['name'])
        print('Effective maximum length:', max_length)
        mapping = None
        if model_key == 'sts':
            assert model.config.num_labels == 1
        else:
            assert model.config.num_labels == 3
            mapping = {str(label).lower(): int(index) for index, label in model.config.id2label.items()}
            assert set(mapping) == {'contradiction', 'entailment', 'neutral'}
            print('NLI mapping:', mapping)
        batch_size = self.BATCH_SIZE
        started = perf_counter()
        try:
            for block_id, block in tqdm(pending, desc=f'{model_key.upper()} TEST inference'):
                frame, batch_size = self.score_test_block(block, tokenizer, model, model_key, batch_size, max_length, mapping)
                path = self.test_checkpoint_path(model_key, block_id)
                temp = path.with_suffix('.tmp.parquet')
                frame.to_parquet(temp, index=False)
                assert validate_test_checkpoint(pd.read_parquet(temp), block, model_key)
                temp.replace(path)
            print('Processed pairs:', sum((len(block) for _, block in pending)))
            print('Runtime seconds:', round(perf_counter() - started, 2))
        finally:
            del model
            del tokenizer
            gc.collect()
            torch.cuda.empty_cache()
