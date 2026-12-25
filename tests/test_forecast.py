"""S5: nhãn, ứng viên, null, cuốn chiếu và chỉ số."""

import numpy as np
import polars as pl
import pytest

from narrativecast.config import load_config
from narrativecast.forecast import features, labels, models, null, panel, report, run, score
from narrativecast.narratives.space import DAY, epoch

CFG = load_config()
RULE = CFG["forecast"]
T0 = epoch("2024-01-01")


def world(seed=0, weeks=20, topics=12):
    """Panel giả: mỗi narrative có cường độ riêng; đủ origin để có lịch sử và h = 28."""
    rng = np.random.default_rng(seed)
    start, days = T0 - 28 * DAY, 7 * weeks + 56
    n = days * 12
    post = pl.DataFrame(
        {
            "post_id": np.arange(n),
            "t": np.sort(rng.integers(start, start + days * DAY, n)),
            "author": rng.integers(0, 900, n),
            "root": rng.integers(0, 500, n),
            "near": rng.choice(topics, n, p=np.arange(1, topics + 1) / (topics * (topics + 1) / 2)),
        }
    ).with_columns(narrative=pl.when(pl.Series(rng.random(n) < 0.3)).then("near").otherwise(-1))
    times = [T0 + 7 * k * DAY for k in range(weeks)]
    rows = [
        post.filter(pl.col("t") >= T - 28 * DAY, pl.col("t") < T + 28 * DAY).select(
            pl.lit(T).alias("T"), pl.all()
        )
        for T in times
    ]
    alive = [
        pl.DataFrame({"T": [T] * topics, "narrative": range(topics), "born": [T0] * topics})
        for T in times
    ]
    return pl.concat(rows), pl.concat(alive)


def test_ties_share_a_rank_and_floor_applies():
    a = np.array([9, 8, 7, 6, 5, 5, 5, 4])
    got = labels.prominent(a, np.full(8, 3), 5, (5, 3))
    assert got.tolist() == [True] * 7 + [False]
    assert not labels.prominent(a, np.full(8, 2), 5, (5, 3)).any()


def test_candidates_need_two_authors_and_no_current_prominence():
    a = np.array([20, 19, 18, 17, 16, 15, 2, 1, 0])
    got = labels.candidates(a, np.full(9, 5), RULE)
    assert got.tolist() == [False] * 5 + [True, True, False, False]


def test_distinct_counts_people_not_posts():
    k, who = np.array([0, 0, 0, 1, -1]), np.array([5, 5, 6, 5, 7])
    assert labels.distinct(k, who, 3).tolist() == [2, 1, 0]


@pytest.mark.parametrize("change", ["delete", "scramble"])
def test_features_ignore_everything_from_origin_on(change):
    rows, alive = world()
    T = T0 + 12 * 7 * DAY
    future = pl.col("t") >= T
    if change == "delete":
        other = rows.filter(~future)
    else:
        other = rows.with_columns(
            narrative=pl.when(future).then(3).otherwise("narrative"),
            author=pl.when(future).then(pl.col("author") + 10_000).otherwise("author"),
        )
    a, b = labels.Views(rows, alive), labels.Views(other, alive)
    assert features.at(a, T, RULE).equals(features.at(b, T, RULE))
    ids = np.arange(12)
    assert np.array_equal(features.daily(a, T, ids), features.daily(b, T, ids))


def test_label_uses_the_future_and_every_post_once():
    rows, alive = world()
    views, T = labels.Views(rows, alive), T0 + 12 * 7 * DAY
    v = views.full(T, 28)
    assert v.t.max() >= T + 21 * DAY and v.t.max() < T + 28 * DAY
    posts = rows.unique("post_id").filter(pl.col("t") >= T - 28 * DAY, pl.col("t") < T + 28 * DAY)
    assert len(v.t) == len(posts)
    short = views.full(T, 7)
    got = labels.label(short, 7, RULE)
    assert got["future"].sum() > 0 and not (got["y"] & ~got["candidate"]).any()
    assert not (got["strict"] & ~got["y"]).any()


def test_origins_whose_horizon_crosses_the_limit_are_dropped():
    times = [T0 + 7 * k * DAY for k in range(10)]
    limit = times[-1]
    for h in (7, 14, 28):
        kept = labels.origins_with_labels(times, h, limit)
        assert max(kept) + h * DAY <= limit and len(kept) == 10 - h // 7


