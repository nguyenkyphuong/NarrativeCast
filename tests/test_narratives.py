"""Kho narrative: tất định, không nhìn tương lai, đúng luật sinh, nhập, tách, ngủ."""

import argparse
import json

import numpy as np
import polars as pl
import pytest

from narrativecast.config import load_config
from narrativecast.embed.encode import texts_hash
from narrativecast.narratives import build
from narrativecast.narratives.baselines import Recluster, WarmStart, link
from narrativecast.narratives.build import pair_key, simulate, worth
from narrativecast.narratives.feed import run_store, stability
from narrativecast.narratives.judge import best_claim, cluster_ci, evidence
from narrativecast.narratives.registry import Registry
from narrativecast.narratives.space import DAY, epoch, origins, unit_rows
from narrativecast.narratives.store import Batch, Snapshot, Store, assign, drop_authors
from narrativecast.narratives.verify import parse_claims, shared_batches

T0 = 1_680_480_000  # 03/04/2023
P = load_config()["narratives"]["store"] | {
    "window_days": 28,
    "link_similarity": 0.6,
    "consensus_runs": 3,
    "consensus_sample": 500,
}


def posts(means, n, start, days, seed, noise=0.02, first=0):
    """`n` bài quanh mỗi hướng trong `means`, rải đều theo thời gian, mỗi bài một tác giả."""
    rng = np.random.default_rng(seed)
    z = np.concatenate([m + rng.normal(0, noise, (n, len(m))) for m in means])
    t = np.sort(rng.integers(start, start + days * DAY, len(z)))
    z = unit_rows(z[rng.permutation(len(z))].astype(np.float32))
    i = np.arange(first, first + len(z))
    return Batch(i, t, i * 7 + 1, i % 50, z)


def join(*parts):
    order = np.argsort(np.concatenate([p.t for p in parts]), kind="stable")
    fields = ("id", "t", "author", "root", "z")
    return Batch(*[np.concatenate([getattr(p, f) for p in parts])[order] for f in fields])


class Fixed:
    def __init__(self, batch):
        self.all = batch

    def window(self, start, end):
        a, b = np.searchsorted(self.all.t, [start, end])
        return self.all.take(np.arange(a, b))


AXES = np.eye(40, dtype=np.float32)
START = T0 - 90 * DAY


@pytest.fixture
def world():
    old = posts(AXES[:3], 60, START, 150, seed=1)
    new = posts(AXES[3:4], 40, T0 + 20 * DAY, 40, seed=2, first=10_000)
    return join(old, new)


def times(n=8):
    return [T0 + k * 7 * DAY for k in range(n)]


def same(a: Snapshot, b: Snapshot) -> bool:
    return (
        a.ids.tobytes() == b.ids.tobytes()
        and a.born.tobytes() == b.born.tobytes()
        and a.centers.tobytes() == b.centers.tobytes()
        and a.events == b.events
    )


def test_finds_groups_and_births_new_one_later(world):
    snaps = run_store(Fixed(world), times(), P, START)
    assert len(snaps[0].ids) == 3 and len(snaps[-1].ids) == 4
    assert snaps[-1].born.max() > T0
    assert (snaps[-1].centers @ AXES[3]).max() > 0.95


def test_deleting_or_scrambling_the_future_changes_nothing(world):
    full = run_store(Fixed(world), times(), P, START)
    cut = times()[4]
    past = world.take(world.t < cut)
    noise = posts(-AXES[:6], 30, cut, 60, seed=9, first=50_000)
    for other in (past, join(past, noise)):
        again = run_store(Fixed(other), times()[:5], P, START)
        assert all(same(a, b) for a, b in zip(full, again, strict=False))


def test_store_rejects_future_posts_and_going_back(world):
    store = Store(P)
    with pytest.raises(ValueError, match="từ T trở đi"):
        store.step(T0, world)
    store.step(T0, world.take(world.t < T0))
    with pytest.raises(ValueError, match="tính tiến"):
        store.step(T0, world.take(world.t < T0))
    for method in (Recluster(P, lambda T: 3, 0), WarmStart(P, lambda T: 3, 0)):
        with pytest.raises(ValueError, match="từ T trở đi"):
            method.step(T0, world)


