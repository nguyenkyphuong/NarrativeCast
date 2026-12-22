"""Nhãn của người để kiểm chứng nhãn chủ đề do AI gán (S2, mẫu eval3).

build   chọn 40 bài bộ lọc giữ và 40 bài bộ lọc loại, ghi lô cần dịch
page    ghép bản dịch thành trang chấm (không chứa nhãn AI hay quyết định của bộ lọc)
report  đọc nhan_chu_de.csv, ghi reports/tables/s2_human.md
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import polars as pl
from sklearn.metrics import cohen_kappa_score

from narrativecast.config import ROOT, load_config
from narrativecast.data.topic_eval import wilson

PER_GROUP = 40
TEMPLATE = Path(__file__).with_name("topic_human_page.html")
HUMAN = ROOT / "configs" / "topic_human.csv"
FIELDS = ("title", "parent", "text")


def folder(cfg: dict) -> Path:
    return Path(cfg["paths"]["interim"]) / "s2_labels" / "human"


def run_build(cfg: dict) -> None:
    labels = pl.read_csv(ROOT / cfg["topic"]["eval_labels"]).select("id", "kept", "y")
    sample = pl.read_parquet(folder(cfg).parent / "eval3" / "sample.parquet")
    # Cắt độ dài giống hệt những gì các mô hình được xem khi gán nhãn.
    shown = sample.select(
        "id",
        title=pl.col("root_title").str.slice(0, 200),
        parent=pl.col("parent_text").str.slice(0, 350),
        text=pl.col("own").str.slice(0, 1200),
    )
    pool = labels.join(shown, on="id").sort("id")
    parts = [pool.filter(pl.col("kept") == k).sample(PER_GROUP, seed=cfg["seed"]) for k in (0, 1)]
    chosen = pl.concat(parts).sample(fraction=1, shuffle=True, seed=cfg["seed"])
    chosen = chosen.with_row_index("i", offset=1)
    out = folder(cfg)
    out.mkdir(parents=True, exist_ok=True)
    chosen.write_parquet(out / "key.parquet")
    rows = chosen.select("i", *FIELDS).to_dicts()
    for k in range(0, len(rows), 10):
        lines = "\n".join(json.dumps(r, ensure_ascii=False) for r in rows[k : k + 10])
        (out / f"src_{k // 10}.jsonl").write_text(lines + "\n")
    print("bài:", len(rows), "| ký tự:", sum(len(r[f]) for r in rows for f in FIELDS))


def run_page(cfg: dict) -> None:
    out = folder(cfg)
    src = [json.loads(x) for f in sorted(out.glob("src_*.jsonl")) for x in f.open()]
    vi = {r["i"]: r for f in sorted(out.glob("vi_*.jsonl")) for r in map(json.loads, f.open())}
    for r in src:
        if any(bool(r[f].strip()) != bool(vi[r["i"]][f].strip()) for f in FIELDS):
            raise ValueError(f"bản dịch thiếu: {r['i']}")
    items = [{"i": r["i"], "en": r, "vi": vi[r["i"]]} for r in src]
    data = json.dumps(items, ensure_ascii=False).replace("</", "<\\/")
    page = out / "cham_chu_de.html"
    page.write_text(TEMPLATE.read_text(encoding="utf-8").replace("__DATA__", data), "utf-8")
    print(page)


def run_report(cfg: dict) -> None:
    key = pl.read_parquet(folder(cfg) / "key.parquet").select("i", "id", "kept", ai="y")
    human = pl.read_csv(folder(cfg) / "nhan_chu_de.csv").with_columns(pl.col("i").cast(pl.UInt32))
    df = key.join(human, on="i").sort("i")
    df.write_csv(HUMAN)
    x, y = df["ai"].to_numpy(), df["human"].to_numpy()
    rng = np.random.default_rng(cfg["seed"])
    draws = [rng.integers(0, len(x), len(x)) for _ in range(2000)]
    lo, hi = np.quantile([cohen_kappa_score(x[d], y[d]) for d in draws], [0.025, 0.975])
    kept = df.filter(pl.col("kept") == 1)["human"]
    plo, phi = wilson(int(kept.sum()), len(kept))

    def f(v: float) -> str:
        return f"{v:.2f}".replace(".", ",")

    table = df.group_by("ai", "human").len().sort("ai", "human")
    lines = [
        "# S2 — Nhãn chủ đề: người so với AI",
        "",
        f"{len(df)} bài của mẫu eval3 ({PER_GROUP} bài bộ lọc giữ, {PER_GROUP} bài bộ lọc loại), "
        "một người chấm, không thấy nhãn AI. Nhãn AI là đa số của Claude, Gemini, Codex.",
        "",
        f"Trùng khớp {f((x == y).mean())}; κ = {f(cohen_kappa_score(x, y))} "
        f"(KTC 95% {f(lo)}–{f(hi)}). Số bài ghi không chắc: {int(df['unsure'].sum())}.",
        "",
        f"Precision của bộ lọc theo người: {f(kept.mean())} (KTC 95% {f(plo)}–{f(phi)}, "
        f"{len(kept)} bài).",
        "",
        "| Nhãn AI | Nhãn người | Số bài |",
        "|---|---|---|",
        *(f"| {a} | {h} | {n} |" for a, h, n in table.iter_rows()),
    ]
    (cfg["paths"]["tables"] / "s2_human.md").write_text("\n".join(lines) + "\n", "utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    steps = {"build": run_build, "page": run_page, "report": run_report}
    steps[sys.argv[1]](load_config())
