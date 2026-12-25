"""Chạy và chấm mô hình hướng (docs/09_forecast.md §4).

python -m narrativecast.direction.run train|val|test [v2]
    → data/processed/direction/forecast*.parquet, reports/tables/s6b*.md
python -m narrativecast.direction.run lock
    → configs/s6b_lock.json, mở đường cho test
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import polars as pl
from scipy.stats import nbinom

from narrativecast.config import ROOT, load_config
from narrativecast.direction import model, table
from narrativecast.forecast import labels, panel, score
from narrativecast.narratives.space import DAY, epoch

PAIRS = [
    ("trộn", "tỉ lệ nền"),
    ("đủ", "tỉ lệ nền"),
    ("đủ", "giữ nguyên"),
    ("đủ", "trộn"),
    ("đủ", "trộn + đặc trưng"),
    ("không ngữ nghĩa", "trộn"),
    ("đủ", "không ngữ nghĩa"),
]
COUNTS = [p for p in PAIRS if not {"tỉ lệ nền", "trộn + đặc trưng"} & set(p)]


def rps(p: np.ndarray, label: np.ndarray) -> np.ndarray:
    return ((p.cumsum(1) - np.eye(3)[label].cumsum(1)) ** 2).sum(1)


def crps(m: np.ndarray, r: np.ndarray, c: np.ndarray) -> np.ndarray:
    grid = np.arange(model.TOP)[None]
    below = nbinom.cdf(grid, r[:, None], (r / (r + m))[:, None])
    return ((below - (grid >= c[:, None])) ** 2).sum(1)


def inputs(cfg: dict, stage: str) -> tuple[pl.DataFrame, labels.Views]:
    views = labels.Views(*panel.load(cfg, stage))
    # Tệp đặc trưng ngữ nghĩa của giai đoạn test chứa mọi origin; phép nối chỉ giữ origin của stage.
    sem = panel.file_of(cfg, "train" if stage == "train" else "test", "sem")
    wanted = [*table.KEY, "hard_long", *model.SEMANTIC]
    sem = pl.scan_parquet(sem).select(wanted).filter(pl.col("T") <= views.times[-1]).collect()
    x = table.build(views, cfg["forecast"])
    d = x.join(sem, on=table.KEY, how="inner").sort(table.KEY)
    if len(d) != len(x):
        raise ValueError("bảng ngữ nghĩa thiếu hàng của kho")
    if stage != "train":
        check_same(inputs(cfg, "train")[0], d)
    return d, views


def check_same(old: pl.DataFrame, new: pl.DataFrame) -> None:
    """Origin train phải có cùng đặc trưng dù đọc từ tệp của giai đoạn nào."""
    new = new.filter(pl.col("T") <= old["T"].max()).select(old.columns)
    if len(old) != len(new) or not np.allclose(old.to_numpy(), new.to_numpy(), atol=1e-6):
        raise ValueError("đặc trưng của origin train khác nhau giữa hai giai đoạn")


def one(job: tuple) -> pl.DataFrame:
    x, y, h, seed, alpha, deep = job
    d = x.join(y, on=table.KEY, how="left")
    return model.run(d, h, seed, alpha, deep=deep).with_columns(alpha=pl.lit(alpha))


def forecast(cfg: dict, stage: str, deep: bool = False) -> pl.DataFrame:
    if stage == "test":
        check_lock(cfg)
    x, views = inputs(cfg, stage)
    limit = panel.limit_of(cfg, stage)
    levels = (model.ALPHA,) if deep else (model.ALPHA, 0.3)
    jobs = [
        (x, table.target(views, h, limit), h, cfg["seed"], a, deep)
        for h in cfg["forecast"]["horizons"] for a in levels
    ]  # fmt: skip
    with ProcessPoolExecutor(2 if deep else 3) as pool:
        got = pl.concat(pool.map(one, jobs))
    out = Path(cfg["paths"]["processed"]) / "direction"
    out.mkdir(parents=True, exist_ok=True)
    got.write_parquet(out / f"forecast{'_v2' if deep else ''}_{stage}.parquet")
    return got


def compare(got: pl.DataFrame, keep: pl.Expr, part: str) -> list[str]:
    lines = []
    for (h, alpha), g in sorted(got.filter(keep & (pl.col("label") >= 0)).group_by("h", "alpha")):
        by = {k[0]: v.sort(table.KEY) for k, v in g.group_by("model")}
        P = {k: v.select("p0", "p1", "p2").to_numpy() for k, v in by.items()}
        week, label = by["đủ"]["T"].to_numpy(), by["đủ"]["label"].to_numpy()
        c = by["đủ"]["count"].to_numpy().astype(float)
        ok = {"hướng": ~np.isnan(np.stack(list(P.values()))).any((0, 2))}
        e = {"hướng": {k: rps(v, label) for k, v in P.items()}}
        if alpha == model.ALPHA:
            counted = {k: v for k, v in by.items() if k != "tỉ lệ nền"}
            mr = {k: v.select("m", "r").to_numpy().astype(float) for k, v in counted.items()}
            ok["số người"] = ~np.isnan(np.stack(list(mr.values()))).any((0, 2))
            e["số người"] = {k: crps(v[:, 0], v[:, 1], c) for k, v in mr.items()}
        for what, z in ok.items():
            if not z.any():
                continue
            pairs = PAIRS if what == "hướng" else [("trộn", "giữ nguyên"), *COUNTS]
            for a, b in pairs:
                f = lambda i, a=e[what][a][z], b=e[what][b][z]: 1 - a[i].sum() / b[i].sum()  # noqa: E731
                span = [score.interval(f, week[z], k, 1000, 0) for k in (4, 8)]
                size = f"{z.sum()} hàng, {len(set(week[z]))} tuần"
                cut = alpha if what == "hướng" else ""
                cells = " \\| ".join(f"{lo:+.1%} đến {hi:+.1%}" for lo, hi in span)
                lines.append(
                    f"| {part} | {what} | {h} | {cut} | {size} | {a} so với {b} "
                    f"| {f(slice(None)):+.1%} | {cells} |"
                )
    return lines


HEAD = [
    "| Giai đoạn | Thước đo | h | α | Cỡ | So sánh | Giảm sai số | KTC khối 4 \\| 8 |",
    "|---|---|---|---|---|---|---|---|",
]


LOCK = ROOT / "configs/s6b_lock.json"


TAG = "s6b-lock"
CODE = ["src/narrativecast/direction", "src/narrativecast/forecast", "src/narrativecast/narratives"]
FILES = ["src/narrativecast/config.py", "configs/default.yaml", "uv.lock", "scripts/s6b_after.py"]


def digest(cfg: dict) -> dict[str, str]:
    """Mã băm của mọi tệp có thể làm đổi số test: mã, cấu hình, thư viện và hai bảng đầu vào."""
    paths = [p for d in CODE for p in sorted((ROOT / d).glob("*.py"))] + [ROOT / f for f in FILES]
    paths += [ROOT / panel.file_of(cfg, "test", n) for n in ("panel", "alive", "sem")]
    return {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}


def committed() -> str:
    where = f"{TAG}:{LOCK.relative_to(ROOT)}" if LOCK.is_relative_to(ROOT) else TAG + ":không có"
    got = subprocess.run(["git", "show", where], cwd=ROOT, capture_output=True, text=True)
    return got.stdout if got.returncode == 0 else ""


def check_lock(cfg: dict) -> None:
    if not LOCK.exists() or committed() != LOCK.read_text():
        raise SystemExit(f"test còn khóa: configs/s6b_lock.json phải nằm trong tag {TAG}")
    old, new = json.loads(LOCK.read_text()), digest(cfg)
    if changed := [k for k in old | new if old.get(k) != new.get(k)]:
        raise SystemExit(f"đã đổi sau khi khóa: {changed}")


def lock(cfg: dict) -> None:
    if LOCK.exists():
        raise SystemExit("đã khóa rồi, không ghi đè")
    LOCK.write_text(json.dumps(digest(cfg), indent=1) + "\n")


def main(stage: str, deep: bool = False) -> None:
    cfg = load_config()
    got, dev = forecast(cfg, stage, deep), cfg["data"]["dev_end_epoch"]
    ripe = pl.col("T") + pl.col("h") * DAY
    first = dev if stage == "val" else epoch(cfg["forecast"]["test_first"])
    keep = ripe <= dev if stage == "train" else pl.col("T") >= first
    note = "Hướng chấm bằng RPS, số người bằng CRPS; dương là tốt hơn."
    title = f"# S6b — Mô hình hướng, {stage}\n\n{note}\n"
    text = "\n".join([title, *HEAD, *compare(got, keep, stage)]) + "\n"
    (ROOT / cfg["paths"]["tables"] / f"s6b{'_v2' if deep else ''}_{stage}.md").write_text(text)
    print(text)


if __name__ == "__main__":
    if sys.argv[1] == "lock":
        lock(load_config())
    else:
        main(sys.argv[1], "v2" in sys.argv[2:])
