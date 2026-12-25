"""Bảng của S5: nhãn, null, baseline, cổng G4, MDE.

python -m narrativecast.forecast.report labels            # chỉ train
python -m narrativecast.forecast.report scores train|val
python -m narrativecast.forecast.report mde               # chỉ train
"""

from __future__ import annotations

import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import polars as pl

from narrativecast.config import load_config
from narrativecast.forecast import labels, null, score
from narrativecast.forecast.panel import file_of, limit_of, load
from narrativecast.narratives.space import DAY, epoch

STEPS = ("plain", "learn", "tabpfn", "chronos")
TEST_ORIGINS = {7: 50, 14: 49, 28: 47}


def write(cfg: dict, name: str, lines: list[str]) -> None:
    path = Path(cfg["paths"]["tables"]) / f"{name}.md"
    path.write_text("\n".join(lines) + "\n")
    print(path.read_text())


def vn(x: float, n: int = 3) -> str:
    return "–" if x is None or np.isnan(x) else f"{x:.{n}f}".replace(".", ",")


LOW = {7: [3, 2], 14: [4, 2], 28: [4, 2]}
HIGH = {7: [5, 3], 14: [6, 4], 28: [6, 4]}
RULES = {
    "**chính**": ({}, 28),
    "K = 10": ({"top": 10}, 28),
    "sàn thấp": ({"floors": LOW}, 28),
    "sàn cao": ({"floors": HIGH}, 28),
    "ứng viên ≥5 tác giả": ({"candidate_authors": 5}, 28),
    "W = 14 ngày": ({}, 14),
}
REPS = 20


def label_row(cfg: dict, name: str, h: int) -> tuple[str, str]:
    """(dòng so luật, dòng các loại nhãn) cho một luật và một horizon."""
    views, limit = labels.Views(*load(cfg, "train")), limit_of(cfg, "train")
    rule, back = cfg["forecast"] | RULES[name][0], RULES[name][1]
    rng, sums, win = np.random.default_rng([cfg["seed"], h]), np.zeros(8), []
    times, a, b = labels.origins_with_labels(views.times, h, limit), 0.0, 0.0
    for T in times:
        v = views.full(T, h)
        got = labels.label(v, h, rule, back=back)
        parts = [got[k] for k in ("candidate", "y", "climbed", "strict", "burst")]
        sums += [*(p.sum() for p in parts), (got["burst"] & got["y"]).sum(), got["y"].any(), 0]
        win.append(got["winners"])
        if back == 28:
            a += sum(null.permuted(v, h, rule, rng)["y"].sum() for _ in range(REPS)) / REPS
            b += sum(null.forward(v, h, rule, rng)["y"].sum() for _ in range(REPS)) / REPS
    c, y, climbed, strict, burst, both, days = (int(s) for s in sums[:7])
    nulls = [vn(a, 0), vn(y / a, 2), vn(b, 0), vn(y / b, 2)] if a else ["–"] * 4
    top = [name, h, len(times), vn(c / len(times), 1), y, vn(y / c), days, *nulls]
    kinds = [h, y, climbed, strict, burst, both, vn(np.mean(win), 1)]
    return tuple("| " + " | ".join(map(str, r)) + " |" for r in (top, kinds))


def label_tables(cfg: dict) -> None:
    todo = [(name, h) for name in RULES for h in cfg["forecast"]["horizons"]]
    with ProcessPoolExecutor(5) as pool:
        rows = list(pool.map(label_row, [cfg] * len(todo), *zip(*todo, strict=True)))
    top = [
        "# S5 — Nhãn trên train (tới 30/06/2025)",
        "",
        "Null A: xáo thời điểm theo thread, chọn lại ứng viên. Null B: giữ ứng viên, rút lại "
        f"thread tương lai từ 28 ngày trước. {REPS} lần mỗi origin. Cổng cũ đòi thật/null ≥ 3.",
        "",
        "| Luật | h | Origin | Ứng viên/origin | Dương | Tỉ lệ | Origin có dương | Null A "
        "| thật/A | Null B | thật/B |",
        "|" + "---|" * 11,
        *(r[0] for r in rows),
        "",
        "## Các loại nhãn (luật chính)",
        "",
        "Vượt hạng: trước T đứng ngoài top 5; số còn lại chỉ qua sàn. Burst xét trên mọi ứng viên.",
        "",
        "| h | Dương | Vượt hạng | Chặt | Burst | Dương và burst | Cỡ tập nổi bật (TB) |",
        "|" + "---|" * 7,
        *(r[1] for r in rows[: len(cfg["forecast"]["horizons"])]),
    ]
    write(cfg, "s5_labels", top)


