"""So các cách dựng kho trên cùng không gian, bộ lọc và luật từ chối: độ ổn định (G3) và độ phủ.

Chạy: python -m narrativecast.narratives.compare stability --origins ... [--methods C A ...]
      python -m narrativecast.narratives.compare coverage --origins ...
Mọi số ở đây là gán hình học (trước bộ kiểm), vì phần khác nhau giữa các cách chỉ là tâm.
Mỗi seed bỏ ngẫu nhiên 10% tác giả khỏi việc học (04_design.md §4.3), với mọi phương pháp.
"""

from __future__ import annotations

import argparse
import os
import pickle
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np

from narrativecast.config import load_config
from narrativecast.narratives.baselines import Recluster, WarmStart
from narrativecast.narratives.build import load_run, settings
from narrativecast.narratives.feed import LoadedFeed, run_store, stability
from narrativecast.narratives.registry import Registry
from narrativecast.narratives.space import DAY, Space, epoch, folder, origins
from narrativecast.narratives.store import Store, drop_authors, find_modes

NAMES = {
    "C": "C. Kho theo mật độ",
    "A": "A. Gom lại, nối bằng độ tương đồng",
    "A+": "A+. Như A, thêm độ phủ hai chiều",
    "B": "B. k-means khởi động ấm",
    "B+": "B+. Như B, tâm đầu từ đồng thuận",
}


def maker(method: str, seed: int, k):
    return {
        "C": lambda p: Store(p),
        "A": lambda p: Recluster(p, k, seed),
        "A+": lambda p: Recluster(p, k, seed, flow=True),
        "B": lambda p: WarmStart(p, k, seed),
        "B+": lambda p: WarmStart(p, k, seed, agree=True),
    }[method]


def active(cfg: dict, feed: LoadedFeed, snaps: dict) -> dict[int, int]:
    """Số phần tử của kho chính có bài trong 28 ngày: số cụm cho các đối chứng."""
    back = cfg["narratives"]["window_days"] * DAY
    out = {}
    for T, snap in snaps.items():
        at = snap.assign(feed.window(T - back, T).z)
        out[T] = max(2, len(np.unique(at[at >= 0])))
    return out


def run(cfg: dict, method: str, seed: int, days: list[int], k: dict[int, int]):
    """Snapshot tại từng origin cần đo và tuần liền trước."""
    n, start = cfg["narratives"], cfg["data"]["start_epoch"]
    feed = LoadedFeed(Space(cfg), start, max(days))
    times = [T for T in origins(n["first_origin"], n["accept_origins"][-1]) if T <= max(days)]
    snaps = run_store(feed, times, settings(cfg), start, seed, maker(method, seed, k.get))
    at = {s.T: s for s in snaps}
    return method, seed, {T: (at[T - 7 * DAY], at[T]) for T in days}


def do_stability(cfg: dict, args: argparse.Namespace) -> None:
    n = cfg["narratives"]
    days, back = [epoch(d) for d in args.origins], n["window_days"] * DAY
    feed = LoadedFeed(Space(cfg), cfg["data"]["start_epoch"], max(days))
    k = active(cfg, feed, {T: s for T, s in load_run(cfg)[0].items() if T <= max(days)})
    done: dict[tuple[str, int], dict] = {}
    with ProcessPoolExecutor(args.jobs) as pool:
        jobs = [pool.submit(run, cfg, m, s, days, k) for m in args.methods for s in (1, 2)]
        for job in as_completed(jobs):
            method, seed, snaps = job.result()
            done[method, seed] = snaps
            print("xong", method, seed, flush=True)
    (folder(cfg) / "compare.pkl").write_bytes(pickle.dumps(done))
    print("| Cách | Origin | ARI hai seed | Cùng gán | ARI kể cả chưa khớp | ARI hai tuần | Gán |")
    print("|---|---|---|---|---|---|---|")
    for m in args.methods:
        rows = []
        for day, T in zip(args.origins, days, strict=True):
            z, old = feed.window(T - back, T).z, feed.window(T - back, T - 7 * DAY).z
            seeds = stability(*(done[m, s][T][1].assign(z) for s in (1, 2)))
            weeks = [stability(*(snap.assign(old) for snap in done[m, s][T])) for s in (1, 2)]
            week = float(np.mean([w["ari"] for w in weeks]))
            rate = (seeds["rate_a"] + seeds["rate_b"]) / 2
            rows.append([seeds["ari"], seeds["shared"], seeds["ari_all"], week, rate])
            print(f"| {NAMES[m]} | {day} | " + " | ".join(f"{x:.2f}" for x in rows[-1]) + " |")
        mean = np.mean(rows, axis=0)
        print(f"| {NAMES[m]} | trung bình | " + " | ".join(f"{x:.2f}" for x in mean) + " |")


