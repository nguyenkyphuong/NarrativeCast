"""Chấm test một lần (docs/06_design.md §9).

python -m narrativecast.forecast.verdict          # H1, H2, mọi bảng → s6_test.md
python -m narrativecast.forecast.verdict second   # chấm lại bằng bộ gán độc lập → s6_second.md

Viết và khóa trước khi có phiếu dự đoán. Từ chối chạy khi mã, phiếu lệch mã băm đã commit, hoặc khi
đã có kết quả.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import polars as pl

from narrativecast.config import ROOT, load_config
from narrativecast.forecast import final, score
from narrativecast.forecast.panel import file_of
from narrativecast.forecast.report import calibrated, vn, write
from narrativecast.narratives.space import epoch

H1 = ("logistic TXS", "logistic TX")
OTHERS = [  # (h, phương pháp, đối thủ): so phụ, hiệu chỉnh Holm
    (28, "logistic TXS", "Quay về trung bình"),
    (28, "logistic TXS", "Mức 28 ngày"),
    (28, "logistic TXS", "logistic T"),
    (28, "logistic TX", "logistic T"),
    (28, "boosting TXS", "boosting TX"),
    (28, "logistic TXS", "TabPFN T"),
    (28, "TabPFN T", "logistic T"),
    (14, *H1),
    (7, *H1),
]


def check(cfg: dict, name: str) -> None:
    final.check_lock()
    sealed = json.loads(final.TICKET.read_text())
    paths = {n: final.ticket_file(cfg, n) for n in ("main", "deep")}
    paths |= {n: file_of(cfg, "test", n) for n in ("intensity", "y")}
    if sealed != {n: final.digest(p) for n, p in paths.items()}:
        raise ValueError("phiếu dự đoán khác bản đã niêm phong")
    tracked = subprocess.run(
        ["git", "diff", "--quiet", "HEAD", "--", str(final.TICKET)], cwd=ROOT
    ).returncode
    known = subprocess.run(
        ["git", "ls-files", "--error-unmatch", str(final.TICKET)], cwd=ROOT, capture_output=True
    ).returncode
    if tracked or known:
        raise ValueError("phải commit mã băm của phiếu trước khi chấm")
    table = f"reports/tables/{name}.md"
    past = subprocess.run(
        ["git", "log", "--all", "--oneline", "--", table], cwd=ROOT, capture_output=True, text=True
    )
    if past.stdout.strip():
        raise ValueError(f"{name}.md từng được commit; không chấm lại")
    if (Path(cfg["paths"]["tables"]) / f"{name}.md").exists():
        raise ValueError(f"đã có {name}.md; không chấm lại")


def scored(cfg: dict, truth: pl.DataFrame | None = None) -> pl.DataFrame:
    """Phiếu ghép nhãn, chỉ origin test; kèm xác suất hiệu chuẩn học từ quá khứ đã chín."""
    ticket = pl.concat([pl.read_parquet(final.ticket_file(cfg, n)) for n in ("main", "deep")])
    y = pl.read_parquet(file_of(cfg, "test", "y")).select("T", "narrative", "h", "y")
    got = ticket.join(y, on=["T", "narrative", "h"], how="inner").sort("T", "narrative")
    if len(got) != len(ticket):
        raise ValueError("phiếu và nhãn không khớp")
    start, out = epoch(cfg["forecast"]["test_first"]), []
    for (h, _), d in got.group_by("h", "method", maintain_order=True):
        out.append(calibrated(d, h, start))
    out = pl.concat(out)
    if truth is None:
        return out
    # Chấm lại bằng nhãn khác: dự đoán và hiệu chuẩn giữ nguyên, chỉ thay kết quả.
    new = out.drop("y").join(truth, on=["T", "narrative", "h"], how="inner")
    if len(new) != len(out):
        raise ValueError("nhãn thứ hai không phủ hết ứng viên")
    return new


def arrays(d: pl.DataFrame, h: int, method: str):
    g = d.filter(pl.col("h") == h, pl.col("method") == method).sort("T", "narrative")
    return g["y"].to_numpy().astype(int), g["s"].to_numpy(), g["T"].to_numpy(), g


def contrast(cfg: dict, d: pl.DataFrame, h: int, one: str, two: str, block: int):
    """(ΔAP, KTC 95%, p hai phía) của phép so ghép cặp theo khối tuần."""
    y, a, w, _ = arrays(d, h, one)
    b = arrays(d, h, two)[1]
    f = cfg["forecast"]
    got = np.array(
        [
            score.ap(y[i], a[i]) - score.ap(y[i], b[i])
            for i, _ in score.draws(w, block, f["boot"], cfg["seed"])
        ]
    )
    got = got[~np.isnan(got)]
    lo, hi = np.quantile(got, [0.025, 0.975])
    p = min(1.0, 2 * (1 + min((got <= 0).sum(), (got >= 0).sum())) / (len(got) + 1))
    return score.ap(y, a) - score.ap(y, b), lo, hi, p


def holm(p: list[float]) -> list[float]:
    order, out, top = np.argsort(p), [0.0] * len(p), 0.0
    for rank, k in enumerate(order):
        top = max(top, min(1.0, (len(p) - rank) * p[k]))
        out[k] = top
    return out


def span(lo: float, hi: float) -> str:
    return f"{vn(lo)} đến {vn(hi)}"


def primary(cfg: dict, d: pl.DataFrame) -> list[str]:
    lines, ok = ["| Khối | ΔAP | KTC 95% | p |", "|---|---|---|---|"], []
    for block in (4, 8):
        gain, lo, hi, p = contrast(cfg, d, 28, *H1, block)
        ok.append(lo > 0)
        lines.append(f"| {block} | {vn(gain)} | {span(lo, hi)} | {vn(p)} |")
    return [*lines, "", f"**H1: {'ĐẠT' if all(ok) else 'KHÔNG ĐẠT'}** (cần cả hai KTC trên 0)."]


def overview(cfg: dict, d: pl.DataFrame, h: int) -> list[str]:
    rows, f = [], cfg["forecast"]
    for name in d["method"].unique():
        y, s, w, g = arrays(d, h, name)
        p, base = g["p"].to_numpy(), g["base"].to_numpy()

        def gain(i, y=y, s=s):
            return score.ap(y[i], s[i]) - y[i].mean()

        four, eight = (score.interval(gain, w, b, f["boot"], cfg["seed"]) for b in (4, 8))
        a = score.ap(y, s)
        cells = [name, vn(a), vn(a - y.mean()), span(*four), span(*eight)]
        cells += [vn(score.auc(y, s), 2), vn(score.precision_at(y, s, w), 2)]
        rows.append((a, [*cells, vn(score.brier_skill(y, p, base))]))
    return [
        "",
        f"## h = {h} ngày: {len(np.unique(w))} origin, {len(y)} ứng viên, {y.sum()} dương "
        f"(tỉ lệ nền {vn(y.mean())})",
        "",
        "| Phương pháp | AP | Δ so với nền | KTC khối 4 | KTC khối 8 | AUC | P@5 | Brier skill |",
        "|---|---|---|---|---|---|---|---|",
        *("| " + " | ".join(c) + " |" for _, c in sorted(rows, key=lambda r: -r[0])),
    ]


def secondary(cfg: dict, d: pl.DataFrame) -> list[str]:
    got = [contrast(cfg, d, h, a, b, 8) for h, a, b in OTHERS]
    fixed = holm([g[3] for g in got])
    return [
        "",
        "## Các phép so phụ (khối 8 tuần, Holm)",
        "",
        "| h | So sánh | ΔAP | KTC 95% | p | p Holm |",
        "|---|---|---|---|---|---|",
        *(
            f"| {h} | {a} trừ {b} | {vn(g[0])} | {span(g[1], g[2])} | {vn(g[3])} | {vn(q)} |"
            for (h, a, b), g, q in zip(OTHERS, got, fixed, strict=True)
        ),
    ]


def intensity_test(cfg: dict) -> list[str]:
    start, ok = epoch(cfg["forecast"]["test_first"]), []
    lines = [
        "",
        "## H2: độ lệch Poisson giảm được khi thêm ngữ nghĩa, mọi narrative trong kho",
        "",
        "| h | Giảm | KTC khối 4 | KTC khối 8 |",
        "|---|---|---|---|",
    ]
    for h in (28, 14, 7):
        d = final.excess(cfg, "test", h, final.CHOSEN, start)
        at, *four = final.reduction(cfg, d, 4)
        eight = final.reduction(cfg, d, 8)[1:]
        ok += [four[0] > 0 and eight[0] > 0] if h == 28 else []
        lines.append(f"| {h} | {vn(at)} | {span(*four)} | {span(*eight)} |")
    return [
        *lines,
        "",
        f"**H2: {'ĐẠT' if ok[0] else 'KHÔNG ĐẠT'}** (h = 28, cần cả hai KTC trên 0).",
    ]


def monthly(d: pl.DataFrame) -> list[str]:
    g = d.filter(pl.col("h") == 28, pl.col("method") == H1[0])
    g = g.with_columns(month=pl.from_epoch("T").dt.strftime("%Y-%m"))
    rows = g.group_by("month").agg(pl.col("T").n_unique(), pl.len(), pl.col("y").sum())
    return [
        "",
        "## Tỉ lệ nền theo tháng (h = 28)",
        "",
        "| Tháng | Origin | Ứng viên/origin | Dương | Tỉ lệ nền |",
        "|---|---|---|---|---|",
        *(
            f"| {m} | {t} | {vn(n / t, 1)} | {y} | {vn(y / n)} |"
            for m, t, n, y in rows.sort("month").iter_rows()
        ),
    ]


def second(cfg: dict) -> None:
    """Cùng phiếu, cùng ứng viên; kết quả tương lai đếm bằng MiniLM và NLI thay cho Qwen."""
    from narrativecast.forecast.second_opinion import labels_from

    check(cfg, "s6_second")
    hs = cfg["forecast"]["horizons"]
    truth = pl.concat(
        [
            labels_from(cfg, "test", h).select(
                "T", "narrative", h=pl.lit(h), y=pl.col("y2").cast(pl.Boolean)
            )
            for h in hs
        ]
    )
    first, d = scored(cfg), scored(cfg, truth)
    y, z = (arrays(x, 28, H1[0])[0] for x in (first, d))
    lines = [
        "# S6 — Chấm lại bằng bộ gán độc lập",
        "",
        "Phiếu, ứng viên và hiệu chuẩn giữ nguyên; chỉ nhãn tương lai được đếm lại.",
        f"h = 28: nhãn dương {y.sum()} (bộ chính), {z.sum()} (độc lập), chung {(y & z).sum()}.",
        "",
        "## H1 với nhãn độc lập",
        "",
        *primary(cfg, d),
    ]
    for h in (28, 14, 7):
        lines += overview(cfg, d, h)
    write(cfg, "s6_second", lines)


def main() -> None:
    cfg = load_config()
    check(cfg, "s6_test")
    d = scored(cfg)
    d.write_parquet(file_of(cfg, "test", "scored"))
    lines = [
        "# S6 — Kết quả test (chấm một lần sau tag s6-lock)",
        "",
        f"Bootstrap ghép cặp theo khối tuần, {cfg['forecast']['boot']} lần. T: thời gian; TX: thêm "
        "xã hội; TXS: thêm ngữ nghĩa.",
        "",
        "## H1: AP(T+X+S) trừ AP(T+X), h = 28, logistic",
        "",
        *primary(cfg, d),
        *intensity_test(cfg),
    ]
    for h in (28, 14, 7):
        lines += overview(cfg, d, h)
    write(cfg, "s6_test", lines + secondary(cfg, d) + monthly(d))


if __name__ == "__main__":
    second(load_config()) if "second" in sys.argv[1:] else main()
