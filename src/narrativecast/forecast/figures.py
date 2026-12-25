"""Hình của S6, vẽ từ điểm đã chấm: python -m narrativecast.forecast.figures

reports/figures/s6_calibration.png và s6_h1.png. Không tính lại hay chọn gì.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib
import numpy as np
import polars as pl

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from narrativecast.config import load_config
from narrativecast.forecast import verdict
from narrativecast.forecast.panel import file_of

INK, SOFT, GRID, SURFACE = "#0b0b0b", "#52514e", "#e4e3df", "#fcfcfb"
SERIES = {  # màu cố định theo mô hình
    "logistic TX": ("#2a78d6", "o", "T+X"),
    "logistic TXS": ("#eb6834", "s", "T+X+S"),
    "Quay về trung bình": ("#1baf7a", "^", "Quay về trung bình"),
}
BINS = 5


def style(ax) -> None:
    ax.set_facecolor(SURFACE)
    ax.grid(color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    ax.tick_params(colors=SOFT, length=0)
    for side in ax.spines.values():
        side.set_visible(False)


def bins(y: np.ndarray, p: np.ndarray) -> np.ndarray:
    """(xác suất trung bình, tỉ lệ đúng) của các nhóm bằng nhau theo xác suất dự báo."""
    parts = np.array_split(np.argsort(p, kind="stable"), BINS)
    return np.array([(p[i].mean(), y[i].mean()) for i in parts])


def calibration(d: pl.DataFrame, out: Path) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(11, 4.2), facecolor=SURFACE)
    for ax, h in zip(axes, (28, 14, 7), strict=True):
        style(ax)
        top = 0.0
        for name, (color, mark, label) in SERIES.items():
            y, _, _, g = verdict.arrays(d, h, name)
            b = bins(y, g["p"].to_numpy())
            top = max(top, b.max())
            ax.plot(*b.T, color=color, marker=mark, ms=8, lw=2, label=label, mec=SURFACE, mew=1.5)
        top *= 1.08
        ax.plot([0, top], [0, top], color=SOFT, lw=1, ls=(0, (4, 4)), zorder=0)
        ax.set(xlim=(0, top), ylim=(0, top))
        ax.set_title(f"h = {h} ngày", color=INK, fontsize=11, loc="left")
        ax.set_xlabel("Xác suất dự báo trung bình", color=SOFT)
    axes[0].set_ylabel("Tỉ lệ thật sự nổi bật", color=SOFT)
    handles, names = axes[0].get_legend_handles_labels()
    fig.legend(handles, names, ncols=3, frameon=False, loc="lower center", labelcolor=INK)
    fig.suptitle(
        "Hiệu chuẩn trên test (5 nhóm bằng nhau; nét đứt là hiệu chuẩn hoàn hảo)",
        x=0.06, ha="left", color=INK, fontsize=12,
    )  # fmt: skip
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    fig.savefig(out / "s6_calibration.png", dpi=170)


def differences(cfg: dict, d: pl.DataFrame, out: Path) -> None:
    """ΔAP và KTC khối 8 tuần của mọi phép so đã khai trước."""
    todo = [(28, *verdict.H1), *verdict.OTHERS]
    fig, ax = plt.subplots(figsize=(9, 4.6), facecolor=SURFACE)
    style(ax)
    for k, (h, a, b) in enumerate(todo):
        gain, lo, hi, _ = verdict.contrast(cfg, d, h, a, b, 8)
        color = "#2a78d6" if k == 0 else SOFT
        ax.plot([lo, hi], [-k, -k], color=color, lw=2, solid_capstyle="round")
        ax.plot(gain, -k, "o", color=color, ms=9, mec=SURFACE, mew=1.5)
    ax.axvline(0, color=INK, lw=1)
    names = [f"{'H1: ' if k == 0 else ''}{a} − {b}, h = {h}" for k, (h, a, b) in enumerate(todo)]
    ax.set_yticks([-k for k in range(len(todo))], names, color=INK)
    ax.set_xlabel("Chênh AP trên test, KTC 95% (khối 8 tuần, chưa hiệu chỉnh)", color=SOFT)
    fig.tight_layout()
    fig.savefig(out / "s6_h1.png", dpi=170)


if __name__ == "__main__":
    cfg = load_config()
    folder = Path(cfg["paths"]["figures"])
    table = pl.read_parquet(file_of(cfg, "test", "scored"))
    calibration(table, folder)
    differences(cfg, table, folder)
