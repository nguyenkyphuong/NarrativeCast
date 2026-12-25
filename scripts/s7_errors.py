"""Phân tích lỗi và chọn ba case theo luật (docs/08_direction.md §9) → reports/tables/s7_errors.md"""

import json

import numpy as np
import polars as pl
from s7_main import K, cfg, epoch, intensity, scaled, table
from scipy.stats import poisson

from narrativecast.forecast import panel
from narrativecast.narratives.space import DAY

H = 28


def split(name, groups, e, b):
    lines = [
        f"| {name} | Hàng | Phần trong tổng lỗi | Lỗi mỗi hàng | Giảm so với trộn |",
        "|---|---|---|---|---|",
    ]
    for label, z in groups.items():
        lines.append(
            f"| {label} | {z.sum()} | {e[z].sum() / e.sum():.0%} | {e[z].mean():.2f} | {1 - e[z].sum() / b[z].sum():+.1%} |"
        )
    return [*lines, ""]


def surprises(c, m, other):
    """Hàng ngoài khoảng 95% và việc nhãn thứ hai có lệch cùng chiều không."""
    up, down = c > poisson.ppf(0.975, m), c < poisson.ppf(0.025, m)
    ratio = np.divide(other[0], other[1])
    same = (up & (ratio > 1.25)) | (down & (ratio < 0.8))
    return up, down, same


def pick(d):
    n, c = pl.col("n28"), pl.col("count")
    rise = (c >= 8) & (c >= 1.5 * n)
    rules = {
        "đúng": (rise, pl.col("loss_blend") - pl.col("loss")),
        "báo động giả": (
            (pl.col("V3") >= 8) & (pl.col("V3") >= 1.2 * n) & (c <= n),
            pl.col("loss"),
        ),
        "bỏ sót": (rise, pl.col("loss")),
    }
    used, out = [], {}
    for name, (keep, by) in rules.items():
        r = d.filter(keep & ~pl.col("narrative").is_in(used)).sort(by, descending=True)
        out[name] = (len(r), r.row(0, named=True)) if len(r) else (0, None)
        used += [r["narrative"][0]] if len(r) else []
    return out


def main():
    d = table(H).filter(pl.col("T") >= epoch(cfg["forecast"]["test_first"])).drop_nulls("trộn")
    d = d.join(pl.read_parquet(panel.file_of(cfg, "test", "alive")), on=K, how="left").sort(K)
    w, n = d["T"].to_numpy(), d["n28"].to_numpy()
    c, o = (d[k].fill_null(0).to_numpy().astype(float) for k in ("count", "other"))
    m, b = (scaled(w, c, d[k].to_numpy()) for k in ("V3", "trộn"))
    e, eb = intensity.deviance(c, m), intensity.deviance(c, b)
    age = (w - d["born"].to_numpy()) / DAY
    lines = ["# S7 — Phân tích lỗi của V3 (test, h = 28; mô tả)", ""]
    lines += split(
        "Tuổi",
        {"dưới 28 ngày": age < 28, "28–84 ngày": (age >= 28) & (age < 84), "từ 84 ngày": age >= 84},
        e,
        eb,
    )
    lines += split(
        "Tác giả 28 ngày qua",
        {"0": n == 0, "1–4": (n > 0) & (n < 5), "5–19": (n >= 5) & (n < 20), "từ 20": n >= 20},
        e,
        eb,
    )
    up, down, same = surprises(c, m, (o, scaled(w, o, d["V3"].to_numpy())))
    lines += [
        "| Bất ngờ | Hàng | Phần trong tổng lỗi | Nhãn thứ hai lệch cùng chiều |",
        "|---|---|---|---|",
    ]
    for label, z in {"bùng lên": up, "tụt xuống": down, "trong khoảng 95%": ~up & ~down}.items():
        agree = f"{same[z].mean():.0%}" if label != "trong khoảng 95%" else "–"
        lines.append(
            f"| {label} | {z.sum()} ({z.mean():.0%}) | {e[z].sum() / e.sum():.0%} | {agree} |"
        )
    ratio = o / np.maximum(scaled(w, o, d["V3"].to_numpy()), 1e-9)
    lines += [
        "",
        f"Mức nền: trong mọi hàng, nhãn thứ hai trên 1,25 ở {np.mean(ratio > 1.25):.0%}, dưới 0,8 ở {np.mean(ratio < 0.8):.0%}.",
        "",
    ]
    raw = d.with_columns(
        loss=pl.Series(intensity.deviance(c, d["V3"].to_numpy())),
        loss_blend=pl.Series(intensity.deviance(c, d["trộn"].to_numpy())),
    )
    chosen = pick(raw)
    lines += [
        "| Case | Số hàng đủ điều kiện | T | Narrative | n28 | Dự báo V3 | Trộn | Thật | Nhãn thứ hai |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for name, (size, r) in chosen.items():
        if r:
            day = np.datetime64(r["T"], "s").astype("datetime64[D]")
            lines.append(
                f"| {name} | {size} | {day} | {r['narrative']} | {r['n28']} | {r['V3']:.1f} | {r['trộn']:.1f} | {r['count']} | {r['other'] or 0} |"
            )
    open("reports/tables/s7_errors.md", "w").write("\n".join(lines) + "\n")
    json.dump(
        {k: [r["T"], r["narrative"]] for k, (_, r) in chosen.items() if r},
        open("data/interim/s6b/cases.json", "w"),
    )
    print("\n".join(lines))


if __name__ == "__main__":
    main()
