"""Phần bổ sung sau khi chấm test, chỉ đọc λ̂ đã niêm phong → reports/tables/s6_{h2,sensitivity}.md

Dòng C336 đã khai ở 06_design.md §11 nhưng bị sót trong verdict.py; các dòng còn lại là thăm dò,
nghĩ ra sau khi thấy H2 đạt.
"""

import json

import polars as pl

from narrativecast.config import load_config
from narrativecast.forecast import final, intensity, score, verdict
from narrativecast.forecast.panel import file_of
from narrativecast.forecast.report import vn, write
from narrativecast.narratives.space import epoch

cfg = load_config()
sealed = json.loads(final.TICKET.read_text())
if final.digest(file_of(cfg, "test", "intensity")) != sealed["intensity"]:
    raise SystemExit("λ̂ khác bản đã niêm phong")
start = epoch(cfg["forecast"]["test_first"])
base = final.excess(cfg, "test", 28, final.CHOSEN, start)
control = final.excess(cfg, "test", 28, final.CHOSEN, start, intensity.CONTROL)
only = final.excess(cfg, "test", 28, intensity.CONTROL, start)
x = pl.read_parquet(file_of(cfg, "test", "x")).select("T", "narrative")
gain = base.group_by("narrative").agg((pl.col("a") - pl.col("b")).sum().alias("g"))
top = gain.sort("g", descending=True)["narrative"]
half = sorted(base["T"].unique())[base["T"].n_unique() // 2]
rows = {
    "H2: V3 so với T+X (đã báo ở s6_test.md)": base,
    "**Đã khai**: V3 so với T+X cộng đếm cứng 336 ngày": control,
    "**Đã khai**: đếm cứng 336 ngày so với T+X": only,
    "Thăm dò: chỉ ứng viên": base.join(x, on=["T", "narrative"], how="semi"),
    "Thăm dò: không phải ứng viên": base.join(x, on=["T", "narrative"], how="anti"),
    "Thăm dò: bỏ 5 narrative được lợi nhất": base.filter(
        ~pl.col("narrative").is_in(top[:5].to_list())
    ),
    "Thăm dò: bỏ 5 narrative bị thiệt nhất": base.filter(
        ~pl.col("narrative").is_in(top[-5:].to_list())
    ),
    "Thăm dò: bỏ cả hai nhóm trên": base.filter(
        ~pl.col("narrative").is_in([*top[:5].to_list(), *top[-5:].to_list()])
    ),
    "Thăm dò: nửa đầu test": base.filter(pl.col("T") < half),
    "Thăm dò: nửa sau test": base.filter(pl.col("T") >= half),
}
lines = [
    "# S6 — H2 trên test: đối chứng và độ bền (h = 28)",
    "",
    "Tỉ lệ độ lệch Poisson giảm được. Các dòng thăm dò nghĩ ra sau khi thấy kết quả.",
    "",
    "| So sánh | Hàng | Giảm | KTC khối 4 | KTC khối 8 |",
    "|---|---|---|---|---|",
]
for name, d in rows.items():
    at, *four = final.reduction(cfg, d, 4)
    eight = final.reduction(cfg, d, 8)[1:]
    a, b = (f"{vn(lo)} đến {vn(hi)}" for lo, hi in (four, eight))
    lines.append(f"| {name} | {len(d)} | {vn(at)} | {a} | {b} |")
lines += [
    "",
    "## Cả ba horizon",
    "",
    "| h | V3 so với T+X | C336 so với T+X | V3 so với C336 | KTC khối 4 | KTC khối 8 |",
    "|---|---|---|---|---|---|",
]
for h in (28, 14, 7):
    pairs = [(final.CHOSEN, ""), (intensity.CONTROL, ""), (final.CHOSEN, intensity.CONTROL)]
    got = [final.excess(cfg, "test", h, v, start, other) for v, other in pairs]
    share = [vn(1 - d["b"].sum() / d["a"].sum()) for d in got]
    spans = [final.reduction(cfg, got[2], b)[1:] for b in (4, 8)]
    cells = [f"{vn(lo)} đến {vn(hi)}" for lo, hi in spans]
    lines.append(f"| {h} | " + " | ".join(share + cells) + " |")
write(cfg, "s6_h2", lines)

# Hai phân tích khai ở 01_problem.md mà verdict.py bỏ sót: nhãn chặt và khối 2 tuần.
if final.digest(file_of(cfg, "test", "y")) != sealed["y"]:
    raise SystemExit("nhãn khác bản đã niêm phong")
main = pl.read_parquet(file_of(cfg, "test", "scored"))
strict = pl.read_parquet(file_of(cfg, "test", "y")).select("T", "narrative", "h", y="strict")
tight = main.drop("y").join(strict, on=["T", "narrative", "h"], how="inner")
lines = [
    "# S6 — Độ nhạy đã khai từ S1 (tính sau khi mở test, từ phiếu đã niêm phong)",
    "",
    "ΔAP của T+X+S trừ T+X, logistic. Nhãn chặt: nổi bật và số tác giả ≥1,5 lần kỳ vọng.",
    "",
    "| h | Nhãn | Dương | AP T+X | AP T+X+S | ΔAP | KTC khối 2 | KTC khối 4 | KTC khối 8 |",
    "|---|---|---|---|---|---|---|---|---|",
]
for h in (28, 14, 7):
    for name, d in (("chính", main), ("chặt", tight)):
        y, s, _, _ = verdict.arrays(d, h, "logistic TXS")
        x = verdict.arrays(d, h, "logistic TX")[1]
        got = [verdict.contrast(cfg, d, h, *verdict.H1, b) for b in (2, 4, 8)]
        cells = [h, name, y.sum(), vn(score.ap(y, x)), vn(score.ap(y, s)), vn(got[0][0])]
        cells += [verdict.span(g[1], g[2]) for g in got]
        lines.append("| " + " | ".join(map(str, cells)) + " |")
write(cfg, "s6_sensitivity", lines)
