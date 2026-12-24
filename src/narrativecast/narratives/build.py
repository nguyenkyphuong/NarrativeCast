"""Dựng kho narrative qua các origin và chuẩn bị việc cho mô hình kiểm.

Thứ tự (GPU: verify.py): `stores` hình học → `groups` → [GPU viết câu ứng viên] → `support` → [GPU
chấm bằng chứng và bài nền để chọn câu] → `pairs` → [GPU chấm bài cần gán] → `pairs --role second`
→ [mô hình lớn hơn chấm lại các bài `judge` đã cho qua].
Câu và điểm được cache theo nội dung (bằng chứng, bài, câu), nên chạy lại chỉ tính phần mới, và
điểm của một cặp không phụ thuộc vào việc các bài khác có tồn tại hay không.

Chạy: python -m narrativecast.narratives.build stores --last 2025-06-30 --seeds 1 2
      python -m narrativecast.narratives.build groups          # nhóm bằng chứng chưa có câu
      python -m narrativecast.narratives.build support         # cặp để chọn câu cho từng nhóm
      python -m narrativecast.narratives.build add-claims <kết quả GPU>
      python -m narrativecast.narratives.build pairs --origins 2023-10-02 ...
      python -m narrativecast.narratives.build add-scores <kết quả GPU>
"""

from __future__ import annotations

import argparse
import fcntl
import hashlib
import json
import pickle
import time
from pathlib import Path

import numpy as np
import polars as pl

from narrativecast.config import ROOT, load_config
from narrativecast.narratives.feed import Feed
from narrativecast.narratives.judge import evidence
from narrativecast.narratives.space import DAY, LABELS, Space, epoch, folder, origins
from narrativecast.narratives.store import Batch, Snapshot, Store, drop_authors


def digest(*parts: object) -> str:
    return hashlib.sha256("\x1f".join(map(str, parts)).encode()).hexdigest()[:20]


def settings(cfg: dict) -> dict:
    n = cfg["narratives"]
    return n["store"] | {"window_days": n["window_days"]}


def run_dir(cfg: dict, seed: int | None) -> Path:
    return Path(cfg["paths"]["processed"]) / "registry" / ("main" if seed is None else f"s{seed}")


def background(ids: np.ndarray, T: int, size: int) -> list[int]:
    """Bài nền của tuần T: rút giả ngẫu nhiên theo mã băm từ chính cửa sổ kho đã thấy."""
    return sorted(ids.tolist(), key=lambda i: digest(T, i))[:size]


def simulate(feed, times: list[int], p: dict, start: int, seed: int | None = None):
    """(snapshot từng origin, bằng chứng lúc sinh). Mỗi bước chỉ thấy cửa sổ kết thúc ở T."""
    store, snaps, births = Store(p), [], []
    for k, T in enumerate(times):
        batch: Batch = feed.window(start if k == 0 else T - p["window_days"] * DAY, T)
        if seed is not None:
            batch = batch.take(drop_authors(batch.author, seed, p["drop_share"]))
        snap: Snapshot = store.step(T, batch)
        snaps.append(snap)
        new = {e[1] for e in snap.events if e[0] == "birth"}
        for i, rows in evidence(snap, batch, p["evidence"]).items():
            if i in new:
                births.append(
                    {
                        "narrative": i,
                        "born": T,
                        "evidence": batch.id[rows].tolist(),
                        "background": background(batch.id, T, p["background"]),
                    }
                )
    return snaps, births


def texts(cfg: dict, ids: set[int], end: int) -> dict[int, tuple[str, str]]:
    """id → (tiêu đề thread, văn bản), chỉ cho bài đăng trước `end`."""
    path = Path(cfg["paths"]["processed"]) / "topic.parquet"
    rows = pl.scan_parquet(path).filter(pl.col("t") < end, pl.col("id").is_in(list(ids)))
    got = {i: (t or "", x) for i, t, x in rows.select("id", "root_title", "text").collect().rows()}
    if missing := len(ids) - len(got):
        raise ValueError(f"{missing} bài không có trong tập trước mốc")
    return got


