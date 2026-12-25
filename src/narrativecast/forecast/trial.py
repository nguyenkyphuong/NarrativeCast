"""Chọn tầng S trên train theo luật ghi trước (docs/06_design.md §3). Không đọc gì ngoài train.

Chạy: python -m narrativecast.forecast.trial   → reports/tables/s6_trials.md
"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from functools import cache
from itertools import combinations

import numpy as np
import polars as pl
import polars.selectors as cs

from narrativecast.config import load_config
from narrativecast.forecast import features, run, score
from narrativecast.forecast.intensity import VARIANTS, increments
from narrativecast.forecast.panel import file_of
from narrativecast.forecast.report import calibrated, vn, write
from narrativecast.forecast.semantic import CONTROLS, FAMILIES
from narrativecast.narratives.space import DAY

STEP = 0.005  # mức tăng tối thiểu của tiêu chí để ghép thêm một họ
HORIZONS = (28, 14)
SECOND = {v: [f"delta_{v}"] for v in VARIANTS}  # lượt 2: một cột mỗi bộ
CONTROL_SETS = [*((c,) for c in CONTROLS), ("log λ̂(T+X)",), *(("log λ̂(T+X)", v) for v in SECOND)]
GROUPS = FAMILIES | CONTROLS | SECOND | {"log λ̂(T+X)": ["count_only"]}


def columns(families: tuple[str, ...]) -> list[str]:
    return features.TIERS["TX"] + [c for f in families for c in GROUPS[f]]


@cache
def frame(h: int) -> pl.DataFrame:
    cfg = load_config()
    d = run.table(cfg, "train", h)
    got = d.join(pl.read_parquet(file_of(cfg, "train", "sem")), on=["T", "narrative"], how="inner")
    if len(got) != len(d):
        raise ValueError("thiếu đặc trưng ngữ nghĩa cho một số ứng viên")
    more = increments(pl.read_parquet(file_of(cfg, "train", "intensity")), h)
    got = got.join(more, on=["T", "narrative"], how="left")
    got = got.with_columns(cs.starts_with("delta_").fill_null(0.0))  # các origin trước FIRST
    got = got.with_columns(pl.col("count_only").fill_null(pl.col("level")))
    return got.sort("T", "narrative")


def scored(families: tuple[str, ...], h: int) -> pl.DataFrame:
    """Dự đoán ngoài mẫu trên các origin được chấm, mức phạt chọn lồng."""
    cfg = load_config()
    f, d = cfg["forecast"], frame(h)
    tried = [
        run.forward(d, h, f["warm"], run.learner("logistic", c, columns(families), cfg["seed"]))
        for c in f["grid"]["logistic"]
    ]
    return run.nested(tried, h)


def measure(d: pl.DataFrame) -> tuple[float, float]:
    """(AP trên điểm thô, log-loss trên xác suất đã hiệu chuẩn)."""
    y, p = d["y"].to_numpy().astype(int), d["p"].to_numpy().clip(1e-6, 1 - 1e-6)
    return score.ap(y, d["s"].to_numpy()), float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))


def merits(done: dict, sets: list, until: int | None = None) -> dict:
    """bộ → (ΔAP h = 28, ΔAP h = 14, log-loss sau hiệu chuẩn trừ của T+X) trên phần đã chín."""
    out = {}
    for s in sets:
        row = []
        for h in HORIZONS:
            pair = [done[k, h] for k in (s, ())]
            if until is not None:
                pair = [d.filter(pl.col("T") + h * DAY <= until) for d in pair]
            a, b = (measure(d) for d in pair)
            row.append((a[0] - b[0], a[1] - b[1]))
        out[s] = (row[0][0], row[1][0], row[0][1])
    return out


def select(m: dict) -> tuple[str, ...]:
    """Luật chọn của docs/06_design.md §3 và §7."""

    def value(s):
        return (m[s][0] + m[s][1]) / 2

    def rank(s):
        return (value(s), -len(columns(s)))

    def valid(s):
        return m[s][0] > 0 and m[s][2] <= 0

    best = max((s for s in m if len(s) == 1), key=rank)
    while more := [s for s in m if len(s) == len(best) + 1 and set(best) < set(s)]:
        top = max(more, key=rank)
        if value(top) < value(best) + STEP:
            break
        best = top
    if valid(best):
        return best
    return max([s for s in m if valid(s)] or list(m), key=rank)


def honest(done: dict, sets: list, h: int) -> pl.DataFrame:
    """Chạy lại cả luật chọn tại mỗi T chỉ với dự đoán đã chín trước T."""
    out = []
    for T in sorted(done[(), h]["T"].unique()):
        past = done[(), 28].filter(pl.col("T") + 28 * DAY <= T)
        chosen = select(merits(done, sets, T)) if past["y"].sum() >= 5 else sets[0]
        out.append(done[chosen, h].filter(pl.col("T") == T))
    return pl.concat(out)


def with_probability(got: pl.DataFrame, h: int) -> pl.DataFrame:
    """Phần được chấm, kèm xác suất Platt học từ điểm ngoài mẫu đã chín."""
    f = load_config()["forecast"]
    return calibrated(got, h, sorted(got["T"].unique())[f["score_from"] - f["warm"]])


def main() -> None:
    cfg = load_config()
    names = list(FAMILIES)
    sets = [c for n in range(1, len(names) + 1) for c in combinations(names, n)]
    sets += [(v,) for v in SECOND]
    todo = [(s, h) for s in [(), *sets, *CONTROL_SETS] for h in HORIZONS]
    with ProcessPoolExecutor(4) as pool:
        raw = dict(zip(todo, pool.map(scored, *zip(*todo, strict=True)), strict=True))
    done = {k: with_probability(g, k[1]) for k, g in raw.items()}
    m = merits(done, [*sets, *CONTROL_SETS])
    chosen = select({s: m[s] for s in sets})
    lines = [
        "# S6 — Thử đặc trưng ngữ nghĩa trên train",
        "",
        "Logistic, cuốn chiếu, mức phạt chọn lồng. Δ: trừ T+X. Tiêu chí: trung bình ΔAP của h = 28 "
        "và 14. KTC: bootstrap khối 4 tuần, **chưa** hiệu chỉnh cho việc chọn bộ tốt nhất.",
        "",
        "| Bộ | AP h = 28 | Δ (KTC 95%) | Δ log-loss h = 28 | AP h = 14 | Δ | Tiêu chí |",
        "|---|---|---|---|---|---|---|",
    ]

    def interval(a, b, block):
        y, w, p, q = a["y"].to_numpy().astype(int), a["T"].to_numpy(), a["s"], b["s"]
        p, q = p.to_numpy(), q.to_numpy()
        lo, hi = score.interval(
            lambda i: score.ap(y[i], p[i]) - score.ap(y[i], q[i]), w, block, 1000, cfg["seed"]
        )
        return f"{vn(lo)} đến {vn(hi)}"

    lines.append(
        f"| T+X | {vn(measure(done[(), 28])[0])} | | | {vn(measure(done[(), 14])[0])} | | |"
    )
    for s in sorted(m, key=lambda s: -(m[s][0] + m[s][1])):
        a, b = done[s, 28], done[(), 28]
        name = "+".join(s) if s in sets else f"*đối chứng: {' + '.join(s)}*"
        lines.append(
            f"| {name} | {vn(measure(a)[0])} | {vn(m[s][0])} ({interval(a, b, 4)}) "
            f"| {vn(m[s][2], 4)} | {vn(measure(done[s, 14])[0])} | {vn(m[s][1])} "
            f"| {vn((m[s][0] + m[s][1]) / 2)} |"
        )
    lines += ["", f"- Số bộ đã tính: {len(sets)}. Luật chọn ra: **{'+'.join(chosen)}**."]
    for h in HORIZONS:
        a, b = honest(done, sets, h), done[(), h]
        lines.append(
            f"- Chạy lại cả luật chọn theo thời gian, h = {h}: Δ = "
            f"{vn(measure(a)[0] - measure(b)[0])} (khối 4: {interval(a, b, 4)}; "
            f"khối 8: {interval(a, b, 8)})."
        )
    write(cfg, "s6_trials", lines)


if __name__ == "__main__":
    main()