def do_verified(cfg: dict, args: argparse.Namespace) -> None:
    """Cổng G3 trên lượt gán cuối cùng (sau bộ kiểm) của kho chính. Cần `build pairs --previous`."""

    days, back = [epoch(d) for d in args.origins], cfg["narratives"]["window_days"] * DAY
    feed = LoadedFeed(Space(cfg), min(days) - back, max(days))
    main_, one, two = (Registry(cfg, seed, feed=feed) for seed in (None, 1, 2))
    print(
        "| Origin | ARI hai seed | Cùng gán | ARI kể cả chưa khớp | ARI hai tuần | Cùng gán | Gán |"
    )
    print("|---|---|---|---|---|---|---|")
    rows = []
    for day, T in zip(args.origins, days, strict=True):
        now, old = feed.window(T - back, T), feed.window(T - back, T - 7 * DAY)
        s = stability(one.label(T, now), two.label(T, now))
        w = stability(main_.label(T - 7 * DAY, old), main_.label(T, old))
        rate = float((main_.label(T, now) >= 0).mean())
        rows.append([s["ari"], s["shared"], s["ari_all"], w["ari"], w["shared"], rate])
        print(f"| {day} | " + " | ".join(f"{x:.2f}" for x in rows[-1]) + " |")
    print("| trung bình | " + " | ".join(f"{x:.2f}" for x in np.mean(rows, axis=0)) + " |")


def do_links(cfg: dict, args: argparse.Namespace) -> None:
    """Ablation nối. ARI không nhìn mã, nên đo thẳng: bài có giữ mã narrative qua một tuần không.

    Chỉ dùng bài [T−28, T−7) của các tác giả bị bỏ khi học, để luật nối không được chấm trên chính
    các bài nó đã dùng. "Nối đúng": cặp cùng mã chia sẻ ít nhất 30% bài theo cả hai chiều.
    """
    n, p = cfg["narratives"], settings(cfg)
    done = pickle.loads((folder(cfg) / "compare.pkl").read_bytes())
    days, back = [epoch(d) for d in args.origins], n["window_days"] * DAY
    feed = LoadedFeed(Space(cfg), min(days) - back, max(days))
    print("| Cách | Bài | Giữ mã | Cặp nối có bài | Nối đúng |")
    print("|---|---|---|---|---|")
    for m in args.methods:
        kept = both = linked = good = 0
        for T in days:
            for seed in (1, 2):
                batch = feed.window(T - back, T - 7 * DAY)
                out = ~drop_authors(batch.author, seed, p["drop_share"])
                a, b = (snap.assign(batch.z[out]) for snap in done[m, seed][T])
                use = (a >= 0) & (b >= 0)
                both, kept = both + int(use.sum()), kept + int((a[use] == b[use]).sum())
                for i in np.intersect1d(a[use], done[m, seed][T][1].ids):
                    old, new = a[use] == i, b[use] == i
                    share = (old & new).sum() / max(old.sum(), new.sum())
                    linked, good = linked + 1, good + int(share >= p["coverage"])
        print(f"| {NAMES[m]} | {both} | {kept / both:.2f} | {linked} | {good / linked:.2f} |")


STATES = ["ứng viên C_T", "đang nổi bật", "mầm", "hoàn toàn mới", "bị bỏ sót"]


def do_coverage(cfg: dict, args: argparse.Namespace) -> None:
    """10 cụm lớn nhất tìm độc lập trong [T, T+14) đang ở đâu tại T (04_design.md §4.4).

    Kho tại T có tâm trong bán kính thì xét trạng thái của narrative đó: thuộc C_T, đang nổi bật
    (cố ý loại khỏi C_T), hay mầm (chưa đủ tác giả). Kho không có thì là mới hoặc bị bỏ sót.
    """
    n, p, reg = cfg["narratives"], settings(cfg), Registry(cfg)
    days, back = [epoch(d) for d in args.origins], n["window_days"] * DAY
    feed = LoadedFeed(Space(cfg), min(days) - back, max(days) + 14 * DAY)
    print("| Origin | Cụm | " + " | ".join(STATES) + " |")
    print("|---" * (len(STATES) + 2) + "|")
    total = dict.fromkeys(STATES, 0)
    for day, T in zip(args.origins, days, strict=True):
        past, future = feed.window(T - back, T), feed.window(T, T + 14 * DAY)
        modes = find_modes(future, np.empty((0, future.z.shape[1])), p, p["min_authors"])

        def crowd(batch, c: np.ndarray) -> int:
            return len(np.unique(batch.author[batch.z @ c >= p["radius"]]))

        modes = sorted(modes, key=lambda c: -crowd(future, c))[:10]
        need = max(p["min_authors"], p["min_author_share"] * len(np.unique(past.author)))
        waiting, active = set(reg.candidates(T)), set(reg.active(T))
        tally = dict.fromkeys(STATES, 0)
        for c in modes:
            i = int(reg.snapshots[T].nearest(c[None], 1)[0, 0])
            if i >= 0:
                state = STATES[0] if i in waiting else STATES[1] if i in active else STATES[2]
            else:
                state = STATES[3] if crowd(past, c) < need else STATES[4]
            tally[state] += 1
            total[state] += 1
        print(f"| {day} | {len(modes)} | " + " | ".join(str(tally[k]) for k in STATES) + " |")
    print(f"| tổng | {sum(total.values())} | " + " | ".join(str(total[k]) for k in STATES) + " |")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["stability", "verified", "links", "coverage"])
    ap.add_argument("--origins", nargs="+", required=True)
    ap.add_argument("--methods", nargs="+", default=list(NAMES), choices=list(NAMES))
    ap.add_argument("--jobs", type=int, default=3)
    args, cfg = ap.parse_args(), load_config()
    steps = {"stability": do_stability, "verified": do_verified}
    steps |= {"links": do_links, "coverage": do_coverage}
    steps[args.step](cfg, args)


if __name__ == "__main__":
    # Mỗi tiến trình một luồng đại số, để chạy song song không quá tải máy.
    os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
    main()
