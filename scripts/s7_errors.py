"""Phân tích lỗi và chọn ba case theo luật (docs/08_direction.md §9) → reports/tables/s7_errors.md"""

import json

import numpy as np
import polars as pl
from s7_main import K, cfg, epoch, intensity, scaled, score, table
from s7_level import matured
from scipy.optimize import minimize_scalar
from scipy.stats import nbinom

from narrativecast.forecast import panel
from narrativecast.narratives.space import DAY

H = 28


def split(name, groups, ways, week):
    """`ways`: (lỗi V3, lỗi trộn) khi biết tổng tuần thật, và khi đặt mức bằng hệ số đã chín."""
    lines = [
        f"| {name} | Hàng | Phần trong tổng lỗi | Biết tổng thật: giảm so với trộn | Không biết tổng: giảm so với trộn |",
        "|---|---|---|---|---|",
    ]
    for label, z in groups.items():
        cells = []
        for e, b in ways:
            f = lambda i, x=e[z], y=b[z]: 1 - x[i].sum() / y[i].sum()  # noqa: E731
            lo, hi = score.interval(f, week[z], 8, 1000, 0)
            cells.append(f"{f(slice(None)):+.1%} ({lo:+.1%} đến {hi:+.1%})")
        e = ways[0][0]
        lines.append(
            f"| {label} | {z.sum()} | {e[z].sum() / e.sum():.0%} | {cells[0]} | {cells[1]} |"
        )
    return [*lines, ""]


def limits(m, a):
    """Khoảng 95% nhị thức âm, phương sai m + a·m²."""
    r = 1 / a
    return (nbinom.ppf(q, r, r / (r + m)) for q in (0.025, 0.975))


def spread(c, m):
    """Độ phân tán hợp lý nhất, chỉ dùng cho hàng validation."""
    f = lambda x: -nbinom.logpmf(c, np.exp(-x), 1 / (1 + m * np.exp(x))).sum()  # noqa: E731
    return float(np.exp(minimize_scalar(f, bounds=(-6, 2), method="bounded").x))


def surprises(c, m, other, a):
    """Hàng ngoài khoảng 95% nhị thức âm và việc nhãn thứ hai có lệch cùng chiều không."""
    lo, hi = limits(m, a)
    up, down = c > hi, c < lo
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
    full = table(H).drop_nulls("trộn")
    W, C = full["T"].to_numpy(), full["count"].to_numpy().astype(float)
    val = (cfg["data"]["dev_end_epoch"] <= W) & (W + H * DAY <= epoch(cfg["forecast"]["val_end"]))
    a = spread(C[val], scaled(W, C, full["V3"].to_numpy())[val])
    full = full.with_columns(
        pl.Series(f"{k} mức", matured(W, C, full[k].to_numpy(), H)) for k in ("V3", "trộn")
    )
    d = full.filter(pl.col("T") >= epoch(cfg["forecast"]["test_first"]))
    d = d.join(pl.read_parquet(panel.file_of(cfg, "test", "alive")), on=K, how="left").sort(K)
    w, n = d["T"].to_numpy(), d["n28"].to_numpy()
    c, o = (d[k].fill_null(0).to_numpy().astype(float) for k in ("count", "other"))
    m, b = (scaled(w, c, d[k].to_numpy()) for k in ("V3", "trộn"))
    e, eb = intensity.deviance(c, m), intensity.deviance(c, b)
    ways = [(e, eb), tuple(intensity.deviance(c, d[f"{k} mức"].to_numpy()) for k in ("V3", "trộn"))]
    age = (w - d["born"].to_numpy()) / DAY
    lines = ["# S7 — Phân tích lỗi của V3 (test, h = 28; mô tả)", ""]
    lines += split(
        "Tuổi",
        {"dưới 28 ngày": age < 28, "28–84 ngày": (age >= 28) & (age < 84), "từ 84 ngày": age >= 84},
        ways,
        w,
    )
    lines += split(
        "Tác giả 28 ngày qua",
        {"0": n == 0, "1–4": (n > 0) & (n < 5), "5–19": (n >= 5) & (n < 20), "từ 20": n >= 20},
        ways,
        w,
    )
    up, down, same = surprises(c, m, (o, scaled(w, o, d["V3"].to_numpy())), a)
    lines += [
        f"Khoảng 95%: nhị thức âm, phương sai m + {a:.2f}·m², độ phân tán học trên validation (bản đầu dùng Poisson nên đếm dư; sửa sau khi soát).",
        "",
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
