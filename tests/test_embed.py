"""Kiểm tra khâu biểu diễn: cắt đơn vị, cache theo mã băm, và tính độc lập với tương lai."""

import json
from pathlib import Path

import numpy as np
import polars as pl
import pytest
from sklearn.metrics import roc_auc_score

from narrativecast.config import load_config
from narrativecast.embed import encode as enc
from narrativecast.embed.confirm import net_score
from narrativecast.embed.evaluate import bootstrap_weights, criteria
from narrativecast.embed.pairs import majority, sample_posts, segment_max
from narrativecast.embed.units import (
    anchor_pattern,
    build_units,
    make_units,
    opinion_sentences,
    split_sentences,
)

VOCAB = {"2024-01": ["claude"], "2024-02": ["claude", "cursor"]}
JAN, FEB = 1_704_100_000, 1_706_800_000
SPEC = {"repo": "r", "revision": "v1", "prompt": "", "released": "2021-01-01"}
PARAMS = {"max_length": 8, "batch_tokens": 64}


def posts(texts, t):
    return pl.DataFrame({"id": range(1, len(texts) + 1), "t": t, "text": texts})


def test_split_sentences_keeps_abbreviations_and_all_words():
    text = "I use tools, e.g. Copilot, every day. It saves me a lot of time! Yes."
    text += "\nNew line starts here now."
    out = split_sentences(text)
    assert out == [
        "I use tools, e.g. Copilot, every day.",
        "It saves me a lot of time! Yes.",
        "New line starts here now.",
    ]
    assert " ".join(out).split() == text.split()


def test_opinion_sentences_filter_and_fallback():
    anchor = anchor_pattern(["claude"])
    s = [
        "Claude writes messy code all day.",
        "Is Claude any good at this?",
        "I like warm weather a lot.",
    ]
    assert opinion_sentences(s, anchor) == s[:1]
    assert opinion_sentences(s[2:], anchor) == s[2:]


def test_every_post_has_a_unit_of_every_kind():
    units = make_units("Ok.", anchor_pattern([]))
    assert all(len(v) == 1 for v in units.values())


def test_units_do_not_depend_on_later_posts_or_later_vocabulary():
    early = posts(
        ["Cursor is slow for me today.", "Claude wrote this for me today."], [JAN, JAN + 1]
    )
    both = pl.concat([early, posts(["Cursor is great for me."], [FEB])])
    alone = build_units(early, {"2024-01": VOCAB["2024-01"]})
    assert build_units(both, VOCAB).filter(pl.col("month") == "2024-01").equals(alone)


def test_batches_cover_everything_within_budget():
    lengths = np.random.default_rng(0).integers(1, 50, 200)
    batches = enc.make_batches(lengths, 100)
    assert sorted(np.concatenate(batches)) == list(range(200))
    assert all(len(b) * lengths[b].max() <= 100 for b in batches)


class FakeEncoder:
    calls: list[int] = []
    device, dtype, weights = "cpu", "float32", {}

    def __init__(self, *args):
        pass

    def encode(self, texts):
        FakeEncoder.calls.append(len(texts))
        return np.array([[len(t), 1.0] for t in texts], dtype=np.float16)


def test_cache_recomputes_only_changed_month_and_loader_rejects_stale(tmp_path, monkeypatch):
    monkeypatch.setattr(enc, "Encoder", FakeEncoder)
    FakeEncoder.calls = []
    df = build_units(
        posts(["Claude is good at code.", "Claude is bad at code."], [JAN, FEB]), VOCAB
    )
    df = df.filter(pl.col("kind") == "comment")
    enc.encode_months(df, "m", SPEC, PARAMS, tmp_path)
    before = (tmp_path / "2024-01.npy").read_bytes()
    enc.encode_months(df, "m", SPEC, PARAMS, tmp_path)
    assert FakeEncoder.calls == [1, 1]
    changed = df.with_columns(
        hash=pl.when(pl.col("month") == "2024-02").then(pl.lit("x")).otherwise("hash")
    )
    with pytest.raises(ValueError):
        enc.load_embeddings(tmp_path, changed, SPEC, 8)
    with pytest.raises(ValueError):  # đổi mô hình
        enc.load_embeddings(tmp_path, df, SPEC | {"revision": "v2"}, 8)
    with pytest.raises(ValueError):  # tháng không theo thứ tự
        enc.load_embeddings(tmp_path, df.reverse(), SPEC, 8)
    assert enc.load_embeddings(tmp_path, df, SPEC, 8)[:, 0].tolist() == [23.0, 22.0]
    enc.encode_months(changed, "m", SPEC, PARAMS, tmp_path)
    assert FakeEncoder.calls == [1, 1, 1]
    assert (tmp_path / "2024-01.npy").read_bytes() == before
    enc.encode_months(changed, "m", SPEC | {"revision": "v2"}, PARAMS, tmp_path)
    assert len(FakeEncoder.calls) == 5
    assert json.loads((tmp_path / "2024-01.json").read_text())["revision"] == "v2"