def scores(cfg: dict, stage: str) -> pl.DataFrame:
    """Điểm của mọi phương pháp; từ chối điểm cũ không khớp bảng nhãn hiện tại."""
    got = pl.concat([pl.read_parquet(file_of(cfg, stage, f"s_{s}")) for s in STEPS])
    got = got.sort("h", "method", "T", "narrative")
    key = ["T", "narrative", "y"]
    truth = pl.read_parquet(file_of(cfg, stage, "y")).sort("T", "narrative")
    for (h, name), d in got.group_by("h", "method"):
        want = truth.filter(pl.col("h") == h, pl.col("T") >= d["T"].min()).select(key)
        if not d.select(key).equals(want):
            raise ValueError(f"điểm của {name}, h = {h} không khớp nhãn: chạy lại bước đó")
    return got


def calibrated(d: pl.DataFrame, h: int, start: int) -> pl.DataFrame:
    """Xác suất cho origin từ `start`, chỉ học từ điểm ngoài mẫu đã chín; kèm tỉ lệ nền lúc đó."""
    out = []
    for T in sorted(t for t in d["T"].unique() if t >= start):
        past, now = d.filter(pl.col("T") + h * DAY <= T), d.filter(pl.col("T") == T)
        y = past["y"].to_numpy()
        p = score.platt(past["s"].to_numpy(), y, now["s"].to_numpy())
        out.append(now.with_columns(p=pl.Series(p), base=pl.lit(float(y.mean()))))
    return pl.concat(out)


def score_table(cfg: dict, stage: str) -> None:
    if stage not in ("train", "val"):
        raise ValueError("test chỉ được chấm bằng forecast.verdict")
    f, all_ = cfg["forecast"], scores(cfg, stage)
    where = "validation (07–12/2025)" if stage == "val" else "train, cuốn chiếu"
    lines = [
        f"# S5 — Baseline trên {where}",
        "",
        f"h = {f['main']} là chính. Δ: AP trừ tỉ lệ nền; KTC 95% bootstrap khối {f['block']} tuần, "
        f"{f['boot']} lần. AP, AUC, P@5 tính trên điểm thô; Brier skill trên xác suất đã hiệu "
        "chuẩn, so với tỉ lệ nền biết tại T. T: đặc trưng thời gian; TX: thêm xã hội.",
    ]
    if stage == "train":
        lines.append(
            "\nSiêu tham số của bộ học tại mỗi T chọn bằng AP trên các origin đã chín trước T."
        )
    for h in sorted(f["horizons"], key=lambda h: h != f["main"]):
        d = all_.filter(pl.col("h") == h)
        times = sorted(d["T"].unique())
        if stage == "val":
            start = epoch(f["val_first"])
        else:
            start = times[f["score_from"] - f["warm"]]
        rows, first = [], None
        for name in d["method"].unique(maintain_order=True):
            g = calibrated(d.filter(pl.col("method") == name), h, start)
            y, s, w = g["y"].to_numpy().astype(int), g["s"].to_numpy(), g["T"].to_numpy()
            first = (len(np.unique(w)), len(y), int(y.sum()), y.mean())
            a = score.ap(y, s)

            def gain(i, y=y, s=s):
                return score.ap(y[i], s[i]) - y[i].mean()

            lo, hi = score.interval(gain, w, f["block"], f["boot"], cfg["seed"])
            row = [name, vn(a), f"{vn(a - y.mean())} ({vn(lo)} đến {vn(hi)})"]
            row.append(vn(score.ap(y, g["p"].to_numpy())))
            row += [vn(score.auc(y, s), 2), vn(score.precision_at(y, s, w), 2)]
            row.append(vn(score.brier_skill(y, g["p"].to_numpy(), g["base"].to_numpy())))
            rows.append((a, row, (y, s, w, g["narrative"].to_numpy())))
        lines += [
            "",
            f"## h = {h} ngày: {first[0]} origin, {first[1]} ứng viên, {first[2]} dương "
            f"(tỉ lệ nền {vn(first[3])})",
            "",
            "| Phương pháp | AP | Δ so với nền (KTC 95%) | AP sau hiệu chuẩn | AUC | P@5 "
            "| Brier skill |",
            "|---|---|---|---|---|---|---|",
        ]
        lines += ["| " + " | ".join(r) + " |" for _, r, _ in sorted(rows, key=lambda r: -r[0])]
        if h == f["main"]:
            data = {r[0]: x for _, r, x in rows}
            lines += gate(cfg, data)
    write(cfg, f"s5_baselines_{stage}", lines)


