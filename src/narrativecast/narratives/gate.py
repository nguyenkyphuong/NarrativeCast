"""Cổng G2: rút mẫu bài–mệnh đề và phần tử kho từ kho thật, rồi tính kết quả từ phiếu chấm.

Chạy: python -m narrativecast.narratives.gate sample <tên> --origins ... [--posts 250 --items 150]
      (chấm bằng scripts/s4_label.sh vào thư mục <tên>_match và <tên>_registry)
      python -m narrativecast.narratives.gate report <tên>
Câu mệnh đề hiển thị cho người chấm chính là câu đã dùng khi gán. Bài bằng chứng không vào mẫu.
"""

from __future__ import annotations

import argparse
from collections.abc import Sequence
from pathlib import Path

import numpy as np
import polars as pl

from narrativecast.config import load_config
from narrativecast.narratives.build import texts
from narrativecast.narratives.judge import cluster_ci, merge_votes
from narrativecast.narratives.registry import Registry
from narrativecast.narratives.space import DAY, epoch, folder, kappa, write_batches

RATERS = ["codex", "gemini", "claude"]


def sample(cfg: dict, name: str, days: Sequence[str], posts: int, items: int, after_dev: bool):
    n, rng = cfg["narratives"], np.random.default_rng([cfg["seed"], *name.encode()])
    reg, back, ahead = Registry(cfg, after_dev=after_dev), n["window_days"] * DAY, 14 * DAY
    used = {i for e in reg.births["evidence"] for i in e}
    drawn, groups, last = [], [], 0
    pools = {"past": [], "future": []}
    for day in days:
        T = epoch(day)
        last = max(last, T + ahead)
        active = reg.active(T)
        for part, (a, b) in {"past": (T - back, T), "future": (T, T + ahead)}.items():
            got = reg.assign(T, a, b).filter(pl.col("narrative").is_in(active))
            pools[part].append(got.with_columns(T=pl.lit(T), part=pl.lit(part)))
        past = pools["past"][-1]
        for i in sorted(past["narrative"].unique()):
            mine = past.filter(pl.col("narrative") == i).unique("author", keep="first")
            shown = mine.sample(min(12, len(mine)), shuffle=True, seed=int(rng.integers(2**31)))
            groups.append((T, i, shown["post_id"].to_list()))
    for tables in pools.values():  # rút đều trên mọi lượt gán, nửa trước T và nửa sau T
        pool = pl.concat(tables).filter(~pl.col("post_id").is_in(list(used)))
        pick = np.sort(rng.choice(len(pool), min(posts // 2, len(pool)), replace=False))
        drawn.append(pool[pick])
    match = pl.concat(drawn).sample(fraction=1, shuffle=True, seed=cfg["seed"]).with_row_index("i")
    pick = np.sort(rng.choice(len(groups), min(items, len(groups)), replace=False))
    groups = [groups[k] for k in pick]
    need = set(match["post_id"]) | {p for _, _, e in groups for p in e}
    text = texts(cfg, need, last)
    out = folder(cfg) / f"{name}_match"
    rows = [
        {
            "i": r["i"],
            "claim": reg.claims[r["narrative"]],
            "title": text[r["post_id"]][0],
            "post": text[r["post_id"]][1][:2500],
        }
        for r in match.iter_rows(named=True)
    ]
    write_batches(rows, out, 25)
    match.write_parquet(out / "sample.parquet")
    out = folder(cfg) / f"{name}_registry"
    rows = [
        {"i": k, "claim": reg.claims[i], "posts": [text[p][1][:450] for p in e]}
        for k, (_, i, e) in enumerate(groups)
    ]
    write_batches(rows, out, 12)
    pl.DataFrame(
        {
            "i": range(len(groups)),
            "T": [g[0] for g in groups],
            "narrative": [g[1] for g in groups],
            "shown": [len(g[2]) for g in groups],
        }
    ).write_parquet(out / "sample.parquet")
    print(f"{name}: {len(match)} lượt gán, {len(groups)} phần tử kho")


def votes(out: Path) -> tuple[pl.DataFrame, list[str]]:
    have = [r for r in RATERS if any(f.stat().st_size for f in out.glob(f"{r}_batch_*.csv"))]
    if len(have) < 2:
        only = merge_votes(out, [have[0], have[0]])
        return only.with_columns(label=pl.col(have[0])), have
    table = merge_votes(out, have[:2], have[2] if len(have) > 2 else None)
    return table, have


def summary(cfg: dict, name: str) -> list[str]:
    lines = []
    for kind, checks in {
        "match": [("S", "đúng mệnh đề"), ("O", "trái lập trường")],
        "registry": [("N", "narrative thật"), ("T", "chỉ là topic"), ("X", "lẫn")],
    }.items():
        out = folder(cfg) / f"{name}_{kind}"
        given, have = votes(out)
        rows = pl.read_parquet(out / "sample.parquet").with_columns(pl.col("i").cast(pl.Int64))
        table = rows.join(given, on="i", how="left")
        # Không đủ hai phiếu giống nhau thì tính là KHÔNG đạt, không bỏ ra khỏi mẫu.
        group = table["narrative"].to_numpy()
        # Bên chỉ phân xử mục bất đồng không có tỉ lệ riêng hay κ trên cả mẫu.
        full = [r for r in have if table[r].null_count() < len(table) / 2]
        for mark, meaning in checks:
            hit = (table["label"].fill_null("?") == mark).to_numpy().astype(float)
            mean, lo, hi = cluster_ci(hit, group)
            alone = ", ".join(f"{r} {(table[r] == mark).mean():.2f}" for r in full)
            lines.append(f"| {meaning} | {len(table)} | {mean:.3f} | {lo:.3f}–{hi:.3f} | {alone} |")
        pairs = [(a, b) for k, a in enumerate(full) for b in full[k + 1 :]]
        for r in [r for r in have if r not in full]:
            lines.append(f"| {r} phân xử ({kind}) | {len(table) - table[r].null_count()} | | | |")
        for a, b in pairs:
            both = table.drop_nulls([a, b])
            lines.append(
                f"| κ {a}–{b} ({kind}) | {len(both)} | {kappa(both[a], both[b]):.2f} | | |"
            )
        part = "part" if kind == "match" else "T"
        good = "S" if kind == "match" else "N"
        hit = (pl.col("label").fill_null("?") == good).mean().alias("m")
        by = table.group_by(part).agg(pl.len(), hit)
        detail = "; ".join(f"{r[0]}: {r[2]:.2f} ({r[1]})" for r in by.sort(part).iter_rows())
        lines.append(f"| {kind} theo {part} | | {detail} | | |")
    return lines


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["sample", "report"])
    ap.add_argument("name")
    ap.add_argument("--origins", nargs="+")
    ap.add_argument("--posts", type=int, default=250)
    ap.add_argument("--items", type=int, default=150)
    ap.add_argument("--after-dev", action="store_true")
    args, cfg = ap.parse_args(), load_config()
    if args.step == "sample":
        sample(cfg, args.name, args.origins, args.posts, args.items, args.after_dev)
        return
    head = [
        "| Chỉ số | Mẫu | Kết quả | KTC 95% (theo narrative) | Từng bên chấm |",
        "|---|---|---|---|---|",
    ]
    print("\n".join(head + summary(cfg, args.name)))


if __name__ == "__main__":
    main()