def test_added_posts_reuse_old_vectors_in_the_right_rows(tmp_path, monkeypatch):
    monkeypatch.setattr(enc, "Encoder", FakeEncoder)
    FakeEncoder.calls = []
    df = build_units(posts(["Code a.", "Claude code bb.", "Claude code ccccc."], JAN), VOCAB)
    df = df.filter(pl.col("kind") == "comment")
    enc.encode_months(df[[1]], "m", SPEC, PARAMS, tmp_path / "old")
    enc.encode_months(df[[0]], "m", SPEC, PARAMS, tmp_path / "gpu")
    FakeEncoder.calls = []
    enc.encode_months(df, "m", SPEC, PARAMS, tmp_path / "old", tmp_path / "gpu")
    assert FakeEncoder.calls == [1]  # chỉ bài thứ ba là mới
    x = enc.load_embeddings(tmp_path / "old", df, SPEC, 8)
    assert x[:, 0].tolist() == [len(t) for t in df["text"]]


def test_eval_sample_is_development_only():
    n = 40
    text = ["one two three four five six seven eight nine"] * n
    t = np.linspace(1_672_600_000, 1_790_000_000, n).astype(int)
    df = posts(text, t).with_columns(type=pl.lit(2))
    out = sample_posts(df, 20, 1200, 0)
    assert out["month"].min() >= "2023-04" and out["month"].max() <= "2025-06"
    assert out["t"].max() < load_config()["data"]["dev_end_epoch"]


def test_segment_max_and_majority():
    assert segment_max(np.array([1.0, 5, 2, 3]), np.array([0, 2])).tolist() == [5, 3]
    assert majority(["S", "D", "S"]) == "S"
    assert majority(["S", "D", None]) is None


def test_net_score_counts_only_agreed_labels():
    assert net_score(pl.Series(["S", "O", "D", "M", None])).tolist() == [1, -1, 0, 0, 0]


def test_bootstrap_auc_matches_sklearn_and_resamples_whole_anchors():
    rng = np.random.default_rng(0)
    label, score = rng.choice(["S", "O", "D"], 200), rng.random(200).round(1)
    anchor = np.repeat(np.arange(20), 10)
    w = bootstrap_weights(anchor, 50, 1)
    assert all(len(set(row[anchor == a])) == 1 for row in w for a in range(20))
    keep = label != "D"
    expected = roc_auc_score(label[keep] == "S", score[keep])
    assert criteria(score, label, w)["so"][0] == pytest.approx(expected)


def test_window_never_returns_posts_from_the_origin_onwards(tmp_path):
    """corpus_window chỉ trả bài có start ≤ t < end, đúng vector, và chặn mốc sau giai đoạn dev."""
    cfg = load_config()
    cfg["paths"] = cfg["paths"] | {"processed": tmp_path, "embeddings": tmp_path / "emb"}
    model, kind = cfg["embedding"]["chosen"]["main"].split("/")
    spec, length = cfg["embedding"]["models"][model], cfg["embedding"]["max_length"]
    origin = 1_748_736_000  # 2025-06-01 00:00 UTC
    t = [origin - 86_400, origin - 1, origin, origin + 5]
    month = ["2025-05", "2025-05", "2025-06", "2025-06"]
    post = pl.DataFrame({"id": [1, 2, 3, 4], "t": t, "author": list("abcd"), "root": 1})
    post = post.with_columns(parent=pl.lit(0), type=pl.lit(2))
    units = pl.DataFrame({"post_id": [1, 2, 3, 4], "month": month, "hash": list("wxyz")})
    (tmp_path / "units").mkdir()
    post.write_parquet(tmp_path / "topic.parquet")
    units.write_parquet(tmp_path / "units" / f"{kind}.parquet")
    folder = tmp_path / "emb" / model / kind
    folder.mkdir(parents=True)
    for n, (m, part) in enumerate(units.group_by("month", maintain_order=True)):
        np.save(folder / f"{m[0]}.npy", np.array([[2 * n], [2 * n + 1]], dtype=np.float16))
        meta = {"spec_hash": enc.spec_hash(spec, length), "n": 2}
        meta["texts_hash"] = enc.texts_hash(part["hash"])
        (folder / f"{m[0]}.json").write_text(json.dumps(meta))
    got, x = enc.corpus_window(cfg, origin - 28 * 86_400, origin)
    assert got["post_id"].to_list() == [1, 2] and x.ravel().tolist() == [0, 1]
    got, x = enc.corpus_window(cfg, origin - 1, origin + 5)
    assert got["post_id"].to_list() == [2, 3] and x.ravel().tolist() == [1, 2]
    with pytest.raises(ValueError, match="after_dev"):
        enc.corpus_window(cfg, origin, cfg["data"]["dev_end_epoch"] + 1)


