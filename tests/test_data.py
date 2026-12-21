"""Kiểm tra khâu dữ liệu: băm tác giả, thread, sửa giờ, làm sạch, và luật chỉ nhìn về trước."""

import numpy as np
import polars as pl
import pytest

from narrativecast.config import load_config
from narrativecast.data.candidates import AI, CODE, select_candidates
from narrativecast.data.clean import clean_text, find_roots, repair_times, split_quotes
from narrativecast.data.download import RAW_COLUMNS, content_hash, hash_authors, months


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
    assert abs(out[50] - t[50]) <= 20
    keep = np.arange(100) != 50
    assert np.array_equal(out[keep], t[keep])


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


def test_label_period_ends_before_first_train_origin():
    cfg = load_config()
    assert cfg["topic"]["label_end_epoch"] <= 1680480000  # 03/04/2023, origin train đầu tiên
