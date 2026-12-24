"""Kiểm tra khâu dữ liệu: băm tác giả, thread, sửa giờ, làm sạch, và luật chỉ nhìn về trước."""

import json

import numpy as np
import polars as pl
import pytest

from narrativecast.config import ROOT, load_config
from narrativecast.data import topic, topic_eval
from narrativecast.data.candidates import (
    AI,
    CODE,
    ai_pattern,
    expand_vocabulary,
    select_candidates,
    token_counts,
)
from narrativecast.data.clean import (
    clean_text,
    find_roots,
    repair_times,
    split_quotes,
    thread_links,
)
from narrativecast.data.dataset import drop_repeats
from narrativecast.data.download import RAW_COLUMNS, content_hash, hash_authors, months
from narrativecast.data.labeling import write_batches
from narrativecast.data.quality import daily_counts
from narrativecast.data.topic import apply_stack, fit_stack, period_of, split_labels
from narrativecast.data.topic_eval import recall_interval


def post(i, parent=0, root=None, title="", text="", quote=""):
    return {
        "id": i,
        "parent": parent,
        "root": root or i,
        "title": title,
        "text": text,
        "quote": quote,
    }


def test_months_cross_year():
    assert months("2022-11", "2023-02") == ["2022-11", "2022-12", "2023-01", "2023-02"]


def test_author_hash_is_keyed_and_hides_name():
    names = pl.Series(["alice", "bob", "alice", ""])
    a, b = hash_authors(names, b"k1"), hash_authors(names, b"k2")
    assert a[0] == a[2] != a[1]
    assert a[0] != b[0]
    assert a[3] is None
    assert "alice" not in a[0]


def test_collection_time_fields_never_reach_raw():
    assert not set(RAW_COLUMNS) & {"score", "descendants", "kids", "dead", "deleted", "by"}


def test_content_hash_ignores_order_and_author():
    df = pl.DataFrame(
        {"id": [1, 2], "type": [1, 2], "t": [5, 6], "parent": [0, 1], "title": ["a", ""],
         "text": ["", "b"], "author": ["x", "y"]}
    )  # fmt: skip
    other = df.reverse().with_columns(author=pl.lit("z"))
    assert content_hash(df) == content_hash(other)
    assert content_hash(df) != content_hash(df.with_columns(t=pl.col("t") + 1))


def test_clean_html():
    raw = (
        'It&#x27;s <i>ok</i> &amp;lt;<p>see <a href="https:&#x2F;&#x2F;x.y" rel="nofollow">'
        "https:&#x2F;&#x2F;x.y</a> or me@mail.com, @bob<p><pre><code>a &lt; b\nc</code></pre>end"
    )
    out = pl.DataFrame({"text": [raw]}).select(clean_text("text")).item()
    assert out == "It's ok &lt;\nsee [link] or [email], [user]\n\n[code]\nend"


def test_quotes_are_separated_from_own_words():
    df = split_quotes(pl.DataFrame({"text": ["> AI is great\nNo, x > y.\n>> old\nEnd"]}))
    assert df["quote"].item() == "> AI is great\n>> old"
    assert df["text"].item() == "No, x > y.\nEnd"


def test_find_roots():
    ids = np.array([1, 2, 3, 4, 5, 6, 7])
    #               gốc, con, cháu, cha thiếu (id 0 < 4), con của 4, bị chuyển sang 7, gốc
    parents = np.array([0, 1, 2, 0, 4, 7, 0])
    root, known = find_roots(ids, parents)
    assert root.tolist() == [1, 1, 1, 4, 4, 6, 7]
    assert known.tolist() == [True, True, True, True, True, False, True]
    root, known = find_roots(np.array([10, 11]), np.array([9, 10]))
    assert root.tolist() == [9, 9] and known.tolist() == [False, False]


def test_find_roots_rejects_unsorted():
    with pytest.raises(ValueError):
        find_roots(np.array([2, 1]), np.array([0, 0]))


def test_repair_times_only_touches_redated_posts():
    t = np.arange(100) * 10
    broken = t.copy()
    broken[50] += 90_000  # bài được đẩy lại trang chủ một ngày sau
    out = repair_times(pl.DataFrame({"id": np.arange(100), "t": broken}))["t"].to_numpy()
    assert abs(out[50] - t[50]) <= 200
    keep = np.arange(100) != 50
    assert np.array_equal(out[keep], t[keep])


def test_repair_times_ignores_later_posts():
    rng = np.random.default_rng(0)
    t = np.sort(rng.integers(0, 10_000, 300))
    t[[40, 120, 200]] += 50_000
    full = repair_times(pl.DataFrame({"id": np.arange(300), "t": t}))["t"].to_numpy()
    for cut in (41, 121, 150, 201):
        part = repair_times(pl.DataFrame({"id": np.arange(cut), "t": t[:cut]}))["t"].to_numpy()
        assert np.array_equal(part, full[:cut])


