"""Vòng xác nhận S3: so các phương án vào chung kết trên bài neo mới.

  build   lấy bài đứng đầu của mỗi phương án cho từng bài neo, ghi lô cho người gán
  second  ghi lô cho người gán thứ hai (sau khi Codex gán xong)
  merge   gộp nhãn thành configs/embedding_confirm.csv (chỉ có id và nhãn)
  report  tính S@1 − O@1 kèm KTC bootstrap theo bài neo, ghi bảng

Mọi bài đứng đầu đều được gán nhãn nên phép đo không phụ thuộc cách gộp cặp.
"""

from __future__ import annotations

import sys

import numpy as np
import polars as pl

from narrativecast.config import ROOT, load_config
from narrativecast.embed.pairs import (
    PAIRS,
    System,
    folder,
    majority,
    pick_anchors,
    read_rater,
    write_batches,
)

CONFIRM = ROOT / "configs" / "embedding_confirm.csv"
RATERS = {"codex": "confirm", "claude": "confirm/second"}


def run_build(cfg: dict) -> None:
    ev, base = cfg["embedding"]["eval"], folder(cfg)
    posts = pl.read_parquet(base / "posts.parquet")
    ids = posts["id"].to_list()
    used = set(pl.read_csv(PAIRS)["a"])
    rng = np.random.default_rng(cfg["seed"] + 1)
    anchors = pick_anchors(posts, ev["confirm_anchors"], rng, exclude=used)
    author, root = posts["author"].to_numpy(), posts["root"].to_numpy()
    rows = []
    for name in ev["finalists"]:
        system = System(cfg, *name.split("/"), ids)
        for i in anchors:
            allowed = (author != author[i]) & (root != root[i])
            j = int(np.where(allowed, system.against_all(i), -np.inf).argmax())
            rows.append((ids[i], ids[j], name))
    top = pl.DataFrame(rows, schema=["a", "b", "system"], orient="row")
    pairs = top.group_by("a", "b", maintain_order=True).agg(pl.col("system").str.join(" "))
    pairs = pairs.sample(fraction=1, shuffle=True, seed=cfg["seed"]).with_row_index("i")
    out = base / "confirm"
    out.mkdir(exist_ok=True)
    pairs.write_parquet(out / "pairs.parquet")
    write_batches(pairs, posts, out, 30)
    print("bài neo:", len(anchors), "| cặp:", len(pairs))


def run_second(cfg: dict) -> None:
    """Lô cho người gán thứ hai: chỉ các cặp Codex không cho là D.

    S và O cần đủ hai phiếu mới được tính, nên cặp đã bị một bên cho là D không thể đổi điểm.
    """
    where = folder(cfg) / "confirm"
    pairs = pl.read_parquet(where / "pairs.parquet").join(read_rater(where, "codex"), on="i")
    todo = pairs.filter(pl.col("codex") != "D")
    out = where / "second"
    out.mkdir(exist_ok=True)
    write_batches(todo, pl.read_parquet(folder(cfg) / "posts.parquet"), out, 60)
    print("cần gán lần hai:", len(todo), "/", len(pairs))


def merge(cfg: dict) -> pl.DataFrame:
    pairs = pl.read_parquet(folder(cfg) / "confirm" / "pairs.parquet")
    for rater, where in RATERS.items():
        pairs = pairs.join(read_rater(folder(cfg) / where, rater), on="i", how="left")
    votes = pairs.select(list(RATERS)).iter_rows()
    label = pl.Series([majority(list(v)) for v in votes], dtype=pl.String)
    return pairs.with_columns(label=label).sort("i")


def outcomes(pairs: pl.DataFrame, systems: list[str]) -> dict[str, pl.DataFrame]:
    """Với mỗi phương án: nhãn của bài đứng đầu theo từng bài neo (null khi không có đa số)."""
    long = pairs.with_columns(pl.col("system").str.split(" ")).explode("system")
    return {s: long.filter(pl.col("system") == s).sort("a").select("a", "label") for s in systems}


def net_score(label: pl.Series) -> np.ndarray:
    """+1 cùng mệnh đề, −1 trái lập trường, 0 còn lại (kể cả lẫn và không có đa số)."""
    return (
        (label == "S").fill_null(False).cast(int) - (label == "O").fill_null(False).cast(int)
    ).to_numpy()


def run_merge(cfg: dict) -> None:
    merge(cfg).write_csv(CONFIRM)


def run_report(cfg: dict) -> None:
    pairs = pl.read_csv(CONFIRM)
    systems = cfg["embedding"]["eval"]["finalists"]
    top = outcomes(pairs, systems)
    net = {s: net_score(t["label"]) for s, t in top.items()}
    n = len(next(iter(net.values())))
    rng = np.random.default_rng(cfg["seed"])
    w = rng.multinomial(n, np.full(n, 1 / n), size=10_000) / n
    order = sorted(systems, key=lambda s: -net[s].mean())

    def f(v: float) -> str:
        return f"{v:.3f}".replace(".", ",")

    lines = [
        "# S3 — Vòng xác nhận trên bài neo mới",
        "",
        f"Sinh bởi `python -m narrativecast.embed.confirm report`. {n} bài neo mới "
        f"(04/2023–06/2025), {len(pairs)} cặp. S và O chỉ được tính khi cả Codex và "
        "Claude cùng gán; mọi cặp khác được 0 điểm.",
        "",
        "Bài đứng đầu của mỗi phương án (khác tác giả, khác thread) được gán: cùng mệnh đề (S), "
        "trái lập trường (O). KTC 95% bootstrap ghép cặp theo bài neo.",
        "",
        "| Phương án | S@1 | O@1 | S@1 − O@1 (KTC 95%) | Dòng đầu hơn (KTC 95%) |",
        "|---|---|---|---|---|",
    ]
    for s in order:
        share = {c: (top[s]["label"] == c).fill_null(False).mean() for c in "SO"}
        lo, hi = np.quantile(w @ net[s], [0.025, 0.975])
        dlo, dhi = np.quantile(w @ (net[order[0]] - net[s]), [0.025, 0.975])
        lines.append(
            f"| {s} | {f(share['S'])} | {f(share['O'])} | {f(net[s].mean())} ({f(lo)}–{f(hi)}) "
            f"| {f(net[order[0]].mean() - net[s].mean())} ({f(dlo)} đến {f(dhi)}) |"
        )
    out = cfg["paths"]["tables"] / "s3_confirm.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[2:]))


if __name__ == "__main__":
    steps = {"build": run_build, "second": run_second, "merge": run_merge, "report": run_report}
    steps[sys.argv[1]](load_config())
