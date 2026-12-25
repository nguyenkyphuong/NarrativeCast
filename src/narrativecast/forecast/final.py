"""Khóa tầng S và chấm test đúng một lần (docs/06_design.md §4, §9).

python -m narrativecast.forecast.final train     # bảng cường độ, MDE, mức phạt (chỉ train)
python -m narrativecast.forecast.final lock      # ghi configs/s6_lock.json; rồi commit, gắn tag
python -m narrativecast.forecast.final predict   # phiếu dự đoán test, KHÔNG kèm nhãn, và mã băm
python -m narrativecast.forecast.final deep      # TabPFN và Chronos-2 cho test (chậm)
"""

from __future__ import annotations

import contextlib
import hashlib
import io
import json
import os
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import polars as pl

from narrativecast.config import ROOT, load_config
from narrativecast.forecast import features, intensity, models, panel, run, score, semantic
from narrativecast.forecast.panel import file_of
from narrativecast.forecast.report import TEST_ORIGINS, vn, write

LOCK = ROOT / "configs/s6_lock.json"
TICKET = ROOT / "configs/s6_ticket.json"  # mã băm phiếu dự đoán, commit trước khi chấm
TAG = "s6-lock"
CHOSEN = "V3"  # luật chọn của §7 trên 35 bộ (reports/tables/s6_trials.md); H2 dùng cùng mô hình
TIERS = features.TIERS | {"TXS": features.TIERS["TX"] + [f"delta_{CHOSEN}"]}
PACKAGE = Path(__file__).parents[1]
DRAWING = {"figures.py", "trial.py"}  # vẽ hình và bảng thử trên train, không ảnh hưởng tới test


def ticket_file(cfg: dict, name: str) -> Path:
    return file_of(cfg, "test", f"ticket_{name}")


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def frame(cfg: dict, stage: str, h: int) -> pl.DataFrame:
    """Ứng viên, nhãn và đặc trưng T+X+S của một giai đoạn."""
    d = run.table(cfg, stage, h)
    more = intensity.increments(pl.read_parquet(file_of(cfg, stage, "intensity")), h)
    got = d.join(more, on=["T", "narrative"], how="left").sort("T", "narrative")
    column = f"delta_{CHOSEN}"
    late = pl.col("T") >= sorted(d["T"].unique())[intensity.FIRST]
    if got.filter(late)[column].null_count():
        raise ValueError("thiếu δ ở một số ứng viên")
    return got.with_columns(pl.col(column).fill_null(0.0))  # chỉ các origin trước FIRST


def tried(cfg: dict, stage: str, h: int, tier: str, name: str, grid: list) -> list[pl.DataFrame]:
    d, warm = frame(cfg, stage, h), cfg["forecast"]["warm"]
    return [run.forward(d, h, warm, run.learner(name, g, TIERS[tier], cfg["seed"])) for g in grid]


def train_choice(cfg: dict, h: int, name: str) -> tuple[str, dict, pl.DataFrame]:
    """Mức phạt của T+X+S chọn trên cả train, đúng cách S5 đã chọn cho T và T+X."""
    grid = cfg["forecast"]["grid"][name]
    got = tried(cfg, "train", h, "TXS", name, grid)
    aps = [score.ap(d["y"].to_numpy(), d["s"].to_numpy()) for d in got]
    chosen = {"setting": grid[int(np.argmax(aps))], "ap": [round(a, 4) for a in aps]}
    return f"{name}/TXS/{h}", chosen, run.nested(got, h)


def logit(p: np.ndarray) -> np.ndarray:
    p = p.clip(1e-9, 1 - 1e-9)
    return np.log(p / (1 - p))


def power(cfg: dict, a: pl.DataFrame, b: pl.DataFrame, h: int, block: int) -> str:
    """MDE của đúng cặp trong H1: T+X và T+X+S, dự đoán ngoài mẫu trên train."""
    y, w = a["y"].to_numpy().astype(int), a["T"].to_numpy()
    got = score.mde(
        y, logit(a["s"].to_numpy()), logit(b["s"].to_numpy()), w, TEST_ORIGINS[h], block,
        [0, 0.1, 0.2, 0.3, 0.45], sims=150, boots=200, seed=cfg["seed"],
    )  # fmt: skip
    gain, hit = [g[1] for g in got], [g[2] for g in got]
    reach = float(np.interp(0.8, hit, gain)) if max(hit) >= 0.8 else float("nan")
    return f"| {h} | {block} | {vn(hit[0])} | {vn(reach)} |"


