"""Bộ gán độc lập: chỉ thay kết quả tương lai, không đổi ứng viên, không đọc ngoài [T, T+h)."""

import numpy as np
import polars as pl
import pytest

from narrativecast.config import load_config
from narrativecast.forecast import labels
from narrativecast.forecast import second_opinion as so
from narrativecast.narratives.space import DAY, epoch

CFG = load_config()
RULE = CFG["forecast"]
T0 = epoch("2024-01-01")
LIMIT = T0 + 80 * DAY


def world(seed=0, weeks=6, topics=12):
    rng = np.random.default_rng(seed)
    start = T0 - 28 * DAY
    n = 3000
    share = np.arange(1, topics + 1) / (topics * (topics + 1) / 2)
    post = pl.DataFrame(
        {
            "post_id": np.arange(n),
            "t": np.sort(rng.integers(start, LIMIT, n)),
            "author": rng.integers(0, 400, n),
            "root": rng.integers(0, 300, n),
            "near": rng.choice(topics, n, p=share),
            "second": np.where(rng.random(n) < 0.3, rng.choice(topics, n, p=share[::-1]), -1),
        }
    ).with_columns(narrative=pl.when(pl.Series(rng.random(n) < 0.3)).then("near").otherwise(-1))
    times = [T0 + 7 * k * DAY for k in range(weeks)]
    rows = [
        post.filter(pl.col("t").is_between(T - 28 * DAY, T + 28 * DAY, closed="left")).select(
            pl.lit(T).alias("T"), pl.all()
        )
        for T in times
    ]
    alive = pl.DataFrame(
        [{"T": T, "narrative": i, "born": T0} for T in times for i in range(topics)]
    )
    return pl.concat(rows), alive


def main_labels(panel, alive, h):
    """Nhãn chính tính thẳng bằng `labels.label`, không qua mã đang được kiểm."""
    views, out = labels.Views(panel, alive), []
    for T in labels.origins_with_labels(views.times, h, LIMIT):
        v = views.full(T, h)
        got = labels.label(v, h, RULE)
        c = got["candidate"]
        out += [(T, int(i), bool(y)) for i, y in zip(v.ids[c], got["y"][c], strict=True)]
    return out


@pytest.mark.parametrize("h", RULE["horizons"])
def test_candidates_stay_and_outcomes_come_from_the_second_assigner(h):
    panel, alive = world()
    got = so.relabel(panel, alive, h, LIMIT, RULE)
    first = main_labels(panel, alive, h)
    assert got.select("T", "narrative").rows() == [r[:2] for r in first]
    assert got["y2"].to_list() != [r[2] for r in first]
    same = so.relabel(panel.with_columns(second="narrative"), alive, h, LIMIT, RULE)
    assert same.rows() == first


@pytest.mark.parametrize("h", RULE["horizons"])
def test_only_posts_inside_the_horizon_matter(h):
    panel, alive = world()
    base = so.relabel(panel, alive, h, LIMIT, RULE)
    assert base["y2"].any()
    inside = pl.col("t").is_between(pl.col("T"), pl.col("T") + h * DAY, closed="left")
    noisy = panel.with_columns(
        second=pl.when(inside).then("second").otherwise(0),
        author=pl.when(pl.col("t") >= pl.col("T") + h * DAY)
        .then(pl.col("author") + 9999)
        .otherwise("author"),
    )
    assert so.relabel(noisy, alive, h, LIMIT, RULE).equals(base)
    empty = panel.with_columns(second=pl.when(inside).then(-1).otherwise("second"))
    assert not so.relabel(empty, alive, h, LIMIT, RULE)["y2"].any()


def test_main_assignment_of_future_posts_is_never_read():
    panel, alive = world()
    base = so.relabel(panel, alive, 28, LIMIT, RULE)
    other = panel.with_columns(
        narrative=pl.when(pl.col("t") >= pl.col("T")).then(3).otherwise("narrative")
    )
    assert so.relabel(other, alive, 28, LIMIT, RULE).equals(base)


