"""Kiểm tra chất lượng dữ liệu (cổng G1): độ đầy đủ, bản trùng, độ dài, mức tập trung, hình.

Chỉ ở đây `data/audit/` mới được đọc, để báo cáo tỉ lệ bài bị Hacker News ẩn sau khi đăng.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib
import polars as pl

from narrativecast.config import load_config

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

DAY = 86_400
WEEK = 7 * DAY
MONDAY = 4 * DAY  # 05/01/1970 là thứ Hai
BLUE, INK, MUTED, GRID = "#257de0", "#191919", "#666666", "#e6e6e6"


def daily_counts(t: pl.Series, start: int, end: int) -> pl.DataFrame:
    """Số bài mỗi ngày UTC trong [start, end), kể cả ngày không có bài nào."""
    days = pl.DataFrame({"day": range(start // DAY, end // DAY)}, schema={"day": pl.Int64})
    got = pl.DataFrame({"day": t // DAY}).group_by("day").len("n")
    return days.join(got, on="day", how="left").with_columns(pl.col("n").fill_null(0)).sort("day")


def markdown(rows: list[tuple], header: list[str]) -> str:
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    return "\n".join(lines + ["| " + " | ".join(map(str, r)) + " |" for r in rows]) + "\n"


def weekly(t: pl.Series, start: int, end: int) -> pl.DataFrame:
    first = start + (MONDAY - start) % WEEK
    df = pl.DataFrame({"t": t}).filter(pl.col("t").is_between(first, end, closed="left"))
    df = df.group_by(week=(pl.col("t") - first) // WEEK * WEEK + first).len("n")
    return df.sort("week").with_columns(date=pl.from_epoch("week"))


def plot(all_t: pl.Series, topic_t: pl.Series, cfg: dict, path: Path) -> None:
    lo, hi = cfg["data"]["start_epoch"], cfg["data"]["end_epoch"]
    panels = [
        ("Toàn bộ Hacker News (nghìn bài mỗi tuần)", weekly(all_t, lo, hi), 1000),
        ("Bài về việc dùng AI để làm phần mềm (bài mỗi tuần)", weekly(topic_t, lo, hi), 1),
    ]
    splits = [("Khởi động", lo), ("Train", 1680480000), ("Validation", 1751846400)]
    splits.append(("Test (khóa)", 1767571200))
    fig, axes = plt.subplots(2, 1, figsize=(9, 5.4), sharex=True)
    for ax, (title, d, unit) in zip(axes, panels, strict=True):
        ax.plot(d["date"], d["n"] / unit, color=BLUE, lw=2, solid_capstyle="round")
        ax.set_ylim(0, (d["n"].max() / unit) * 1.18)
        ax.set_title(title, loc="left", fontsize=10, color=INK)
        ax.grid(axis="y", color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.spines["bottom"].set_color(GRID)
        ax.tick_params(colors=MUTED, labelsize=9, length=0)
        for name, when in splits:
            x = pl.from_epoch(pl.Series([when])).item()
            if when > lo:
                ax.axvline(x, color=MUTED, lw=0.8, ls=(0, (3, 3)))
            if ax is axes[0]:
                y = ax.get_ylim()[1] * 0.97
                # Nhãn của đoạn khởi động nằm bên trái vạch Train, các nhãn khác bên phải vạch.
                at, dx, ha = (splits[1][1], -4, "right") if when == lo else (when, 4, "left")
                x = pl.from_epoch(pl.Series([at])).item()
                ax.annotate(name, (x, y), (dx, 0), textcoords="offset points", va="top", ha=ha,
                            fontsize=8, color=MUTED)  # fmt: skip
    fig.tight_layout()
    fig.savefig(path, dpi=180)
    plt.close(fig)


def run() -> None:
    cfg = load_config()
    p, d = cfg["paths"], cfg["data"]
    lo, hi = d["start_epoch"], d["end_epoch"]
    inside = pl.col("t").is_between(lo, hi, closed="left")
    posts = (
        pl.scan_parquet(p["interim"] / "clean" / "*.parquet")
        .select("id", "t", "author")
        .filter(inside)
        .collect()
    )
    raw = pl.scan_parquet(p["raw"] / "*.parquet").select("id").collect()["id"]
    audit = pl.scan_parquet(p["audit"] / "*.parquet").collect().unique("id")
    topic = pl.read_parquet(p["processed"] / "topic.parquet")
    n_cand = (
        pl.scan_parquet(p["interim"] / "candidates" / "*.parquet").select(pl.len()).collect().item()
    )

    all_days = daily_counts(posts["t"], lo, hi)
    top_days = daily_counts(topic["t"], lo, hi)
    order = raw.unique().sort()
    gap = order.diff().fill_null(1)
    n_chars = topic["text"].str.len_chars()
    per_author = topic.group_by("author").len().sort("len", descending=True)["len"]
    # Chỉ tính tuần đủ bảy ngày: 01/01/2023 là Chủ nhật, nên tuần đầu chỉ có một ngày.
    first = lo + (MONDAY - lo) % WEEK
    windows = topic.filter(pl.col("t") >= first).with_columns(w=(pl.col("t") - first) // WEEK)
    thread_share = (
        windows.group_by("w", "root")
        .len()
        .group_by("w")
        .agg(s=pl.col("len").max() / pl.col("len").sum())
    )["s"]
    active = windows.group_by("w").agg(pl.col("author").n_unique())["author"]
    dead = topic.select("id").join(audit, on="id", how="left")["dead"].mean()
    status = posts.join(audit.select("id", "dead"), on="id", how="left")
    dead_all = status["dead"].mean()
    top1 = per_author.head(max(1, len(per_author) // 100)).sum() / per_author.sum()
    dup = topic.filter(pl.col("text").str.len_chars() >= 40)["text"].is_duplicated().mean()

    summary = [
        ("Bài có nội dung, 01/2023–20/12/2026", f"{len(posts):,}"),
        ("Bài qua vòng lọc rộng", f"{n_cand:,}"),
        ("**Bài đúng chủ đề (tập cuối)**", f"{len(topic):,}"),
        ("Tác giả / thread trong tập cuối", f"{len(per_author):,} / {topic['root'].n_unique():,}"),
        ("Số ngày, số ngày trống (HN)", f"{len(all_days)} / {(all_days['n'] == 0).sum()}"),
        ("Ngày ít bài nhất (toàn HN)", f"{all_days['n'].min():,}"),
        ("Số ngày không có bài đúng chủ đề / ngày ít nhất",
         f"{(top_days['n'] == 0).sum()} / {top_days['n'].min()}"),
        ("Dải trên 300 id liên tiếp không có dữ liệu", int((gap > 300).sum())),
        ("id trùng trong tập cuối", int(topic["id"].is_duplicated().sum())),
        ("Bài ≥ 40 ký tự trùng nguyên văn với bài khác", f"{dup:.2%}"),
        ("Độ dài (ký tự) P5 / trung vị / P95",
         " / ".join(f"{n_chars.quantile(q):.0f}" for q in (0.05, 0.5, 0.95))),
        ("1% tác giả nhiều bài nhất chiếm", f"{top1:.1%} số bài"),
        ("Thread lớn nhất chiếm bao nhiêu bài mỗi tuần (trung vị / tối đa)",
         f"{thread_share.median():.1%} / {thread_share.max():.1%}"),
        ("Tác giả khác nhau mỗi tuần (ít nhất / trung vị / nhiều nhất)",
         f"{active.min()} / {active.median():.0f} / {active.max()}"),
        ("Bài bị Hacker News ẩn (`dead`): toàn HN / tập cuối", f"{dead_all:.1%} / {dead:.3%}"),
    ]  # fmt: skip
    month = pl.from_epoch("t").dt.strftime("%Y-%m").alias("m")
    by_month = (
        topic.group_by(month)
        .agg(
            pl.len().alias("n"),
            pl.col("author").n_unique().alias("authors"),
            pl.col("root").n_unique().alias("threads"),
        )
        .join(status.group_by(month).agg(pl.len().alias("all"), pl.col("dead").mean()), on="m")
        .sort("m")
    )
    rows = [
        (r["m"], f"{r['all']:,}", f"{r['n']:,}", f"{r['n'] / r['all']:.1%}", f"{r['authors']:,}",
         f"{r['threads']:,}", f"{r['dead']:.1%}")
        for r in by_month.iter_rows(named=True)
    ]  # fmt: skip
    head = ["Tháng", "Toàn HN", "Đúng chủ đề", "Tỉ lệ", "Tác giả", "Thread", "Bị ẩn (toàn HN)"]
    text = "# S2 — Chất lượng dữ liệu\n\nSinh tự động bởi `narrativecast.data.quality`.\n\n"
    text += markdown(summary, ["Đại lượng", "Giá trị"]) + "\n## Theo tháng\n" + markdown(rows, head)
    p["tables"].mkdir(parents=True, exist_ok=True)
    p["figures"].mkdir(parents=True, exist_ok=True)
    (p["tables"] / "s2_data_quality.md").write_text(text, encoding="utf-8")
    plot(posts["t"], topic["t"], cfg, p["figures"] / "s2_volume.png")
    print(markdown(summary, ["Đại lượng", "Giá trị"]))


if __name__ == "__main__":
    run()