def test_far_and_ambiguous_posts_stay_unmatched():
    c = unit_rows(np.stack([AXES[0], AXES[0] + 0.5 * AXES[1]]))
    middle = unit_rows((c[0] + c[1])[None])
    got = assign(np.vstack([AXES[2:3], middle, AXES[:1]]), c, 0.6, 0.02)
    assert got.tolist() == [-1, -1, 0]


def test_sleeping_item_keeps_its_id_and_wakes():
    a = posts(AXES[:1], 40, START, 60, seed=3)
    b = posts(AXES[:1], 40, T0 + 60 * DAY, 20, seed=4, first=1000)
    c = posts(AXES[1:2], 80, START, 200, seed=5, first=2000)
    snaps = run_store(Fixed(join(a, b, c)), times(12), P, START)
    who = int(snaps[0].assign(AXES[:1])[0])
    assert who >= 0
    assert all(int(s.assign(AXES[:1])[0]) == who for s in snaps)


def test_merge_keeps_older_id_and_needs_shared_posts():
    near = unit_rows((AXES[0] + 0.3 * AXES[1])[None])[0]
    shared = posts([unit_rows((AXES[0] + near)[None])[0]], 40, T0 - 20 * DAY, 20, seed=6)

    def two(batch):
        store = Store(P)
        store.step(T0 - 7 * DAY, batch.take(np.zeros(len(batch), bool)))
        from narrativecast.narratives.store import Narrative

        store.items = [Narrative(0, 1, AXES[0], AXES[0]), Narrative(1, 2, near, near)]
        store.next_id = 2
        store.step(T0, batch)
        return store

    assert two(shared).items[1].merged_into == 0
    assert two(shared.take(np.zeros(len(shared), bool))).items[1].merged_into == 0  # gần như trùng
    P_far = P | {"identical": 0.99}
    apart = Store(P_far)
    from narrativecast.narratives.store import Narrative

    apart.items = [Narrative(0, 1, AXES[0], AXES[0]), Narrative(1, 2, near, near)]
    apart.step(T0, shared.take(np.zeros(len(shared), bool)))
    assert apart.items[1].merged_into is None


def test_dropping_authors_is_fixed_per_author():
    a = np.array([5, 9, 5, 7, 9] * 40)
    keep = drop_authors(a, 1, 0.5)
    assert all(len(set(keep[a == x])) == 1 for x in set(a))
    many = np.arange(4000)
    assert 0.87 < drop_authors(many, 1, 0.1).mean() < 0.93
    assert (drop_authors(many, 1, 0.1) != drop_authors(many, 2, 0.1)).any()


def test_stability_ignores_relabelling_but_reports_coverage():
    a = np.array([0, 0, 1, 1, -1, 2])
    s = stability(a, np.array([7, 7, 3, 3, 3, -1]))
    assert s["ari"] == 1 and s["shared"] == pytest.approx(4 / 6)
    assert s["ari_all"] < 1


def test_link_with_flow_drops_similar_pair_without_shared_posts():
    old = AXES[:2]
    new = unit_rows(np.stack([AXES[0] + 0.1 * AXES[2], AXES[1] + 0.9 * AXES[3]]))
    z = np.vstack([np.repeat(new[:1], 5, 0), np.repeat(AXES[1:2], 9, 0), np.repeat(new[1:], 1, 0)])
    assert set(link(old, new, z, P, flow=False)) == {0, 1}
    z = np.vstack([np.repeat(new[:1], 5, 0), np.repeat(unit_rows((AXES[3])[None]), 5, 0)])
    assert set(link(old, new, z, P, flow=True)) == {0}


def test_evidence_is_past_only_and_one_post_per_author(world):
    snap = run_store(Fixed(world), times(1), P, START)[0]
    past = world.take(world.t < T0)
    past.author[:] = np.arange(len(past)) % 6
    chosen = evidence(snap, past, 4)
    for rows in chosen.values():
        assert len(set(past.author[rows])) == len(rows) <= 4
    with pytest.raises(ValueError, match="trước T"):
        evidence(snap, world, 4)