def test_limit_drops_unripe_origins_and_rejects_later_posts():
    panel, alive = world()
    got = so.relabel(panel, alive, 28, LIMIT, RULE)
    assert got["T"].max() + 28 * DAY <= LIMIT
    with pytest.raises(ValueError):
        so.relabel(panel, alive, 28, int(panel["t"].max()), RULE)


def test_top_rows_and_decide():
    sim = np.array([[0.1, 0.9, 0.5], [0.2, 0.1, 0.0]])
    assert so.top_rows(sim, 2).tolist() == [[1, 2], [0, 1]]
    odds = np.array([[0.1, 2.0], [-1.0, -2.0], [3.0, 3.0]])
    assert so.decide(np.array([[7, 8], [5, 6], [1, 2]]), odds, 0.0).tolist() == [8, -1, 1]
    assert so.top_rows(sim[:, :1], 2).shape == (2, 1)


def test_todo_and_add_round_trip(monkeypatch, tmp_path):
    monkeypatch.setattr(so, "work", lambda cfg: tmp_path)
    monkeypatch.setattr(so, "texts", lambda cfg, ids, end: {i: ("t", "x") for i in ids})
    monkeypatch.setattr(so, "wanted", lambda *a: (None, {5: ["a", "b"], 6: ["a"]}))
    so.run_todo(CFG, "test")
    sent = pl.read_parquet(tmp_path / "todo_test.parquet")
    p = [[1 / 3] * len(c) for c in sent["claims"]]
    got = sent.select("i").with_columns(p_S=pl.Series(p), p_O=pl.Series(p), p_D=pl.Series(p))
    files = [tmp_path / "r0.parquet", tmp_path / "r1.parquet"]
    for k, f in enumerate(files):
        got.gather_every(2, k).write_parquet(f)
    so.run_add(CFG, "test", "nemo", *files)
    known = so.scores(CFG, "nemo")
    assert set(known) == {so.pair_key(c, i) for c, i in (("a", 5), ("b", 5), ("a", 6))}
    assert np.allclose(list(known.values()), -np.log(2))
    got.head(1).write_parquet(tmp_path / "r.parquet")
    with pytest.raises(ValueError):
        so.run_add(CFG, "test", "nemo", tmp_path / "r.parquet")


def test_missing_scores_raise(monkeypatch):
    class Find:
        class reg:
            claims = {1: "a"}

        def posts(self, ids, start, end):
            return np.zeros((len(ids), 1))

        def pick(self, T, z):
            return np.ones((len(z), 1), dtype=int)

    rows = pl.DataFrame({"T": [T0], "post_id": [5], "t": [T0 + 1]})
    monkeypatch.setattr(so, "scores", lambda cfg: {})
    with pytest.raises(KeyError):
        so.attach(CFG, rows, Find())
    known = {so.pair_key("a", 5): so.CHOICE["limit"] + 1}
    monkeypatch.setattr(so, "scores", lambda cfg: known)
    assert so.attach(CFG, rows, Find())["second"].to_list() == [1]


def test_picks_do_not_depend_on_batching():
    rng = np.random.default_rng(0)
    z, c = (rng.normal(size=(n, 384)) for n in (400, 60))
    z, c = (
        (x / np.linalg.norm(x, axis=1)[:, None]).astype(np.float16).astype(np.float32)
        for x in (z, c)
    )

    class Reg:
        snapshots = {T0: type("S", (), {"ids": np.arange(60)})}

    find = so.Finder(CFG, reg=Reg())
    find.__dict__["claims"] = dict(enumerate(c))
    whole = z.astype(np.float64) @ c.astype(np.float64).T
    alone = np.stack([[float(np.dot(a.astype(float), b.astype(float))) for b in c] for a in z[:40]])
    assert np.array_equal(whole[:40], alone)
    parts = np.concatenate([find.pick(T0, z[k : k + 7]) for k in range(0, 400, 7)])
    assert np.array_equal(find.pick(T0, z), parts)
