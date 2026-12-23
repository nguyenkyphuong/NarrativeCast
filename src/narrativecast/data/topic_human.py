"""Nhãn của người để kiểm chứng nhãn chủ đề do AI gán (S2).

Dùng: topic_human <bước> <mẫu>, mẫu là eval3 hoặc eval4 (hai bộ lọc trước).
build   chọn 80 bài, trộn bài bộ lọc giữ và bài bộ lọc loại, ghi lô cần dịch
page    ghép bản dịch thành trang chấm (không chứa nhãn AI hay quyết định của bộ lọc)
report  đọc nhan_chu_de.csv, ghi bảng so người với AI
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

# Mẫu → (bài được giữ, bài bị loại, nhãn AI trong cấu hình, thư mục, tên file kết quả).
ROUNDS = {
    "eval3": (40, 40, "configs/topic_eval3_labels.csv", "human", "human"),
    "eval4": (50, 30, "configs/topic_eval4_labels.csv", "human_eval4", "human_eval4"),
}
TEMPLATE = Path(__file__).with_name("topic_human_page.html")
FIELDS = ("title", "parent", "text")


def folder(cfg: dict, name: str) -> Path:
    return Path(cfg["paths"]["interim"]) / "s2_labels" / ROUNDS[name][3]


def run_build(cfg: dict, name: str) -> None:
    sample = pl.read_parquet(folder(cfg, name).parent / name / "sample.parquet")
    # Cắt độ dài giống hệt những gì các mô hình được xem khi gán nhãn.
    shown = sample.select(
        "id",
        pl.col("kept").cast(pl.Int8),
        title=pl.col("root_title").str.slice(0, 200),
        parent=pl.col("parent_text").str.slice(0, 350),
        text=pl.col("own").str.slice(0, 1200),
    )
    pool, seed = shown.sort("id"), cfg["seed"]
    n_kept, n_dropped = ROUNDS[name][:2]
    parts = [
        pool.filter(pl.col("kept") == k).sample(n, seed=seed)
        for k, n in ((0, n_dropped), (1, n_kept))
    ]
    chosen = pl.concat(parts).sample(fraction=1, shuffle=True, seed=cfg["seed"])
    chosen = chosen.with_row_index("i", offset=1)
    out = folder(cfg, name)
    out.mkdir(parents=True, exist_ok=True)
    chosen.write_parquet(out / "key.parquet")
    rows = chosen.select("i", *FIELDS).to_dicts()
    for k in range(0, len(rows), 10):
        lines = "\n".join(json.dumps(r, ensure_ascii=False) for r in rows[k : k + 10])
        (out / f"src_{k // 10}.jsonl").write_text(lines + "\n")
    print("bài:", len(rows), "| ký tự:", sum(len(r[f]) for r in rows for f in FIELDS))


def run_page(cfg: dict, name: str) -> None:
    out = folder(cfg, name)
    src = [json.loads(x) for f in sorted(out.glob("src_*.jsonl")) for x in f.open()]
    vi = {r["i"]: r for f in sorted(out.glob("vi_*.jsonl")) for r in map(json.loads, f.open())}
    for r in src:
        if any(bool(r[f].strip()) != bool(vi[r["i"]][f].strip()) for f in FIELDS):
            raise ValueError(f"bản dịch thiếu: {r['i']}")
    items = [{"i": r["i"], "en": r, "vi": vi[r["i"]]} for r in src]
    data = json.dumps(items, ensure_ascii=False).replace("</", "<\\/")
    page = out / "cham_chu_de.html"
    html = TEMPLATE.read_text(encoding="utf-8").replace("__ROUND__", name)
    page.write_text(html.replace("__DATA__", data), "utf-8")
    print(page)


def run_report(cfg: dict, name: str) -> None:
    n_kept, n_dropped, labels, _, file = ROUNDS[name]
    out = folder(cfg, name)
    ai = pl.read_csv(ROOT / labels).select("id", ai="y")
    key = pl.read_parquet(out / "key.parquet").select("i", "id", "kept").join(ai, on="id")
    human = pl.read_csv(out / "nhan_chu_de.csv").with_columns(pl.col("i").cast(pl.UInt32))
    df = key.join(human, on="i").sort("i")
    if len(df) != n_kept + n_dropped:
        raise ValueError(f"chỉ có {len(df)} bài đủ nhãn")
    df.write_csv(ROOT / "configs" / f"topic_{file}.csv")
    x, y = df["ai"].to_numpy(), df["human"].to_numpy()
    rng = np.random.default_rng(cfg["seed"])
    draws = [rng.integers(0, len(x), len(x)) for _ in range(2000)]
    lo, hi = np.quantile([cohen_kappa_score(x[d], y[d]) for d in draws], [0.025, 0.975])
    kept = df.filter(pl.col("kept") == 1)["human"]
    plo, phi = wilson(int(kept.sum()), len(kept))

    sure = df["unsure"].to_numpy() == 0

    def f(v: float) -> str:
        return f"{v:.2f}".replace(".", ",")

    table = df.group_by("ai", "human").len().sort("ai", "human")
    lines = [
        "# S2 — Nhãn chủ đề: người so với AI",
        "",
        f"{len(df)} bài của mẫu {name} ({n_kept} bài bộ lọc giữ, {n_dropped} bài bộ lọc loại), "
        "một người chấm, không thấy nhãn AI. Nhãn AI là đa số của Claude, Gemini, Codex.",
        "",
        f"Trùng khớp {f((x == y).mean())}; κ = {f(cohen_kappa_score(x, y))} "
        f"(KTC 95% {f(lo)}–{f(hi)}). Số bài ghi không chắc: {int(df['unsure'].sum())}. "
        f"Riêng {sure.sum()} bài người chấm chắc chắn: khớp {(x == y)[sure].sum()} bài, "
        f"κ = {f(cohen_kappa_score(x[sure], y[sure]))}.",
        "",
        f"Precision của bộ lọc theo người: {f(kept.mean())} (KTC 95% {f(plo)}–{f(phi)}, "
        f"{len(kept)} bài).",
        "",
        "| Nhãn AI | Nhãn người | Số bài |",
        "|---|---|---|",
        *(f"| {a} | {h} | {n} |" for a, h, n in table.iter_rows()),
    ]
    (cfg["paths"]["tables"] / f"s2_{file}.md").write_text("\n".join(lines) + "\n", "utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    steps = {"build": run_build, "page": run_page, "report": run_report}
    steps[sys.argv[1]](load_config(), sys.argv[2])