def gate(cfg: dict, data: dict) -> list[str]:
    """G4 (b), (c) cho mô hình đã khóa: logistic tầng T; kèm so ghép cặp với mức hiện tại."""
    f, (y, s, w, who) = cfg["forecast"], data["logistic T"]
    lines = ["", "### Cổng G4 ở horizon chính (logistic T)", ""]
    passed = []
    for block in (4, 8, 2):
        lo, hi = score.interval(
            lambda i: score.ap(y[i], s[i]) - y[i].mean(), w, block, f["boot"], cfg["seed"]
        )
        passed += [lo > 0] if block != 2 else []
        lines.append(f"- Δ so với nền, khối {block} tuần: {vn(lo)} đến {vn(hi)}")
    p, mean = score.within_week_p(y, s, w, who, 1000, cfg["seed"])
    lines.append(
        "- Xáo nhãn trong từng origin, giữ chuỗi của mỗi narrative: AP trung bình "
        f"{vn(mean)}, p = {vn(p)}"
    )
    for name, ok in (("(b), cả khối 4 và 8", all(passed)), ("(c)", p < 0.05)):
        lines.append(f"- **G4{name}: {'đạt' if ok else 'TRƯỢT'}**")
    for other in ("Mức 28 ngày", "Quay về trung bình", "logistic TX", "TabPFN T"):
        z = data[other][1]
        lo, hi = score.interval(
            lambda i, z=z: score.ap(y[i], z[i]) - score.ap(y[i], s[i]),
            w, f["block"], f["boot"], cfg["seed"],
        )  # fmt: skip
        d = score.ap(y, z) - score.ap(y, s)
        lines.append(f"- {other} trừ logistic T: {vn(d)} ({vn(lo)} đến {vn(hi)})")
    return lines


def mde_table(cfg: dict) -> None:
    lines = [
        "# S5 — Mức chênh AP nhỏ nhất phát hiện được (MDE)",
        "",
        "Rút khối tuần từ dự đoán ngoài mẫu trên train tới đủ số origin của test, cấy cải thiện "
        "vào nhãn dương; lực là tỉ lệ KTC 95% nằm hẳn trên 0. Hai mô hình là logistic T và TX "
        "thật, đã dời cho AP bằng nhau. Test dày bài hơn train nên đây là ước lượng.",
        "",
        "| h | Khối | Chênh AP khi không có hiệu ứng: tỉ lệ báo nhầm | MDE (lực 80%) |",
        "|---|---|---|---|",
    ]
    with ProcessPoolExecutor(4) as pool:
        lines += pool.map(mde_row, [cfg] * 5, [28, 28, 28, 14, 7], [4, 2, 8, 4, 4])
    write(cfg, "s5_mde", lines)


def mde_row(cfg: dict, h: int, block: int) -> str:
    f, d = cfg["forecast"], pl.read_parquet(file_of(cfg, "train", "s_learn"))
    g = d.filter(pl.col("h") == h)
    start = sorted(g["T"].unique())[f["score_from"] - f["warm"]]
    pick = [
        g.filter(pl.col("method") == m, pl.col("T") >= start).sort("T", "narrative")
        for m in ("logistic T", "logistic TX")
    ]
    a, b = (np.log(x["s"].to_numpy() / (1 - x["s"].to_numpy())) for x in pick)
    y, w = pick[0]["y"].to_numpy().astype(int), pick[0]["T"].to_numpy()
    got = score.mde(y, a, b, w, TEST_ORIGINS[h], block,
        [0, 0.1, 0.2, 0.3, 0.45], sims=150, boots=200, seed=cfg["seed"],
    )  # fmt: skip
    gain, power = [g[1] for g in got], [g[2] for g in got]
    reach = float(np.interp(0.8, power, gain)) if max(power) >= 0.8 else float("nan")
    return f"| {h} | {block} | {vn(power[0])} | {vn(reach)} |"


if __name__ == "__main__":
    cfg = load_config()
    if sys.argv[1] == "labels":
        label_tables(cfg)
    elif sys.argv[1] == "scores":
        score_table(cfg, sys.argv[2])
    else:
        mde_table(cfg)
