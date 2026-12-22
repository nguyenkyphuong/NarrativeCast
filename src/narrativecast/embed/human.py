"""Nhãn của người để kiểm chứng nhãn AI (S3).

build   chọn 50 cặp, ghi lô cần dịch vào data/interim/s3_eval/human
page    ghép bản dịch thành trang gán nhãn gan_nhan.html (không chứa nhãn AI)
report  đọc nhan_nguoi.csv, so với nhãn AI, ghi reports/tables/s3_human.md
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import polars as pl
from sklearn.metrics import cohen_kappa_score

from narrativecast.config import ROOT, load_config
from narrativecast.embed.pairs import PAIRS, folder

QUOTA = {"S": 20, "O": 10, "D": 20}
MAX_CHARS = 600
TEMPLATE = Path(__file__).with_name("human_page.html")
HUMAN = ROOT / "configs" / "embedding_human.csv"
CONFIRM = ROOT / "configs" / "embedding_confirm.csv"


def ai_labels() -> pl.DataFrame:
    """Mọi cặp có nhãn AI theo đa số, gồm cả hai vòng. Ở vòng xác nhận, Codex cho D là D."""
    first = pl.read_csv(PAIRS).select("a", "b", "label")
    second = pl.read_csv(CONFIRM).with_columns(
        label=pl.when(pl.col("codex") == "D").then(pl.lit("D")).otherwise("label")
    )
    both = pl.concat([first, second.select("a", "b", "label")])
    return both.unique(["a", "b"], keep="first", maintain_order=True)


def run_build(cfg: dict) -> None:
    posts = pl.read_parquet(folder(cfg) / "posts.parquet")
    text = posts.select("id", "text", "root_title")
    pool = ai_labels()
    for side in "ab":
        named = text.rename({"id": side, "text": f"text_{side}", "root_title": f"title_{side}"})
        pool = pool.join(named, on=side)
    short = pl.max_horizontal(pl.col("text_a", "text_b").str.len_chars()) <= MAX_CHARS
    pool = pool.filter(short).sort("a", "b")
    parts = [
        pool.filter(pl.col("label") == c).sample(n, seed=cfg["seed"]) for c, n in QUOTA.items()
    ]
    chosen = pl.concat(parts).sample(fraction=1, shuffle=True, seed=cfg["seed"])
    chosen = chosen.with_row_index("i", offset=1)
    out = folder(cfg) / "human"
    out.mkdir(exist_ok=True)
    chosen.write_parquet(out / "key.parquet")
    rows = [
        {"i": r["i"], **{k: r[k] for k in ("title_a", "text_a", "title_b", "text_b")}}
        for r in chosen.iter_rows(named=True)
    ]
    for k in range(0, len(rows), 10):
        lines = "\n".join(json.dumps(r, ensure_ascii=False) for r in rows[k : k + 10])
        (out / f"src_{k // 10}.jsonl").write_text(lines + "\n")
    print("cặp:", len(rows), "| ký tự:", sum(len(r["text_a"]) + len(r["text_b"]) for r in rows))


def run_page(cfg: dict) -> None:
    out = folder(cfg) / "human"
    src = [json.loads(x) for f in sorted(out.glob("src_*.jsonl")) for x in f.open()]
    vi = {r["i"]: r for f in sorted(out.glob("vi_*.jsonl")) for r in map(json.loads, f.open())}
    items = []
    for r in src:
        t = vi[r["i"]]
        if any(not t[k].strip() for k in ("title_a", "text_a", "title_b", "text_b")):
            raise ValueError(f"bản dịch thiếu: {r['i']}")
        items.append({"i": r["i"], "en": r, "vi": t})
    data = json.dumps(items, ensure_ascii=False).replace("</", "<\\/")
    page = out / "gan_nhan.html"
    page.write_text(TEMPLATE.read_text(encoding="utf-8").replace("__DATA__", data), "utf-8")
    print(page)


def run_report(cfg: dict) -> None:
    key = pl.read_parquet(folder(cfg) / "human" / "key.parquet").select("i", "a", "b", ai="label")
    human = pl.read_csv(folder(cfg) / "human" / "nhan_nguoi.csv")
    human = human.select(pl.col("i").cast(pl.UInt32), "human", "unsure")
    df = key.join(human, on="i").drop_nulls("human").sort("i")
    df.write_csv(HUMAN)
    x, y = df["ai"].to_numpy(), df["human"].to_numpy()
    rng = np.random.default_rng(cfg["seed"])
    draws = [rng.integers(0, len(x), len(x)) for _ in range(2000)]
    lo, hi = np.quantile([cohen_kappa_score(x[d], y[d]) for d in draws], [0.025, 0.975])
    kappa = cohen_kappa_score(x, y)
    table = df.group_by("ai", "human").len().sort("ai", "human")

    def f(v: float) -> str:
        return f"{v:.2f}".replace(".", ",")

    lines = [
        "# S3 — Nhãn người so với nhãn AI",
        "",
        f"{len(df)} cặp, một người gán, không thấy nhãn AI. Mẫu lấy theo tầng của nhãn AI "
        f"({QUOTA}), chỉ gồm bình luận tối đa {MAX_CHARS} ký tự.",
        "",
        f"Trùng khớp {f((x == y).mean())}; κ = {f(kappa)} (KTC 95% {f(lo)}–{f(hi)}). "
        f"Số cặp người gán ghi không chắc: {int(df['unsure'].sum())}.",
        "",
        "| Nhãn AI | Nhãn người | Số cặp |",
        "|---|---|---|",
        *(f"| {a} | {h} | {n} |" for a, h, n in table.iter_rows()),
    ]
    (cfg["paths"]["tables"] / "s3_human.md").write_text("\n".join(lines) + "\n", "utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    steps = {"build": run_build, "page": run_page, "report": run_report}
    steps[sys.argv[1]](load_config())
