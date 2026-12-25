"""Bảng chính của S7 (docs/08_direction.md §8) → reports/tables/s7_main.md"""

import os

os.environ.setdefault("OMP_NUM_THREADS", "4")

import numpy as np
import polars as pl

from narrativecast.config import load_config
from narrativecast.forecast import intensity, labels, panel, score
from narrativecast.narratives.space import DAY, epoch

cfg, K = load_config(), ["T", "narrative"]
NAMES = {"C336": "Học, chỉ đếm (C336)", "V3": "Học, thêm ngữ nghĩa (V3)"}
GRID = [(a, e) for a in np.arange(0, 1.01, 0.1) for e in (0.1, 0.25, 0.5, 1.0)]


def scaled(week, count, guess):
    """Quy dự báo của mỗi tuần về đúng tổng số tác giả của tuần đó."""
    code = np.unique(week, return_inverse=True)[1]
    return guess * (np.bincount(code, count) / np.bincount(code, guess))[code]


def blend(week, count, now, long, h):
    """Trộn mức hiện tại và mức dài hạn; tại T chọn trọng số tốt nhất trên nhãn đã chín."""
    tried = np.stack([scaled(week, count, a * now + (1 - a) * long + e) for a, e in GRID])
    raw = np.stack([a * now + (1 - a) * long + e for a, e in GRID])
    loss, out = intensity.deviance(count, tried), np.full(len(count), np.nan)
    for T in np.unique(week):
        past = week + h * DAY <= T
        if past.any():
            out[week == T] = raw[loss[:, past].sum(1).argmin()][week == T]
    return out


def second_counts(h, d=None):
    """Số tác giả trong [T, T+h) theo bộ gán thứ hai."""
    if d is None:
        d = pl.read_parquet("data/interim/s6b/second_panel.parquet")
    inside = pl.col("t").is_between(pl.col("T"), pl.col("T") + h * DAY, closed="left")
    d = d.filter(inside & (pl.col("second") >= 0))
    return d.group_by("T", narrative="second").agg(other=pl.col("author").n_unique())


def table(h):
    views = labels.Views(*panel.load(cfg, "test"))
    times = labels.origins_with_labels(views.times, h, panel.limit_of(cfg, "test"))
    x = pl.concat([intensity.everyone(views, T, cfg["forecast"]).select(*K, "n28") for T in times])
    y = pl.concat([intensity.outcomes(views, T, h) for T in times])
    sem = pl.read_parquet(panel.file_of(cfg, "test", "sem")).select(*K, "hard_long")
    d = x.join(y, on=K).join(sem, on=K).sort(K)
    w, c, n = d["T"].to_numpy(), d["count"].to_numpy().astype(float), d["n28"].to_numpy()
    long = np.expm1(d["hard_long"].to_numpy())
    d = d.with_columns(trộn=pl.Series(blend(w, c, n.astype(float), long, h)))
    lam = pl.read_parquet(panel.file_of(cfg, "test", "intensity")).filter(pl.col("h") == h)
    d = d.join(lam.pivot("model", index=K, values="m").select(*K, *NAMES), on=K)
    return d.join(second_counts(h), on=K, how="left").sort(K)


def main():
    dev, val = cfg["data"]["dev_end_epoch"], epoch(cfg["forecast"]["val_end"])
    first = epoch(cfg["forecast"]["test_first"])
    lines = ["# S7 — Bảng chính: dự báo số tác giả tương lai", "",
             "Mức giảm độ lệch Poisson; dương là tốt hơn. Ngoặc: KTC 95% khối 4 | khối 8 tuần. Test là mô tả (`docs/08_direction.md` §8).", "",
             "| h | Giai đoạn | Tuần | So sánh | Giảm | KTC |", "|---|---|---|---|---|---|"]  # fmt: skip
    pairs = [("giữ nguyên", "trộn"), ("C336", "trộn"), ("V3", "trộn"), ("V3", "C336")]
    for h in cfg["forecast"]["horizons"][::-1]:
        d = table(h)
        end = pl.col("T") + h * DAY
        parts = {
            "train": (end <= dev, "count"),
            "validation": ((pl.col("T") >= dev) & (end <= val), "count"),
            "test, nhãn chính": (pl.col("T") >= first, "count"),
            "test, nhãn thứ hai": (pl.col("T") >= first, "other"),
        }
        for part, (keep, target) in parts.items():
            g = d.filter(keep).drop_nulls("trộn").sort(K)
            w, c = g["T"].to_numpy(), g[target].fill_null(0).to_numpy().astype(float)
            guess = {"giữ nguyên": g["n28"].to_numpy() + 0.25} | {
                m: g[m].to_numpy() for m in ("trộn", *NAMES)
            }
            e = {m: intensity.deviance(c, scaled(w, c, v)) for m, v in guess.items()}
            for a, b in pairs:
                f = lambda i, a=e[a], b=e[b]: 1 - a[i].sum() / b[i].sum()  # noqa: E731
                r = [score.interval(f, w, k, 2000, 0) for k in (4, 8)]
                span = " \\| ".join(f"{lo:+.1%} đến {hi:+.1%}" for lo, hi in r)
                lines.append(
                    f"| {h} | {part} | {len(set(w))} | {a} so với {b} | {f(slice(None)):+.1%} | {span} |"
                )
    open("reports/tables/s7_main.md", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
