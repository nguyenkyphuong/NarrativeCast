"""Hình dòng thời gian narrative trên train: số tác giả trong 28 ngày trước mỗi origin.

Chạy: python -m narrativecast.narratives.timeline   → reports/figures/s4_timeline.png
Chỉ vẽ tới 30/06/2025; validation và test không được mở để xem.
"""

from __future__ import annotations

import textwrap
from datetime import UTC, datetime
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, PowerNorm

from narrativecast.config import ROOT, load_config
from narrativecast.narratives.registry import Registry
from narrativecast.narratives.space import DAY

ROWS = 16
INK, SOFT, SURFACE = "#0b0b0b", "#52514e", "#fcfcfb"
BLUES = LinearSegmentedColormap.from_list("blues", ["#cde2fb", "#6da7ec", "#2a78d6", "#0d366b"])


def main() -> None:
    cfg = load_config()
    reg, back = Registry(cfg), cfg["narratives"]["window_days"] * DAY
    times = [t for t in sorted(reg.snapshots) if t <= cfg["data"]["dev_end_epoch"]]
    count: dict[int, np.ndarray] = {}
    for k, T in enumerate(times):
        for i, a in reg.strength(T, T - back, T).select("narrative", "authors").iter_rows():
            count.setdefault(i, np.zeros(len(times)))[k] = a
    least = cfg["narratives"]["active_authors"]
    top = sorted(count, key=lambda i: (-count[i].max(), i))[:ROWS]
    top.sort(key=lambda i: (int(np.argmax(count[i] >= least)), i))
    born = dict(reg.births.select("narrative", "born").iter_rows())
    grid = np.array([count[i] for i in top])
    days = [mdates.date2num(datetime.fromtimestamp(t, UTC)) for t in times]
    edges = np.append(days, days[-1] + 7)

    plt.rcParams["font.family"] = ["Helvetica Neue", "Arial", "DejaVu Sans"]
    fig, ax = plt.subplots(figsize=(12, 8.2), facecolor=SURFACE)
    ax.set_facecolor(SURFACE)
    shown = np.ma.masked_less(grid, least)
    norm = PowerNorm(0.6, vmin=least, vmax=grid.max())
    for y in range(len(top)):  # vệt mờ: đã sinh nhưng chưa đủ tác giả
        start = mdates.date2num(datetime.fromtimestamp(born[top[y]], UTC))
        ax.plot([start, edges[-1]], [y + 0.5] * 2, color="#c3c2b7", lw=1, zorder=1)
    for y in range(len(top)):
        ax.pcolormesh(
            edges, [y + 0.14, y + 0.86], shown[y : y + 1], cmap=BLUES, norm=norm, zorder=2
        )
        peak = int(grid[y].argmax())
        ax.text(edges[-1] + 8, y + 0.5, f"{int(grid[y, peak])}", va="center", color=INK, size=10)
    names = [textwrap.fill(reg.claims[i], 62) for i in top]
    ax.set_yticks(np.arange(len(top)) + 0.5, names, size=9, color=INK)
    ax.invert_yaxis()
    ax.set_xlim(edges[0], edges[-1])
    ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=(1, 4, 7, 10)))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%m/%Y"))
    ax.tick_params(length=0, colors=SOFT)
    for label in ax.get_yticklabels():
        label.set_color(INK)
    ax.grid(axis="x", color="#e1e0d9", lw=0.8, zorder=0)
    ax.set_axisbelow(True)
    for side in ax.spines.values():
        side.set_visible(False)
    ax.text(edges[-1] + 8, -0.25, "Đỉnh", color=SOFT, size=9, va="center")
    bar = fig.colorbar(
        plt.cm.ScalarMappable(norm, BLUES), ax=ax, orientation="horizontal", pad=0.07,
        aspect=50, shrink=0.5, ticks=[t for t in (5, 10, 20, 40, 60, 80, 100) if t <= grid.max()],
    )  # fmt: skip
    bar.outline.set_visible(False)
    bar.ax.tick_params(length=0, colors=SOFT, labelsize=9)
    bar.set_label("Số tác giả khác nhau khẳng định mệnh đề trong 28 ngày", color=SOFT, size=9)
    fig.suptitle(
        f"{len(top)} narrative có đỉnh cao nhất, 04/2023 – 06/2025", x=0.02, ha="left",
        size=14, weight="bold", color=INK,
    )  # fmt: skip
    fig.text(
        0.02, 0.935, f"Xếp theo lần đầu đạt {least} tác giả. Vạch xám: đã sinh nhưng đang dưới "
        f"{least} tác giả, kể cả lúc đã ngủ hoặc đã nhập vào narrative khác.",
        color=SOFT, size=9.5,
    )  # fmt: skip
    path = Path(ROOT / "reports" / "figures" / "s4_timeline.png")
    fig.savefig(path, dpi=170, bbox_inches="tight", facecolor=SURFACE)
    print(path)


if __name__ == "__main__":
    main()