def save_run(cfg: dict, seed: int | None, snaps: list[Snapshot], births: list[dict]) -> None:
    out = run_dir(cfg, seed)
    out.mkdir(parents=True, exist_ok=True)
    (out / "snapshots.pkl").write_bytes(pickle.dumps(snaps))
    table = pl.DataFrame(births).with_columns(
        key=pl.col("evidence").map_elements(lambda e: digest(*e), return_dtype=pl.String)
    )
    table.write_parquet(out / "births.parquet")


def load_run(cfg: dict, seed: int | None = None) -> tuple[dict[int, Snapshot], pl.DataFrame]:
    out = run_dir(cfg, seed)
    snaps = pickle.loads((out / "snapshots.pkl").read_bytes())
    return {s.T: s for s in snaps}, pl.read_parquet(out / "births.parquet")


def cache(cfg: dict, name: str) -> Path:
    return folder(cfg) / f"{name}.parquet"


def read_cache(cfg: dict, name: str, schema: dict) -> pl.DataFrame:
    path = cache(cfg, name)
    return pl.read_parquet(path) if path.exists() else pl.DataFrame(schema=schema)


ASK = 12
LOCK = ROOT / "configs" / "s4_lock.json"
CLAIMS = {"key": pl.String, "claims": pl.List(pl.String)}
SCORES = {"pair": pl.String, "p_S": pl.Float64, "p_O": pl.Float64, "p_D": pl.Float64}


def score_file(cfg: dict, role: str) -> str:
    """Cache điểm: `writer` xếp câu, `judge` và `second` kiểm bài; mỗi mô hình một thang điểm."""
    v = cfg["narratives"]["verifier"]
    bits = f"_{v['judge_bits']}bit" if role != "writer" and v["judge_bits"] else ""
    return "scores_" + v[role].split("@")[0].split("/")[-1] + bits


def claim_file(cfg: dict, role: str) -> str:
    return "claims" if role == "writer" else score_file(cfg, role).replace("scores", "claims")


def odds_of(cfg: dict, role: str = "judge") -> dict[str, float]:
    """Log-odds của "khẳng định" theo `role`. P(S) dồn sát 1 nên ngưỡng phải đặt trên thang này."""
    table = read_cache(cfg, score_file(cfg, role), SCORES)
    p_s, other = table["p_S"].to_numpy(), table["p_O"].to_numpy() + table["p_D"].to_numpy()
    odds = np.log(np.maximum(p_s, 1e-12)) - np.log(np.maximum(other, 1e-12))
    return dict(zip(table["pair"], odds.tolist(), strict=True))


def scores_of(cfg: dict) -> dict[str, float]:
    table = read_cache(cfg, score_file(cfg, "writer"), SCORES)
    return dict(zip(table["pair"], table["p_S"], strict=True))


def with_candidates(cfg: dict, births: pl.DataFrame) -> pl.DataFrame:
    """Câu ứng viên của mỗi narrative: các câu 8B viết được 8B xếp đầu, rồi các câu 14B viết."""
    table = births
    for role in ("writer", "judge"):
        got = read_cache(cfg, claim_file(cfg, role), CLAIMS).rename({"claims": role})
        table = table.join(got, on="key", how="left", maintain_order="left")
        if missing := table[role].null_count():
            raise ValueError(f"{missing} narrative chưa có câu ứng viên của {role}")
    p_s, v = scores_of(cfg), cfg["narratives"]["verifier"]
    lists = []
    for r in table.iter_rows(named=True):
        value = worth(r["writer"], *grounds(r), p_s, v["background_weight"])
        first = [r["writer"][k] for k in np.argsort(-value, kind="stable")[: v["shortlist"]]]
        lists.append(list(dict.fromkeys(first + r["judge"])))
    return table.drop("writer", "judge").with_columns(claims=pl.Series(lists))


def grounds(row: dict) -> tuple[list[int], list[int]]:
    """(bài bằng chứng, bài nền không trùng bằng chứng)."""
    own = set(row["evidence"])
    return row["evidence"], [i for i in row["background"] if i not in own]