def test_changed_month_keeps_old_vectors_and_never_loads_a_model_silently(tmp_path, monkeypatch):
    """Thêm, bớt bài trong một tháng: vector cũ giữ nguyên, phần thiếu được liệt kê đúng."""
    params = {"max_length": 8, "batch_tokens": 64}
    spec = {"repo": "r", "revision": "v", "released": "2021-01-01", "prompt": ""}

    class Fake:
        weights, device, dtype = {"w": "1"}, "cpu", "float16"

        def __init__(self, *_):
            pass

        def encode(self, texts):
            return np.array([[len(t), 1] for t in texts], dtype=np.float16)

    def table(words):
        return pl.DataFrame({"month": "2024-01", "text": words, "hash": [f"h{w}" for w in words]})

    monkeypatch.setattr(enc, "Encoder", Fake)
    enc.encode_months(table(["a", "bb", "ccc"]), "m", spec, params, tmp_path / "x")
    new = table(["ccc", "dddd", "a"])
    assert enc.missing_units(new, spec, params, tmp_path / "x")["text"].to_list() == ["dddd"]
    with pytest.raises(ValueError, match="còn 1 văn bản"):
        enc.encode_months(new, "m", spec, params, tmp_path / "x", allow_model=False)
    enc.encode_months(table(["dddd"]), "m", spec, params, tmp_path / "extra")
    monkeypatch.setattr(enc, "Encoder", None)
    enc.encode_months(new, "m", spec, params, tmp_path / "x", tmp_path / "extra", False)
    assert np.load(tmp_path / "x" / "2024-01.npy")[:, 0].tolist() == [3, 4, 1]
    assert sorted(f.name for f in (tmp_path / "x").iterdir()) == [
        "2024-01.hashes",
        "2024-01.json",
        "2024-01.npy",
    ]


def test_interrupted_write_never_loses_or_mixes_vectors(tmp_path, monkeypatch):
    """Ngắt ở bất kỳ bước chuyển file nào: chạy lại vẫn ra đúng bộ mới, không cần mô hình."""
    params = {"max_length": 8, "batch_tokens": 64}
    spec = {"repo": "r", "revision": "v", "released": "2021-01-01", "prompt": ""}

    class Fake:
        weights, device, dtype = {"w": "1"}, "cpu", "float16"

        def __init__(self, *_):
            pass

        def encode(self, texts):
            return np.array([[len(t), 1] for t in texts], dtype=np.float16)

    def table(words):
        return pl.DataFrame({"month": "2024-01", "text": words, "hash": [f"h{w}" for w in words]})

    real = Path.replace
    for stop in range(1, 5):  # draft, .npy, .hashes, .json
        monkeypatch.setattr(enc, "Encoder", Fake)
        out = tmp_path / str(stop) / "m"
        enc.encode_months(table(["a", "bb"]), "m", spec, params, out)
        calls = []

        def broken(self, target, stop=stop, calls=calls):
            calls.append(target)
            if len(calls) == stop:
                raise KeyboardInterrupt
            return real(self, target)

        new = table(["ccc", "a"])
        monkeypatch.setattr(Path, "replace", broken)
        with pytest.raises(KeyboardInterrupt):
            enc.encode_months(new, "m", spec, params, out)
        monkeypatch.setattr(Path, "replace", real)
        if stop > 1:  # bộ mới đã đủ trên đĩa: không được gọi lại mô hình
            monkeypatch.setattr(enc, "Encoder", None)
        enc.encode_months(new, "m", spec, params, out)
        assert np.load(out / "2024-01.npy")[:, 0].tolist() == [3, 1]
        assert enc.is_cached(
            out / "2024-01", enc.spec_hash(spec, 8), enc.texts_hash(new["hash"]), 2
        )


def test_two_writers_cannot_share_a_month(tmp_path):
    with enc.month_lock(tmp_path / "m", "2024-01"):
        with enc.month_lock(tmp_path / "m", "2024-02"):
            pass
        with (
            pytest.raises(RuntimeError, match="tiến trình khác"),
            enc.month_lock(tmp_path / "m", "2024-01"),
        ):
            pass