def excess(
    cfg: dict, stage: str, h: int, variant: str, first: int, against: str = ""
) -> pl.DataFrame:
    """Độ lệch Poisson của λ̂(T+X) và λ̂(T+X+S) trên mọi narrative, từ origin `first`."""
    from narrativecast.forecast import labels

    views = labels.Views(*panel.load(cfg, stage))
    times = labels.origins_with_labels(views.times, h, panel.limit_of(cfg, stage))
    y = pl.concat([intensity.outcomes(views, T, h) for T in times if T >= first])
    got = pl.read_parquet(file_of(cfg, stage, "intensity")).filter(pl.col("h") == h)
    got = got.pivot("model", index=["T", "narrative"], values="m")
    d = y.join(got, on=["T", "narrative"], how="inner").sort("T", "narrative")
    count, base = d["count"].to_numpy(), against or f"TX {intensity.MODELS[variant][0]}"
    return d.select("T", "narrative", "count").with_columns(
        a=pl.Series(intensity.deviance(count, d[base].to_numpy())),
        b=pl.Series(intensity.deviance(count, d[variant].to_numpy())),
    )


def reduction(cfg: dict, d: pl.DataFrame, block: int) -> tuple[float, float, float]:
    """Tỉ lệ độ lệch giảm được khi thêm ngữ nghĩa, và KTC 95% theo khối tuần."""
    a, b, w = d["a"].to_numpy(), d["b"].to_numpy(), d["T"].to_numpy()

    def stat(i):
        return 1 - b[i].sum() / a[i].sum()

    return stat(slice(None)), *score.interval(stat, w, block, cfg["forecast"]["boot"], cfg["seed"])


def train(cfg: dict) -> None:
    f, order = cfg["forecast"], [28, 14, 7]
    with ProcessPoolExecutor(4) as pool:
        todo = [(h, n) for n in models.LEARNERS for h in order]
        got = list(pool.map(train_choice, [cfg] * len(todo), *zip(*todo, strict=True)))
        s5 = pl.read_parquet(file_of(cfg, "train", "s_learn"))
        pairs = {}
        for h, (_, _, b) in zip(order, got[:3], strict=True):
            a = s5.filter(pl.col("h") == h, pl.col("method") == "logistic TX")
            start = sorted(a["T"].unique())[f["score_from"] - f["warm"]]
            pairs[h] = [d.filter(pl.col("T") >= start).sort("T", "narrative") for d in (a, b)]
        jobs = [(28, 4), (28, 8), (14, 4), (7, 4)]
        rows = pool.map(
            power, [cfg] * 4, [pairs[h][0] for h, _ in jobs], [pairs[h][1] for h, _ in jobs],
            *zip(*jobs, strict=True),
        )  # fmt: skip
        rows = list(rows)
    choice = {k: c for k, c, _ in got}
    (ROOT / "configs/s6_choice.json").write_text(json.dumps(choice, indent=1) + "\n")
    lines = [
        "# S6 — Trước khi khóa (chỉ train)",
        "",
        "## Lực của phép so H1 (T+X và T+X+S, logistic)",
        "",
        "| h | Khối | Tỉ lệ báo nhầm khi không có hiệu ứng | MDE (lực 80%) |",
        "|---|---|---|---|",
        *rows,
        "",
        "## Độ lệch Poisson giảm được khi thêm ngữ nghĩa (mọi narrative trong kho)",
        "",
        "| Biến thể | h | Giảm | KTC khối 4 | KTC khối 8 |",
        "|---|---|---|---|---|",
    ]
    origins = sorted(pl.read_parquet(file_of(cfg, "train", "alive"))["T"].unique())
    pairs = [(v, "") for v in intensity.MODELS] + [(CHOSEN, intensity.CONTROL)]
    for v, against in pairs:
        for h in order:
            d = excess(cfg, "train", h, v, origins[f["score_from"]], against)
            at, *four = reduction(cfg, d, 4)
            eight = reduction(cfg, d, 8)[1:]
            cells = [f"{vn(lo)} đến {vn(hi)}" for lo, hi in (four, eight)]
            name = f"{v} so với {against}" if against else v
            lines.append(f"| {name} | {h} | {vn(at)} | {cells[0]} | {cells[1]} |")
    lines += [
        "",
        "Mỗi dòng so với mô hình T+X cùng loại, trừ khi ghi khác. C336: T+X cộng số đếm cứng 336 "
        "ngày, không có ngữ nghĩa. MDE ở dòng có tỉ lệ báo nhầm xa 0,05 thì không tin được.",
    ]
    write(cfg, "s6_train", lines)