def test_walk_forward_learns_only_matured_labels():
    d = pl.DataFrame({"T": [T0 + 7 * k * DAY for k in range(8)], "y": [True] * 8}).with_columns(
        narrative=pl.lit(1)
    )
    for h in (7, 14, 28):

        def check(past, now, h=h):
            assert (past["T"] + h * DAY <= now["T"][0]).all()
            assert len(past) == (now["T"][0] - T0) // (7 * DAY) - h // 7 + 1
            return np.zeros(len(now))

        assert len(run.forward(d, h, 5, check)) == 3


def test_null_keeps_threads_whole_and_forward_keeps_candidates():
    views = labels.Views(*world())
    v = views.full(T0 + 12 * 7 * DAY, 14)
    seg, size = null.segments(v)
    late = v.t >= v.T
    assert all(len(set(late[seg == s])) == 1 for s in range(0, len(size), 25))
    rng, real = np.random.default_rng(0), labels.label(v, 14, RULE)
    got = null.forward(v, 14, RULE, rng)
    assert np.array_equal(got["candidate"], real["candidate"])
    assert abs(got["future"].sum() / max(real["future"].sum(), 1) - 1) < 0.5


def test_metrics_match_sklearn_and_ignore_row_order():
    from sklearn.metrics import average_precision_score, roc_auc_score

    rng = np.random.default_rng(0)
    y, s = rng.random(300) < 0.1, rng.integers(0, 20, 300).astype(float)
    assert score.ap(y, s) == pytest.approx(average_precision_score(y, s))
    assert score.auc(y, s) == pytest.approx(roc_auc_score(y, s))
    week, o = np.repeat(np.arange(30), 10), rng.permutation(300)
    a = score.precision_at(y, s, week)
    assert a == pytest.approx(score.precision_at(y[o], s[o], week[o]))


def test_block_draws_are_consecutive_weeks():
    week = np.repeat(np.arange(12) * 7 * DAY, 3)
    for rows, _ in score.draws(week, 4, 20, 0):
        w = week[rows][::3] // (7 * DAY)
        assert len(rows) == 36 and all((np.diff(w[i : i + 4]) % 12 == 1).all() for i in (0, 4, 8))


def test_test_period_is_refused(tmp_path, monkeypatch):
    monkeypatch.setattr(panel, "ROOT", tmp_path)  # thư mục không có configs/s6_lock.json
    for stage in ("test", "all"):
        with pytest.raises(ValueError):
            panel.limit_of(CFG, stage)
    assert panel.limit_of(CFG, "val") <= epoch("2026-01-01")
    rows = pl.DataFrame({"t": [epoch("2026-01-01")]})
    cfg = CFG | {"paths": CFG["paths"] | {"processed": str(tmp_path)}}
    (tmp_path / "forecast").mkdir()
    for name in ("panel", "alive"):
        rows.write_parquet(panel.file_of(cfg, "val", name))
    with pytest.raises(ValueError):
        panel.load(cfg, "val")


@pytest.mark.parametrize("h", [7, 14, 28])
def test_plain_scores_are_finite(h):
    x = features.at(labels.Views(*world()), T0 + 14 * 7 * DAY, RULE)
    for fn in models.PLAIN.values():
        s = fn(x, h, CFG)
        assert s.shape == (len(x),) and np.isfinite(s).all()


def test_nested_choice_uses_only_matured_scores():
    """Cấu hình thứ hai chỉ tốt ở tuần cuối: không được chọn trước khi các tuần đó chín."""
    y = np.tile([True, True, False, False], 10)
    base = pl.DataFrame({"T": np.repeat([T0 + 7 * k * DAY for k in range(10)], 4), "y": y})
    base = base.with_columns(narrative=pl.Series(np.tile(range(4), 10)))
    good, bad = np.where(y, 1.0, 0.0), np.where(y, 0.0, 1.0)
    early = np.arange(40) < 20
    a = base.with_columns(s=pl.Series(np.where(early, good, bad)))
    b = base.with_columns(s=pl.Series(np.where(early, bad, good)))
    got = run.nested([a, b], 14)
    at = got.filter(pl.col("T") == T0 + 6 * 7 * DAY)
    assert at["s"].to_list() == a.filter(pl.col("T") == at["T"][0])["s"].to_list()


