"""Không gian ngữ nghĩa của S4: trừ trung bình đóng băng và bộ dò bài có nêu mệnh đề.

Mọi thứ học được ở đây (trung bình, bộ dò) chỉ dùng bài đăng trước origin đầu tiên, nên dùng được
cho mọi origin T mà không nhìn tương lai.

Chạy: python -m narrativecast.narratives.space sample   # rút mẫu và ghi lô cho người gán
      python -m narrativecast.narratives.space labels   # gộp nhãn thành configs/claim_labels.csv
      python -m narrativecast.narratives.space report   # học bộ dò, đo trên mẫu ngoài thời kỳ học
"""

from __future__ import annotations

import argparse
import json
from datetime import UTC, date, datetime
from functools import cached_property
from pathlib import Path

import numpy as np
import polars as pl

from narrativecast.config import ROOT, load_config
from narrativecast.embed.encode import corpus_window

DAY = 86_400
LABELS = ROOT / "configs" / "claim_labels.csv"


def epoch(day: date | str) -> int:
    d = date.fromisoformat(day) if isinstance(day, str) else day
    return int(datetime(d.year, d.month, d.day, tzinfo=UTC).timestamp())


def origins(first: date | str, last: date | str) -> list[int]:
    """Các thứ Hai 00:00 UTC từ `first` tới `last` (gồm cả hai đầu)."""
    a, b = epoch(first), epoch(last)
    if datetime.fromtimestamp(a, UTC).weekday() != 0:
        raise ValueError("origin đầu phải là thứ Hai")
    return list(range(a, b + 1, 7 * DAY))


def unit_rows(x: np.ndarray) -> np.ndarray:
    return x / np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-12)


class Space:
    """Đưa bài trong một khoảng thời gian về vector đã trừ trung bình, kèm cờ `claim`."""

    def __init__(self, cfg: dict, role: str = "main"):
        self.cfg, self.role = cfg, role
        self.first = epoch(cfg["narratives"]["first_origin"])

    @cached_property
    def warmup(self) -> tuple[pl.DataFrame, np.ndarray]:
        return corpus_window(self.cfg, self.cfg["data"]["start_epoch"], self.first, self.role)

    @cached_property
    def mean(self) -> np.ndarray:
        return self.warmup[1].mean(axis=0, dtype=np.float64).astype(np.float32)

    @cached_property
    def probe(self):
        """Hồi quy logistic học từ nhãn quý 1/2023; từ chối nhãn của bài đăng từ origin đầu."""
        from sklearn.linear_model import LogisticRegression

        units, x = self.warmup
        labels = pl.read_csv(LABELS).filter(pl.col("split") == "train").drop_nulls("y")
        row = dict(zip(units["post_id"], range(len(units)), strict=True))
        known = labels.filter(pl.col("post_id").is_in(list(row)))
        if len(known) != len(labels):
            raise ValueError("có nhãn học nằm ngoài giai đoạn khởi động")
        z = unit_rows(x[[row[i] for i in known["post_id"]]] - self.mean)
        c = self.cfg["narratives"]["claim"]["C"]
        return LogisticRegression(alpha=1 / c, max_iter=2000).fit(z, known["y"].to_numpy())

    def window(self, start: int, end: int, after_dev: bool = False):
        """(bảng bài, z float32); bảng có thêm `p_claim` và `claim`."""
        units, x = corpus_window(self.cfg, start, end, self.role, after_dev)
        z = unit_rows(x - self.mean)
        score = z @ self.probe.coef_[0].astype(np.float32) + np.float32(self.probe.intercept_[0])
        p = 1 / (1 + np.exp(-score))
        limit = self.cfg["narratives"]["claim"]["limit"]
        return units.with_columns(p_claim=pl.Series(p), claim=pl.Series(p >= limit)), z


def folder(cfg: dict) -> Path:
    return Path(cfg["paths"]["interim"]) / "s4"


def write_batches(rows: list[dict], out: Path, size: int) -> None:
    out.mkdir(parents=True, exist_ok=True)
    for start in range(0, len(rows), size):
        lines = [json.dumps(r, ensure_ascii=False) for r in rows[start : start + size]]
        (out / f"batch_{start // size:03d}.jsonl").write_text("\n".join(lines) + "\n")


def read_rater(out: Path, rater: str) -> pl.DataFrame:
    frames = [
        pl.read_csv(
            f, has_header=False, new_columns=["i", rater], schema_overrides=[pl.Int64, pl.String]
        )
        for f in sorted(out.glob(f"{rater}_batch_*.csv"))
        if f.stat().st_size
    ]
    return pl.concat(frames).unique("i", keep="first", maintain_order=True)


def titles(cfg: dict) -> pl.DataFrame:
    path = Path(cfg["paths"]["processed"]) / "topic.parquet"
    return pl.scan_parquet(path).select("root_title", post_id="id").collect()