def test_claim_choice_and_cluster_interval():
    assert best_claim(["a", "b"], ["SD", "SS", "DS", "DS"]) == ("b", 0.75)
    hit = np.array([1, 1, 1, 1, 0, 0, 0, 0.0])
    mean, lo, hi = cluster_ci(hit, np.array([0, 0, 0, 0, 1, 1, 1, 1]))
    assert mean == 0.5 and lo == 0 and hi == 1


def test_claim_choice_prefers_specific_over_always_true():
    claims, own, other = ["quá chung", "riêng", "sai"], [1, 2], [8, 9]
    p = {pair_key("quá chung", i): 0.9 for i in (1, 2, 8, 9)}
    p |= {pair_key("riêng", i): v for i, v in {1: 0.8, 2: 0.8, 8: 0.0, 9: 0.0}.items()}
    p |= {pair_key("sai", i): 0.0 for i in (1, 2, 8, 9)}
    assert claims[worth(claims, own, other, p, 0.5).argmax()] == "riêng"
    assert claims[worth(claims, own, other, p, 0.0).argmax()] == "quá chung"
    with pytest.raises(KeyError):
        worth(["chưa chấm"], own, other, p, 0.5)


def test_claim_is_chosen_with_the_assignment_yardstick(monkeypatch):
    """Câu thắng là câu được `judge` cho qua ngưỡng ở nhiều bài bằng chứng, không phải P(S) cao."""
    births = pl.DataFrame({"narrative": [7], "evidence": [[1, 2, 3]], "background": [[3, 8, 9]]})
    odds = {"hẹp": [26, 26, 10, 0, 0], "đúng": [26, 26, 26, 0, 0], "chung": [30, 30, 30, 30, 30]}
    scored = {
        pair_key(c, i): float(o)
        for c, row in odds.items()
        for i, o in zip([1, 2, 3, 8, 9], row, strict=True)
    }
    monkeypatch.setattr(build, "odds_of", lambda cfg: scored)
    monkeypatch.setattr(
        build, "with_candidates", lambda cfg, b: b.with_columns(claims=pl.Series([list(odds)]))
    )
    v = {"accept": 24.5, "softness": 1.0, "background_weight": 1.0}
    assert build.claims_of({"narratives": {"verifier": v}}, births) == {7: "đúng"}


def test_parse_claims_survives_broken_json():
    assert parse_claims('```json\n["A is good.", "B  is bad.", "A is good."]\n```') == [
        "A is good.",
        "B is bad.",
    ]
    assert parse_claims('["AI writes good code.", "AI is ') == ["AI writes good code."]


def make_registry(centers, claims, first, second):
    reg = Registry.__new__(Registry)
    ids = np.arange(len(centers))
    reg.snapshots = {T0: Snapshot(T0, ids, ids, centers, 0.55, 0.02)}
    reg.claims, reg.odds, reg.second = dict(enumerate(claims)), first, second
    reg.n = {"verifier": {"screen": 2.0, "agree": 5.0}}
    return reg


def test_label_is_nearest_narrative_that_both_models_accept():
    c = unit_rows(np.stack([AXES[0], AXES[0] + 0.4 * AXES[1], AXES[2]]))
    z = np.repeat(AXES[:1], 3, 0)
    batch = Batch(np.array([1, 2, 3]), np.zeros(3), np.arange(3), np.arange(3), z)
    first = {pair_key("a", 1): 3.0, pair_key("a", 2): 3.0, pair_key("a", 3): 1.9}
    first[pair_key("b", 3)] = 9.0  # narrative xa hơn khớp rõ hơn vẫn không được chọn
    second = {pair_key("a", 1): 2.0, pair_key("a", 2): 1.9}  # bài 3 dưới `screen`: không cần hỏi
    reg = make_registry(c, "abc", first, second)
    assert reg.label(T0, batch).tolist() == [0, -1, -1]
    del second[pair_key("a", 2)]
    with pytest.raises(KeyError, match="chưa chấm"):
        reg.label(T0, batch)
    second[pair_key("a", 2)] = 1.9
    del first[pair_key("a", 3)]
    with pytest.raises(KeyError, match="chưa chấm"):
        reg.label(T0, batch)