def test_thread_links_drop_links_to_later_posts():
    links = pl.DataFrame({"id": [1, 2, 3, 4], "parent": [0, 1, 9, 3], "t": [0, 5, 10, 15]})
    out = thread_links(links)
    assert out["parent"].to_list() == [0, 1, 0, 3]
    assert (out["parent"] < out["id"]).all()
    assert out.filter(pl.col("id") == 4)["root_known"].item() is False
    with pytest.raises(ValueError):
        thread_links(pl.concat([links, links.head(1)]))


def test_candidates_use_only_earlier_context():
    story = post(1, title="Copilot review")
    a = post(2, 1, 1, text="It writes decent code")
    b = post(3, 2, 1, text="Nice weather")
    later = post(4, 3, 1, text="LLMs refactor software badly")
    unrelated = post(5, title="Gardening")
    reply = post(6, 5, 5, text="AI code everywhere")
    df = pl.DataFrame([story, a, b, later, unrelated, reply])
    full = select_candidates(df, df)
    assert full["id"].to_list() == [2, 3, 4, 6]  # 3 được giữ nhờ bài cha và tiêu đề, không nhờ 4
    # Xóa mọi thứ đăng sau bài i thì quyết định về các bài tới i không đổi.
    for i in range(1, 7):
        past = df.filter(pl.col("id") <= i)
        cut = select_candidates(past, past)
        assert cut.equals(full.filter(pl.col("id") <= i))


def test_word_lists_have_no_names_born_after_2022():
    future = ["claude", "cursor", "gemini", "windsurf", "devin", "vibe", "agentic", "deepseek"]
    df = pl.DataFrame({"w": future})
    assert not df["w"].str.contains(AI).any()
    assert not df["w"].str.contains(CODE).any()


def test_drop_repeats_keeps_first_and_other_authors():
    long = "AI generated code needs the same review as any other code"
    df = pl.DataFrame(
        {
            "id": [1, 2, 3, 4, 5],
            "t": [1, 2, 3, 4, 5],
            "author": ["a", "a", "b", "a", "a"],
            "text": [long, long.upper(), long, "short", "short"],
        }
    )
    assert drop_repeats(df)["id"].to_list() == [1, 3, 4, 5]
    assert drop_repeats(df.head(3)).equals(drop_repeats(df).head(2))


def test_daily_counts_reports_empty_days():
    got = daily_counts(pl.Series([0, 1, 2 * 86_400]), 0, 4 * 86_400)
    assert got["n"].to_list() == [2, 0, 1, 0]


def test_recall_from_stratified_samples():
    kept, dropped = np.array([1] * 9 + [0]), np.array([1] + [0] * 9)
    point, lo, hi = recall_interval(kept, dropped, 100, 100, seed=0)
    assert point == pytest.approx(0.9)
    assert lo <= point <= hi


def test_committed_labels_carry_no_text():
    labels = pl.read_csv(ROOT / load_config()["topic"]["labels"])
    assert labels["id"].is_unique().all()
    assert set(labels.columns) == {"id", "y", "weight", "batch", "fit_weight"}