def worth(claims: list[str], own: list[int], other: list[int], p: dict, weight: float):
    """Mức các bài bằng chứng đỡ câu, trừ phần câu cũng đúng với bài bất kỳ (câu quá chung)."""

    def mean(claim: str, posts: list[int]) -> float:
        return float(np.mean([p[pair_key(claim, i)] for i in posts])) if posts else 0.0

    return np.array([mean(c, own) - weight * mean(c, other) for c in claims])


def claims_of(cfg: dict, births: pl.DataFrame) -> dict[int, str]:
    """Mã narrative → câu mệnh đề, chọn một lần lúc sinh từ bài đăng trước đó.

    Chọn bằng đúng thước sẽ dùng để gán: tỉ lệ bài bằng chứng mà `judge` cho qua ngưỡng `accept`
    (làm mềm để phân biệt các câu ngang nhau), trừ tỉ lệ bài nền được cho qua.
    """
    v = cfg["narratives"]["verifier"]
    passed = {
        k: 1 / (1 + float(np.exp(np.clip((v["accept"] - o) / v["softness"], -50, 50))))
        for k, o in odds_of(cfg).items()
    }
    return {
        r["narrative"]: r["claims"][
            int(np.argmax(worth(r["claims"], *grounds(r), passed, v["background_weight"])))
        ]
        for r in with_candidates(cfg, births).iter_rows(named=True)
    }


def pair_key(claim: str, post_id: int) -> str:
    return digest(claim, post_id)


def run_seeds(args: argparse.Namespace) -> list[int | None]:
    return [None, *args.seeds]


def do_stores(cfg: dict, args: argparse.Namespace) -> None:
    n, p = cfg["narratives"], settings(cfg)
    times = origins(n["first_origin"], args.last)
    feed = Feed(Space(cfg), after_dev=args.after_dev)
    for seed in run_seeds(args):
        start = time.time()
        snaps, births = simulate(feed, times, p, cfg["data"]["start_epoch"], seed)
        save_run(cfg, seed, snaps, births)
        print(
            f"{run_dir(cfg, seed).name}: {len(times)} origin, {len(births)} lượt sinh, "
            f"{len(snaps[-1].ids)} còn sống, {time.time() - start:.0f} giây",
            flush=True,
        )


def do_groups(cfg: dict, args: argparse.Namespace) -> None:
    known = set(read_cache(cfg, claim_file(cfg, args.role), CLAIMS)["key"])
    births = pl.concat([load_run(cfg, s)[1] for s in run_seeds(args)]).unique("key").sort("key")
    todo = births.filter(~pl.col("key").is_in(list(known)))
    ids = {i for e in todo["evidence"] for i in e}
    text = texts(cfg, ids, int(todo["born"].max() or 0)) if len(todo) else {}
    table = pl.DataFrame(
        {
            "i": range(len(todo)),
            "key": todo["key"],
            "posts": [[text[i][1][:600] for i in e] for e in todo["evidence"]],
        }
    )
    table.write_parquet(folder(cfg) / "todo_claims.parquet")
    print("nhóm cần đặt câu:", len(table))


def fingerprint(cfg: dict) -> dict[str, str]:
    """Mã băm của mọi thứ quyết định lượt gán; luật `prominent` do S5 khóa."""
    n = cfg["narratives"]
    rules = {k: n[k] for k in ("first_origin", "window_days", "claim", "store", "verifier")}
    rules["active_authors"] = n["active_authors"]
    rules |= {"embedding": cfg["embedding"], "start": cfg["data"]["start_epoch"]}
    names = {claim_file(cfg, r) for r in ("writer", "judge")}
    names |= {score_file(cfg, r) for r in ("writer", "judge", "second")}
    files = [cache(cfg, name) for name in sorted(names)]
    files += [run_dir(cfg, None) / f for f in ("snapshots.pkl", "births.parquet")]
    files += [LABELS, Path(cfg["paths"]["processed"]) / "topic.parquet"]
    out = {"rules": hashlib.sha256(json.dumps(rules, sort_keys=True).encode()).hexdigest()}
    return out | {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in files}