def test_births_evidence_and_background_come_from_the_window(world):
    params = P | {"evidence": 5, "background": 4}
    snaps, births = simulate(Fixed(world), times(), params, START)
    when = dict(zip(world.id.tolist(), world.t.tolist(), strict=True))
    assert {b["narrative"] for b in births} == set(range(4))
    for b in births:
        assert all(when[i] < b["born"] for i in b["evidence"] + b["background"])
    assert len(snaps) == len(times())


def chance(*parts):
    return int(build.digest(*parts)[:8], 16) / 2**32


def fake_scores(cfg, role, args):
    """Thay GPU: điểm chỉ phụ thuộc (vai, tiêu đề, bài, câu); các vai độc lập với nhau."""
    todo = pl.read_parquet(build.todo_file(cfg, role, args))
    low, span = {"writer": (-2, 4), "judge": (19, 8), "second": (8, 14)}[role]
    odds = [
        [low + span * chance(role, r["title"], r["post"], c) for c in r["claims"]]
        for r in todo.iter_rows(named=True)
    ]
    args.result = build.cache(cfg, "answer")
    pl.DataFrame(
        {
            "i": todo["i"],
            "p_S": [[1.0 if o > 0 else np.exp(o) for o in row] for row in odds],
            "p_O": [[np.exp(-o) if o > 0 else 1.0 for o in row] for row in odds],
            "p_D": [[0.0] * len(row) for row in odds],
        },
        schema_overrides=dict.fromkeys(["p_S", "p_O", "p_D"], pl.List(pl.Float64)),
    ).write_parquet(args.result)
    build.add_scores(cfg, role, args)


def whole_pipeline(cfg, last):
    """Đúng chuỗi lệnh của scripts/s4_full.sh, chỉ thay lời đáp của ba mô hình."""
    build.folder(cfg).mkdir(parents=True)
    args = argparse.Namespace(
        last=last, seeds=[], origins=[], previous=False, limit=0, tail=False, skip=0,
        after_dev=False, role="writer", result=None,
    )  # fmt: skip
    build.do_stores(cfg, args)
    for role in ("writer", "judge"):
        args.role = role
        build.do_groups(cfg, args)
        todo = pl.read_parquet(build.folder(cfg) / "todo_claims.parquet")
        words = [[f"{role} {k} {build.digest(*p)}" for k in range(4)] for p in todo["posts"]]
        answer = build.cache(cfg, "answer")
        pl.DataFrame({"i": todo["i"], "claims": words}).write_parquet(answer)
        build.add_claims(cfg, role, answer)
        build.do_support(cfg, args)
        fake_scores(cfg, role, args)
    for role in ("judge", "second"):
        args.role = role
        build.do_pairs(cfg, args)
        fake_scores(cfg, role, args)
    return Registry(cfg)


CORPUS = load_config()["paths"]["processed"] / "topic.parquet"
UNITS, VECTORS = CORPUS.parent / "units", load_config()["paths"]["embeddings"]


