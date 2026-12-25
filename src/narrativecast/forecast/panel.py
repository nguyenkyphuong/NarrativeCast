"""Bảng gán bài theo origin: đầu vào duy nhất của nhãn, đặc trưng và baseline.

Mỗi hàng là một bài nhìn từ kho đóng băng tại T, với bài trong [T−28, T+28). Mốc cuối là cứng:
giai đoạn `train` không đọc bài từ 01/07/2025, `val` không đọc bài từ 01/01/2026.

Chạy: python -m narrativecast.forecast.panel train|val
"""

from __future__ import annotations

import sys
from pathlib import Path

import polars as pl

from narrativecast.config import ROOT, load_config
from narrativecast.forecast.extra import AHEAD, registry
from narrativecast.narratives.space import DAY, epoch


def limit_of(cfg: dict, stage: str) -> int:
    limits = {"train": cfg["data"]["dev_end_epoch"], "val": epoch(cfg["forecast"]["val_end"])}
    if stage == "test" and (ROOT / "configs/s6_lock.json").exists():
        return cfg["data"]["end_epoch"]  # chỉ mở sau khi tầng S đã khóa (docs/06_design.md §9)
    if stage not in limits:
        raise ValueError("test còn khóa: chưa có configs/s6_lock.json")
    return limits[stage]


def file_of(cfg: dict, stage: str, name: str) -> Path:
    return Path(cfg["paths"]["processed"]) / "forecast" / f"{name}_{stage}.parquet"


def build(cfg: dict, stage: str) -> None:
    limit, reg = limit_of(cfg, stage), registry(cfg, stage != "train")
    back, rows, alive = cfg["narratives"]["window_days"] * DAY, [], []
    for T in sorted(t for t in reg.snapshots if t < limit):
        snap, batch = reg.snapshots[T], reg.feed.window(T - back, min(T + AHEAD * DAY, limit))
        rows.append(
            pl.DataFrame(
                {
                    "T": [T] * len(batch),
                    "post_id": batch.id,
                    "t": batch.t,
                    "author": batch.author,
                    "root": batch.root,
                    "near": snap.nearest(batch.z, 1)[:, 0],
                    "narrative": reg.label(T, batch),
                }
            )
        )
        alive.append(
            pl.DataFrame({"T": [T] * len(snap.ids), "narrative": snap.ids, "born": snap.born})
        )
    file_of(cfg, stage, "panel").parent.mkdir(parents=True, exist_ok=True)
    pl.concat(rows).write_parquet(file_of(cfg, stage, "panel"))
    pl.concat(alive).write_parquet(file_of(cfg, stage, "alive"))
    print(stage, "origin:", len(rows), "hàng:", sum(map(len, rows)))


def load(cfg: dict, stage: str) -> tuple[pl.DataFrame, pl.DataFrame]:
    panel = pl.read_parquet(file_of(cfg, stage, "panel"))
    if panel["t"].max() >= limit_of(cfg, stage):
        raise ValueError("panel chứa bài sau mốc của giai đoạn")
    if panel.select((pl.col("t") - pl.col("T")).max()).item() < (AHEAD - 1) * DAY:
        raise ValueError("panel cũ, chưa có bài tới T+28: chạy lại forecast.panel")
    return panel, pl.read_parquet(file_of(cfg, stage, "alive"))


if __name__ == "__main__":
    if sys.argv[1] == "test":
        raise SystemExit("test chỉ được mở qua forecast.final")
    build(load_config(), sys.argv[1])