def check_lock(cfg: dict) -> None:
    """Sau 06/2025 chỉ được dùng đúng kho đã khóa ở cuối S4 (04_design.md §9)."""
    if not LOCK.exists() or json.loads(LOCK.read_text()) != fingerprint(cfg):
        raise ValueError("kho, điểm hoặc luật gán khác bản đã khóa ở configs/s4_lock.json")


def do_lock(cfg: dict, args: argparse.Namespace) -> None:
    if LOCK.exists():
        raise ValueError("kho đã khóa; muốn khóa lại phải tự xóa tệp và ghi lý do vào DECISIONS")
    LOCK.write_text(json.dumps(fingerprint(cfg), indent=1) + "\n")
    print("đã khóa:", LOCK.name)


def windows(cfg: dict, args: argparse.Namespace) -> list[tuple[int, int, int]]:
    n = cfg["narratives"]
    ahead = max(n["horizons"]) * DAY
    limit = cfg["data"]["end_epoch" if args.after_dev else "dev_end_epoch"]
    days = [epoch(d) for d in args.origins] or origins(n["first_origin"], args.last)
    back = n["window_days"] * DAY
    out = [(T, T - back, min(T + ahead, limit)) for T in days]
    if args.previous:  # G3 hai tuần: bài [T−28, T−7) cũng được gán bằng kho tuần trước
        out += [(T - 7 * DAY, T - back, T - 7 * DAY) for T in days]
    return out


def todo_file(cfg: dict, role: str, args: argparse.Namespace) -> Path:
    return folder(cfg) / f"todo_{role}{f'_tail{args.skip}' if args.tail else ''}.parquet"


def write_todo(cfg: dict, role: str, wanted: dict[int, list[str]], end: int, args):
    """Bảng việc cho GPU: bài và các câu cần hỏi chưa có trong cache.

    Mỗi dòng tối đa `ASK` câu: GPU giữ một bản sao bài cho mỗi câu, hỏi quá nhiều sẽ hết bộ nhớ.
    """
    known = set(read_cache(cfg, score_file(cfg, role), SCORES)["pair"])
    rows = []
    for post, claims in wanted.items():
        fresh = [c for c in dict.fromkeys(claims) if pair_key(c, post) not in known]
        rows += [(post, fresh[k : k + ASK]) for k in range(0, len(fresh), ASK)]
    rows = rows[: len(rows) - args.skip]  # phần cuối đã giao cho máy khác
    left = len(rows)
    if args.limit:  # việc dài chạy theo đợt; máy thứ hai lấy từ cuối bảng (--tail)
        rows = rows[-args.limit :] if args.tail else rows[: args.limit]
    text = texts(cfg, {p for p, _ in rows}, end) if rows else {}
    table = pl.DataFrame(
        {
            "i": range(len(rows)),
            "post_id": [p for p, _ in rows],
            "claims": [c for _, c in rows],
            "title": [text[p][0] for p, _ in rows],
            "post": [text[p][1] for p, _ in rows],
        }
    )
    table.write_parquet(todo_file(cfg, role, args))
    print(
        f"cần chấm {len(text)} bài, {sum(len(c) for _, c in rows)} cặp; còn {left - len(rows)} dòng"
    )


def do_support(cfg: dict, args: argparse.Namespace) -> None:
    wanted: dict[int, list[str]] = {}
    last = 0
    for seed in run_seeds(args):
        births = load_run(cfg, seed)[1]
        if args.role == "writer":
            births = births.join(read_cache(cfg, "claims", CLAIMS), on="key")
        else:
            births = with_candidates(cfg, births)
        for r in births.iter_rows(named=True):
            last = max(last, r["born"])
            for post in {*r["evidence"], *r["background"]}:
                wanted.setdefault(post, []).extend(r["claims"])
    write_todo(cfg, args.role, wanted, last, args)