def test_null_volume_is_unbiased():
    rng = np.random.default_rng(0)
    size = rng.integers(1, 60, 200)
    got = []
    for _ in range(400):
        s = size[rng.permutation(200)]
        got.append(s[null.upto(s, 900)].sum())
    assert abs(np.mean(got) / 900 - 1) < 0.03


def test_panel_without_full_horizon_is_refused(tmp_path):
    cfg = CFG | {"paths": CFG["paths"] | {"processed": str(tmp_path)}}
    (tmp_path / "forecast").mkdir()
    rows, alive = world()
    alive.write_parquet(panel.file_of(cfg, "train", "alive"))
    rows.write_parquet(panel.file_of(cfg, "train", "panel"))
    panel.load(cfg, "train")
    short = rows.filter(pl.col("t") < pl.col("T") + 14 * DAY)
    short.write_parquet(panel.file_of(cfg, "train", "panel"))
    with pytest.raises(ValueError, match="panel cũ"):
        panel.load(cfg, "train")


@pytest.mark.parametrize("h", [7, 28])
def test_predictions_ignore_everything_from_origin_on(h):
    """G5 tới tận dự đoán: dựng lại nhãn, đặc trưng và bộ học khi tương lai của T bị phá."""
    rows, alive = world(weeks=16)
    T = T0 + 14 * 7 * DAY
    broken = rows.filter(pl.col("T") <= T).with_columns(
        narrative=pl.when(pl.col("t") >= T).then(3).otherwise("narrative"),
        author=pl.when(pl.col("t") >= T).then(pl.col("author") + 10_000).otherwise("author"),
    )

    def predict(rows):
        views, parts = labels.Views(rows, alive.filter(pl.col("T") <= T)), []
        for t in (u for u in views.times if u + h * DAY <= T or u == T):
            v = views.full(t, h)
            got = labels.label(v, h, RULE)
            y = pl.DataFrame(
                {"narrative": v.ids[got["candidate"]], "y": got["y"][got["candidate"]]}
            )
            parts.append(features.at(views, t, RULE).join(y, on="narrative").sort("narrative"))
        d = pl.concat(parts)
        now, past = d.filter(pl.col("T") == T), d.filter(pl.col("T") < T)
        out = [fn(now, h, CFG) for fn in models.PLAIN.values()]
        assert past["y"].sum() >= 5
        for name, setting in (("logistic", 0.1), ("boosting", [2, 50])):
            out.append(run.learner(name, setting, features.TIERS["TX"], 0)(past, now))
        return out

    for a, b in zip(predict(rows), predict(broken), strict=True):
        assert np.array_equal(a, b)


def test_shuffle_p_is_calibrated_when_labels_and_scores_persist():
    """Nhãn và điểm độc lập nhưng cùng kéo dài nhiều tuần: p < 0,05 chỉ khoảng 5% số lần."""
    rng, weeks, n, hits = np.random.default_rng(0), 24, 15, 0
    week, who = np.repeat(np.arange(weeks), n), np.tile(np.arange(n), weeks)
    for k in range(120):
        y = np.tile(rng.permutation(n) < 2, weeks)
        s = np.tile(rng.normal(size=n), weeks) + rng.normal(size=weeks * n) * 0.3
        hits += score.within_week_p(y, s, week, who, 99, k)[0] < 0.05
    assert hits / 120 < 0.11


def test_stale_scores_are_refused(tmp_path):
    cfg = CFG | {"paths": CFG["paths"] | {"processed": str(tmp_path)}}
    (tmp_path / "forecast").mkdir()
    y = pl.DataFrame({"T": [1, 1, 2], "narrative": [1, 2, 1], "y": [True, False, False]})
    y.with_columns(h=pl.lit(28)).write_parquet(panel.file_of(cfg, "train", "y"))
    for step in report.STEPS:
        d = y.with_columns(s=pl.lit(0.5), method=pl.lit(step), h=pl.lit(28))
        d.write_parquet(panel.file_of(cfg, "train", f"s_{step}"))
    assert len(report.scores(cfg, "train")) == 12
    d.with_columns(y=~pl.col("y")).write_parquet(panel.file_of(cfg, "train", "s_chronos"))
    with pytest.raises(ValueError):
        report.scores(cfg, "train")