@pytest.mark.slow
@pytest.mark.skipif(
    not (CORPUS.exists() and UNITS.exists() and VECTORS.exists()),
    reason="cần đủ dữ liệu đã xử lý và vector nhúng",
)
@pytest.mark.parametrize("day", ["2023-05-08", "2023-07-03"])
@pytest.mark.parametrize("change", ["delete", "scramble"])
def test_g5_real_corpus_ignores_everything_after_origin(change, day, tmp_path):
    """G5: xóa hoặc xáo trộn mọi bài từ T rồi chạy lại cả chuỗi thật: không đổi một bit.

    Đi qua kho, bài bằng chứng, bài nền, chọn câu, bảng việc, hai mô hình kiểm, lượt gán và C_T.
    """
    cfg = load_config()
    model, kind = cfg["embedding"]["chosen"]["main"].split("/")
    cut = epoch(day)
    months = [f"2023-0{m}" for m in range(1, int(day[6]) + 1)]
    units = pl.read_parquet(CORPUS.parent / "units" / f"{kind}.parquet").filter(
        pl.col("month").is_in(months)
    )
    topic = pl.read_parquet(CORPUS)
    clock = dict(zip(topic["id"], topic["t"], strict=True))
    future = np.array([clock[i] >= cut for i in units["post_id"]])
    source = cfg["paths"]["embeddings"] / model / kind
    x = np.concatenate([np.load(source / f"{m}.npy") for m in months])
    rng = np.random.default_rng(0)
    if change == "delete":
        units, x = units.filter(~future), x[~future]
        topic = topic.filter(pl.col("t") < cut)
    else:  # tráo vector và văn bản giữa các bài tương lai
        rows = np.flatnonzero(future)
        moved = np.arange(len(units))
        moved[rows] = rng.permutation(rows)
        x = x[moved]
        units = units.with_columns(units["hash"][moved].alias("hash"))
        late = np.flatnonzero((topic["t"] >= cut).to_numpy())
        swap = np.arange(len(topic))
        swap[late] = rng.permutation(late)
        topic = topic.with_columns(topic[c][swap].alias(c) for c in ("text", "root_title"))
    fake = cfg | {"paths": cfg["paths"] | {"processed": tmp_path, "embeddings": tmp_path / "emb"}}
    (tmp_path / "units").mkdir()
    out = tmp_path / "emb" / model / kind
    out.mkdir(parents=True)
    topic.write_parquet(tmp_path / "topic.parquet")
    units.write_parquet(tmp_path / "units" / f"{kind}.parquet")
    where = units["month"].to_numpy()
    for m in months:
        part = units.filter(pl.col("month") == m)
        np.save(out / f"{m}.npy", x[where == m])
        meta = json.loads((source / f"{m}.json").read_text())
        meta |= {"n": len(part), "texts_hash": texts_hash(part["hash"])}
        (out / f"{m}.json").write_text(json.dumps(meta))
    full = cfg | {
        "paths": cfg["paths"] | {"processed": tmp_path / "full", "interim": tmp_path / "a"}
    }
    fake["paths"]["interim"] = tmp_path / "b"
    (tmp_path / "full").mkdir()
    for name in ("topic.parquet", "units"):
        (tmp_path / "full" / name).symlink_to((CORPUS.parent / name).resolve())
    real, again = whole_pipeline(full, day), whole_pipeline(fake, day)
    assert real.snapshots.keys() == again.snapshots.keys()
    assert all(same(real.snapshots[T], again.snapshots[T]) for T in real.snapshots)
    assert real.births.equals(again.births) and real.claims == again.claims
    for T in origins(cfg["narratives"]["first_origin"], day):
        assert real.candidates(T) == again.candidates(T)
        old = [r.assign(T, T - 28 * DAY, T) for r in (real, again)]
        assert old[0].equals(old[1])
    assert len(real.candidates(cut)) >= 3
    # Phép thử có nghĩa: mô hình thứ hai thật sự loại bài, và phần tương lai thật sự đã đổi.
    v = cfg["narratives"]["verifier"]
    passed = [k for k, o in real.odds.items() if o >= v["screen"] and k in real.second]
    share = np.mean([real.odds[k] + real.second[k] >= v["agree"] for k in passed])
    assert 0.1 < share < 0.9
    ahead = [r.assign(cut, cut, cut + 14 * DAY) for r in (real, again)]
    assert not ahead[0].equals(ahead[1])


def test_shared_batches_respect_memory_after_padding():
    rng = np.random.default_rng(0)
    length, copies = rng.integers(200, 900, 500), rng.integers(1, 13, 500)
    lots = list(shared_batches(length, copies, 9000))
    assert sorted(np.concatenate(lots).tolist()) == list(range(500))
    for rows in lots:
        assert len(rows) == 1 or length[rows].max() * copies[rows].sum() <= 9000