def run_sample(cfg: dict) -> None:
    n = cfg["narratives"]
    space, rng = Space(cfg), np.random.default_rng(cfg["seed"])
    parts = [(space.warmup[0], n["claim"]["train"], "train")]
    for day in n["tune_origins"]:
        t = epoch(day)
        units = corpus_window(cfg, t - n["window_days"] * DAY, t, "main")[0]
        parts.append((units, n["claim"]["test"] // len(n["tune_origins"]), "test"))
    picked = []
    for units, size, split in parts:
        rows = np.sort(rng.choice(len(units), size, replace=False))
        picked.append(units[rows].select("post_id", "text", split=pl.lit(split)))
    table = pl.concat(picked).unique("post_id", keep="first", maintain_order=True)
    table = table.sample(fraction=1, shuffle=True, seed=cfg["seed"]).with_row_index("i")
    table = table.join(titles(cfg), on="post_id", how="left", maintain_order="left")
    out = folder(cfg) / "claim"
    rows = [
        {"i": r["i"], "title": r["root_title"], "post": r["text"][:2500]}
        for r in table.iter_rows(named=True)
    ]
    write_batches(rows, out, 60)
    table.select("i", "post_id", "split").write_parquet(out / "sample.parquet")
    print(len(table), table["split"].value_counts().to_dicts())


def run_labels(cfg: dict) -> None:
    """Nhãn học: bài Claude và Gemini cùng ý (bất đồng thì để trống, không học).

    Mẫu đo: đa số có thêm phiếu Codex; chưa có phiếu Codex thì cũng chỉ lấy bài hai bên cùng ý.
    """
    out = folder(cfg) / "claim"
    table = pl.read_parquet(out / "sample.parquet").with_columns(pl.col("i").cast(pl.Int64))
    raters = ["claude", "agy", "codex"]
    for r in raters:
        if any(f.stat().st_size for f in out.glob(f"{r}_batch_*.csv")):
            table = table.join(read_rater(out, r).cast({r: pl.Int64}), on="i", how="left")
        else:
            table = table.with_columns(pl.lit(None, pl.Int64).alias(r))
    votes = pl.sum_horizontal(pl.col(r).fill_null(0) for r in raters)
    blank = pl.sum_horizontal(pl.col(r).fill_null(1) for r in raters)
    agreed = pl.when(pl.col("claude") == pl.col("agy")).then(pl.col("claude"))
    majority = pl.when(votes >= 2).then(1).when(blank <= 1).then(0)
    label = pl.when(pl.col("split") == "train").then(agreed).otherwise(majority)
    table = table.with_columns(y=label.cast(pl.Int64)).sort("i")
    table.select("post_id", "split", *raters, "y").write_csv(LABELS)
    for x, y in (("claude", "agy"), ("claude", "codex"), ("agy", "codex")):
        both = table.drop_nulls([x, y])
        if len(both):
            same = (both[x] == both[y]).mean()
            print(x, y, len(both), f"trùng {same:.3f}, κ {kappa(both[x], both[y]):.2f}")
    print(table.group_by("split", "y").len().sort("split", "y"))


def kappa(a: pl.Series, b: pl.Series) -> float:
    from sklearn.metrics import cohen_kappa_score

    return float(cohen_kappa_score(a.to_numpy(), b.to_numpy()))


def run_report(cfg: dict) -> None:
    """Chất lượng bộ dò trên bài của các origin chỉnh (sau thời kỳ học 6–24 tháng)."""
    from sklearn.metrics import average_precision_score, roc_auc_score

    space, n = Space(cfg), cfg["narratives"]
    table = pl.read_csv(LABELS).drop_nulls("y")
    labels = table.filter(pl.col("split") == "test")
    frames = [
        space.window(epoch(d) - n["window_days"] * DAY, epoch(d))[0].with_columns(
            origin=pl.lit(str(d))
        )
        for d in n["tune_origins"]
    ]
    got = labels.join(pl.concat(frames), on="post_id", how="inner")
    lines = [
        "# S4 — Bộ dò bài có nêu mệnh đề",
        "",
        f"Học từ {len(table) - len(labels)} bài trước {n['first_origin']}; đo trên "
        f"{len(got)} bài của các origin chỉnh. Nhãn học: Claude và Gemini cùng ý; nhãn đo: "
        "ít nhất hai trong ba bên Claude, Gemini, Codex.",
        "",
        "| Origin | Bài | Tỉ lệ có mệnh đề | AUC | AP | Precision | Recall | Tỉ lệ được giữ |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for name, g in [("tất cả", got), *((k[0], v) for k, v in sorted(got.group_by("origin")))]:
        y, p, keep = g["y"].to_numpy(), g["p_claim"].to_numpy(), g["claim"].to_numpy()
        cells = [
            y.mean(),
            roc_auc_score(y, p),
            average_precision_score(y, p),
            y[keep].mean(),
            keep[y == 1].mean(),
            keep.mean(),
        ]
        lines.append(f"| {name} | {len(g)} | " + " | ".join(f"{c:.2f}" for c in cells) + " |")
    path = Path(cfg["paths"]["tables"]) / "s4_claim.md"
    path.write_text("\n".join(lines).replace("0.", "0,") + "\n")
    print(path.read_text())


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["sample", "labels", "report"])
    {"sample": run_sample, "labels": run_labels, "report": run_report}[ap.parse_args().step](
        load_config()
    )