def do_pairs(cfg: dict, args: argparse.Namespace) -> None:
    """Mọi cặp (bài, câu của narrative gần nhất) mà một snapshot cần khi gán.

    `second` chỉ chấm cặp `judge` đã cho qua mức `screen`, nên phải chạy sau `judge`.
    """
    if args.role == "writer":
        raise ValueError("pairs chỉ dùng cho judge và second")
    screen = cfg["narratives"]["verifier"]["screen"]
    odds = odds_of(cfg) if args.role == "second" else None
    feed, wanted, last = Feed(Space(cfg), after_dev=args.after_dev), {}, 0
    named = []
    for seed in run_seeds(args):
        snaps, births = load_run(cfg, seed)
        named.append((snaps, claims_of(cfg, births)))
    for T, a, b in windows(cfg, args):
        batch, last = feed.window(a, b), max(last, b)
        for snaps, claim in named:
            near = snaps[T].nearest(batch.z, 1)[:, 0]
            for post, i in zip(batch.id.tolist(), near.tolist(), strict=True):
                if i >= 0 and (odds is None or odds[pair_key(claim[i], post)] >= screen):
                    wanted.setdefault(post, []).append(claim[i])
    write_todo(cfg, args.role, wanted, last, args)


def add_claims(cfg: dict, role: str, result: str) -> None:
    sent = pl.read_parquet(folder(cfg) / "todo_claims.parquet").select("i", "key")
    got = sent.join(pl.read_parquet(result), on="i", how="full", coalesce=True)
    if got.null_count().sum_horizontal().item() or got["claims"].list.len().min() < 1:
        raise ValueError("kết quả không khớp với bảng việc đã gửi, hoặc có nhóm không có câu nào")
    append(cfg, claim_file(cfg, role), got.select(list(CLAIMS)), "key", CLAIMS)


def add_scores(cfg: dict, role: str, args: argparse.Namespace) -> None:
    result, sent = args.result, pl.read_parquet(todo_file(cfg, role, args))
    sent = sent.select("i", "post_id", "claims")
    got = sent.join(pl.read_parquet(result), on="i", how="full", coalesce=True)
    if got.null_count().sum_horizontal().item():
        raise ValueError("kết quả không khớp với bảng việc đã gửi")
    rows = []
    for r in got.iter_rows(named=True):
        for c, s, o, d in zip(r["claims"], r["p_S"], r["p_O"], r["p_D"], strict=True):
            rows.append((pair_key(c, r["post_id"]), s, o, d))
    append(
        cfg, score_file(cfg, role), pl.DataFrame(rows, schema=SCORES, orient="row"), "pair", SCORES
    )


def append(cfg: dict, name: str, fresh: pl.DataFrame, key: str, schema: dict) -> None:
    with open(cache(cfg, name).with_suffix(".lock"), "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)  # hai máy có thể trả kết quả cùng lúc
        table = pl.concat([read_cache(cfg, name, schema), fresh.cast(schema)])
        draft = cache(cfg, name).with_suffix(".new")
        table.unique(key, keep="first", maintain_order=True).write_parquet(draft)
        draft.replace(cache(cfg, name))
    print(f"{name}: thêm {len(fresh)}")


def main() -> None:
    steps = ["stores", "groups", "add-claims", "support", "pairs", "add-scores", "lock"]
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=steps, help="xem đầu tệp")
    ap.add_argument("result", nargs="?")
    ap.add_argument("--role", choices=["writer", "judge", "second"], default="judge")
    ap.add_argument("--last", default="2025-06-30")
    ap.add_argument("--seeds", type=int, nargs="*", default=[])
    ap.add_argument("--origins", nargs="*", default=[])
    ap.add_argument("--previous", action="store_true", help="thêm cặp cho phép thử hai tuần")
    ap.add_argument("--limit", type=int, default=0, help="số dòng tối đa của bảng việc")
    ap.add_argument("--tail", action="store_true", help="lấy việc từ cuối bảng (máy thứ hai)")
    ap.add_argument("--skip", type=int, default=0, help="bỏ số dòng này ở cuối bảng")
    ap.add_argument("--after-dev", action="store_true")
    args, cfg = ap.parse_args(), load_config()
    if args.step == "add-claims":
        add_claims(cfg, args.role, args.result)
    elif args.step == "add-scores":
        add_scores(cfg, args.role, args)
    else:
        work = {"stores": do_stores, "groups": do_groups, "support": do_support, "pairs": do_pairs}
        work["lock"] = do_lock
        work[args.step](cfg, args)


if __name__ == "__main__":
    main()