def test_topic_model_of_a_period_sees_only_earlier_labels():
    n = 400
    df = pl.DataFrame({"id": range(n), "root": [i // 3 for i in range(n)], "t": range(n)})
    train, held = split_labels(df, start=300, previous=200, replay=2, seed=0)
    assert max(train["t"].max(), held["t"].max()) < 300
    assert not set(train["root"]) & set(held["root"])
    # Đổi hay xóa nhãn từ `start` trở đi thì hai tập không đổi.
    train2, held2 = split_labels(df.filter(pl.col("t") < 300), 300, 200, 2, 0)
    assert train.equals(train2) and held.equals(held2)


def test_each_month_is_scored_by_a_model_trained_before_it():
    periods = load_config()["topic"]["periods"]
    assert period_of("2023-02", periods) == "2023-04"  # quý khởi động
    for month in months("2023-04", "2026-12"):
        assert period_of(month, periods) <= month


def test_stack_weighs_the_informative_score_and_keeps_its_scale():
    rng = np.random.default_rng(0)
    y = rng.integers(0, 2, 2000)
    x = np.column_stack([y * 40 + rng.normal(0, 20, 2000) + 300, rng.normal(0, 0.1, 2000)])
    fit = fit_stack(y, x, np.ones(2000))
    p = apply_stack(x, fit)
    assert p[y == 1].mean() > 0.75 > 0.25 > p[y == 0].mean()
    assert p.mean() == pytest.approx(y.mean(), abs=0.01)
    assert abs(fit["coef"][0] * x[:, 0].std()) > 5 * abs(fit["coef"][1] * x[:, 1].std())


def test_vocabulary_grows_only_from_past_counts():
    old = token_counts(pl.Series(["zorbot writes AI code"] * 8 + ["garden code"] * 8))
    words = expand_vocabulary([old], min_docs=5, min_share=0.6)
    assert "zorbot" in words and "garden" not in words and "code" not in words
    assert expand_vocabulary([], 5, 0.6) == []
    df = pl.DataFrame([post(1, title="Zorbot refactors code")])
    assert select_candidates(df, df).is_empty()
    assert len(select_candidates(df, df, ai_pattern(words))) == 1


def test_poststratify_matches_population_without_future_counts():
    """Tổng trọng số mỗi ô bằng số ứng viên của ô; đổi số đếm kỳ sau không đổi trọng số kỳ trước."""
    labels = pl.DataFrame(
        {"period": [0, 0, 0, 1], "tech_only": [False, False, True, False], "weight": [1.0, 3, 5, 2]}
    )
    population = pl.DataFrame(
        {"period": [0, 0, 1], "tech_only": [False, True, False], "n": [100, 40, 7]}
    )
    w = topic.poststratify(labels, population)
    assert w.to_list() == [25.0, 75.0, 40.0, 7.0]
    later = population.with_columns(n=pl.when(pl.col("period") == 1).then(999).otherwise("n"))
    assert topic.poststratify(labels, later).to_list()[:3] == w.to_list()[:3]


def test_votes_cannot_be_reused_for_another_sample(tmp_path):
    row = {"root_title": "", "parent_text": "", "own": "x"}
    write_batches(pl.DataFrame([row | {"id": 1}, row | {"id": 2}]), tmp_path, 50, 0)
    (tmp_path / "claude_batch_00.csv").write_text("0,1\n1,0\n")
    write_batches(pl.DataFrame([row | {"id": 1}, row | {"id": 2}]), tmp_path, 50, 0)
    with pytest.raises(ValueError, match="mẫu khác"):
        write_batches(pl.DataFrame([row | {"id": 1}, row | {"id": 3}]), tmp_path, 50, 0)


def test_decision_stamp_survives_renumbering_but_not_new_decisions():
    pool = pl.DataFrame({"id": [10, 20, 30], "t": [1, 2, 3], "kept": [True, False, False]})
    stamp = topic_eval.decision_stamp(pool)
    assert stamp == topic_eval.decision_stamp(pool.with_columns(id=pl.Series([0, 1, 2])))
    assert stamp != topic_eval.decision_stamp(pool.with_columns(t=pl.Series([1, 2, 4])))
    assert stamp != topic_eval.decision_stamp(pool.with_columns(kept=pl.lit(True)))


def test_no_model_input_changes_when_later_labels_are_erased(tmp_path, monkeypatch):
    """Đầu–cuối phần học: xóa mọi nhãn từ mốc T thì mọi thứ các kỳ tới T được học vẫn y nguyên."""
    n = 600
    rng = np.random.default_rng(0)
    labels = pl.DataFrame({"id": range(n), "root": range(n), "y": rng.integers(0, 2, n)})
    labels = labels.with_columns(
        t=pl.lit(1_672_531_200) + pl.col("id") * 100_000,  # từ 01/2023, trải khoảng 23 tháng
        weight=pl.lit(1.0),
        own=pl.format("bài {}", "id"),
        parent_text=pl.lit(""),
        root_title=pl.lit(""),
    )
    cfg = load_config()
    periods = ["2023-04", "2023-07", "2024-01", "2024-07"]
    params = cfg["topic"] | {"periods": periods, "models": {}}

    class Fake:
        def __init__(self, spec):
            pass

        def fit(self, df, weight):
            seen.append((df["id"].to_list(), weight.tolist()))
            return self

    def learn(cut, folder):
        paths = cfg["paths"] | {"interim": folder}
        monkeypatch.setattr(topic, "load_config", lambda: cfg | {"topic": params, "paths": paths})
        monkeypatch.setattr(topic, "load_training", lambda _: labels.filter(pl.col("t") < cut))
        seen.clear()
        topic.run_train()
        stacks = json.loads((folder / "topic_model" / "calibration.json").read_text())
        return list(seen), stacks

    seen = []
    monkeypatch.setattr(topic, "Tfidf", Fake)
    monkeypatch.setattr(topic.joblib, "dump", lambda *a, **k: None)
    monkeypatch.setattr(topic, "predict_tfidf", lambda m, d: (d["y"] + d["id"] % 7 / 4).to_numpy())
    cut = topic.month_epoch("2024-01")
    full, stacks = learn(10**11, tmp_path / "a")
    past, stacks_past = learn(cut, tmp_path / "b")
    upto = periods.index("2024-01") + 1
    assert full[:upto] == past[:upto] and full[upto:] != past[upto:]
    assert all(stacks[p] == stacks_past[p] for p in periods[:upto])
    last = [labels["t"][max(ids)] for ids, _ in full]
    assert all(t < topic.month_epoch(p) for t, p in zip(last, periods, strict=True))