def fingerprint() -> dict[str, str]:
    """Mọi thứ quyết định dự đoán và cách chấm."""
    files = [*PACKAGE.glob("forecast/*.py"), *PACKAGE.glob("narratives/*.py")]
    files += [PACKAGE / "config.py", PACKAGE / "embed/encode.py"]
    out = {str(f.relative_to(PACKAGE)): digest(f) for f in sorted(files) if f.name not in DRAWING}
    names = ["s4_lock.json", "s5_lock.json", "s5_choice.json", "s6_choice.json", "default.yaml"]
    return out | {n: digest(ROOT / "configs" / n) for n in names}


def lock() -> None:
    if LOCK.exists():
        raise ValueError("đã khóa; muốn khóa lại phải tự xóa tệp và ghi lý do vào DECISIONS")
    LOCK.write_text(json.dumps(fingerprint(), indent=1) + "\n")
    print("đã khóa", LOCK.name)


def check_lock() -> None:
    if not LOCK.exists() or json.loads(LOCK.read_text()) != fingerprint():
        raise ValueError("mã hoặc cấu hình khác bản khóa ở configs/s6_lock.json")
    kept = subprocess.run(
        ["git", "show", f"{TAG}:{LOCK.relative_to(ROOT)}"], cwd=ROOT, capture_output=True, text=True
    )
    if kept.returncode or kept.stdout != LOCK.read_text():
        raise ValueError(f"khóa chưa được commit dưới tag {TAG}")


def one_ticket(cfg: dict, h: int, tier: str, name: str, setting) -> pl.DataFrame:
    got = tried(cfg, "test", h, tier, name, [setting])[0]
    return run.tagged(got, f"{name} {tier}", h)


def quiet(fn, *args) -> None:
    """Chạy một bước mà không in gì về phần test."""
    with contextlib.redirect_stdout(io.StringIO()):
        fn(*args)


def predict(cfg: dict) -> None:
    check_lock()
    if TICKET.exists():
        raise ValueError("phiếu dự đoán đã ghi; test chỉ mở một lần")
    quiet(panel.build, cfg, "test")
    quiet(run.make, cfg, "test")
    quiet(semantic.build, cfg, "test")
    quiet(intensity.build, cfg, "test", (CHOSEN, intensity.CONTROL))
    quiet(run.plain, cfg, "test")
    s5, s6 = (json.loads((ROOT / f"configs/s{k}_choice.json").read_text()) for k in (5, 6))
    choice, hs = s5 | s6, cfg["forecast"]["horizons"]
    todo = [(h, t, n) for h in hs for t in TIERS for n in models.LEARNERS]
    fixed = [choice[f"{n}/{t}/{h}"]["setting"] for h, t, n in todo]
    with ProcessPoolExecutor(4) as pool:
        parts = list(pool.map(one_ticket, [cfg] * len(todo), *zip(*todo, strict=True), fixed))
    others = {n: file_of(cfg, "test", n) for n in ("intensity", "y")}
    seal(cfg, "main", [pl.read_parquet(file_of(cfg, "test", "s_plain")), *parts], others)


def seal(cfg: dict, name: str, parts: list[pl.DataFrame], others: dict | None = None) -> None:
    """Phiếu chỉ có (T, narrative, h, phương pháp, điểm); nhãn nằm ở tệp khác, chỉ được băm."""
    old = json.loads(TICKET.read_text()) if TICKET.exists() else {}
    if name in old:
        raise ValueError(f"phiếu {name} đã ghi")
    got = pl.concat([p.select("T", "narrative", "h", "method", "s") for p in parts])
    got.sort("h", "method", "T", "narrative").write_parquet(ticket_file(cfg, name))
    fresh = {name: ticket_file(cfg, name)} | (others or {})
    TICKET.write_text(json.dumps(old | {n: digest(f) for n, f in fresh.items()}, indent=1) + "\n")
    print("đã ghi phiếu", name)


def deep(cfg: dict) -> None:
    """Điểm của hai mô hình nền; dự đoán validation cũ được tính lại y hệt nên không dùng lại."""
    check_lock()
    if "deep" in json.loads(TICKET.read_text()):
        raise ValueError("phiếu deep đã ghi")
    os.environ.setdefault("PYTORCH_ENABLE_MPS_FALLBACK", "1")
    for step in (run.chronos, run.tabpfn):
        quiet(step, cfg, "test")
    seal(
        cfg,
        "deep",
        [pl.read_parquet(file_of(cfg, "test", f"s_{s}")) for s in ("chronos", "tabpfn")],
    )


if __name__ == "__main__":
    step = sys.argv[1]
    if step == "lock":
        lock()
    else:
        {"train": train, "predict": predict, "deep": deep}[step](load_config())
