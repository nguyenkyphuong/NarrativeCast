"""Phân tích lỗi của hệ thống S6b (docs/07_arbiter.md §7) → reports/tables/s7_system.md"""

import json
from pathlib import Path

import numpy as np
import polars as pl
from s6b_after import KEY, run, saved, scope
from s7_arbiter import POOL, folder, origins, tables
from s7_arbiter_report import counts, measure
from s7_read_open import reading
from scipy.stats import nbinom

from narrativecast.config import load_config
from narrativecast.direction import model
from narrativecast.forecast import panel, score
from narrativecast.forecast.extra import registry
from narrativecast.narratives.space import DAY

cfg, H = load_config(), 28


def judged() -> pl.DataFrame:
    """Hướng theo trọng tài ở các origin đã đọc."""
    rows, alive = tables("test")
    said, _ = reading(folder("test"), *POOL)
    pairs = rows.select("T", "post_id", "t", "author").join(said, on="post_id")
    d = counts(pairs.join(alive.select(KEY), on=KEY), alive)
    n, _, y = measure(d)
    y = np.where(n >= model.ACTIVE, y, -1)
    return d.select(*KEY, nA="n", cA="c").with_columns(yA=pl.Series(y))


def gains(name, groups, e, week):
    out = [f"| {name} | Hàng | RPS mỗi hàng | So với trộn (KTC khối 8) | So với tỉ lệ nền |",
           "|---|---|---|---|---|"]  # fmt: skip
    for label, z in groups.items():
        cells = []
        for other in ("trộn", "tỉ lệ nền"):
            f = lambda i, a=e["đủ"][z], b=e[other][z]: 1 - a[i].sum() / b[i].sum()  # noqa: E731
            lo, hi = score.interval(f, week[z], 8, 1000, 0)
            cells.append(f"{f(slice(None)):+.1%} ({lo:+.1%} đến {hi:+.1%})")
        out.append(f"| {label} | {z.sum()} | {e['đủ'][z].mean():.2f} | {' | '.join(cells)} |")
    return [*out, ""]


def voice(P, y, who):
    """Hệ thống chỉ nói khi đủ chắc: đúng rõ, ngược hẳn, và xác suất nó nêu."""
    out = []
    for name in ("đủ", "trộn + đặc trưng"):
        p = P[name]
        side = np.where(p[:, 2] >= p[:, 0], 2, 0)
        sure = p[np.arange(len(p)), side]
        for t in (0.3, 0.4, 0.5, 0.6):
            for u, word in ((2, "tăng"), (0, "giảm")):
                z = (sure >= t) & (side == u) & (y >= 0)
                if z.any():
                    out.append(f"| {who} | {name} | {t} | {word} | {z.sum()} | {sure[z].mean():.0%} "
                               f"| {(y[z] == u).mean():.0%} | {(y[z] == 2 - u).mean():.0%} |")  # fmt: skip  # noqa: E501
    return out


def pick(d: pl.DataFrame) -> dict:
    d = d.filter(pl.col("T").is_in(origins("test")) & (pl.col("n28") >= 5))
    rules = {"đúng": (2, True), "báo động giả": (0, True), "bỏ sót": (2, False)}
    used, out = [], {}
    for name, (y, high) in rules.items():
        r = d.filter((pl.col("label") == y) & ~pl.col("narrative").is_in(used))
        out[name] = (
            len(r),
            r.sort(["p2", *KEY], descending=[high, False, False]).row(0, named=True),
        )  # noqa: E501
        used.append(out[name][1]["narrative"])
    return out


def main():
    if not Path("data/interim/s7/frozen_test.json").exists():
        raise SystemExit("chưa khóa danh sách lô: chạy s7_arbiter.py freeze test trước")
    d = scope(saved("test", H), "test", H).with_columns(pl.col("T").cast(pl.Int64)).sort(KEY)
    by = {k[0]: v for k, v in d.group_by("model", maintain_order=True)}
    P = {k: v.select("p0", "p1", "p2").to_numpy() for k, v in by.items()}
    ok = ~np.isnan(np.stack(list(P.values()))).any((0, 2))
    P = {k: v[ok] for k, v in P.items()}
    a = by["đủ"].filter(pl.Series(ok))
    alive = pl.read_parquet(panel.file_of(cfg, "test", "alive"))
    a = a.join(alive, on=KEY, how="left", maintain_order="left")
    a = a.join(judged(), on=KEY, how="left", maintain_order="left")
    week, y, n = (a[k].to_numpy() for k in ("T", "label", "n28"))
    age = (week - a["born"].to_numpy()) / DAY
    e = {k: run.rps(v, y) for k, v in P.items()}
    out = ["# S7 — Hệ thống S6b tốt ở đâu, sai ở đâu (test, h = 28; mô tả)", "",
           "Luật: `docs/07_arbiter.md` §7. Sinh bởi `scripts/s7_system.py`.", ""]  # fmt: skip
    out += gains(
        "Tuổi narrative",
        {"dưới 28 ngày": age < 28, "28–84 ngày": (age >= 28) & (age < 84), "từ 84 ngày": age >= 84},
        e,
        week,
    )  # noqa: E501
    out += gains(
        "Tác giả 28 ngày qua",
        {"3–4": n < 5, "5–9": (n >= 5) & (n < 10), "10–19": (n >= 10) & (n < 20), "từ 20": n >= 20},
        e,
        week,
    )  # noqa: E501
    out += [
        "| Chấm bằng | Mô hình | Chỉ nói khi chắc từ | Nói | Số lần | Nó nêu | Đúng rõ | Ngược hẳn |",
        "|---|---|---|---|---|---|---|---|",
    ]  # noqa: E501
    out += voice(P, y, "bộ gán chính")
    out += voice(P, a["yA"].fill_null(-1).to_numpy(), "trọng tài")

    b = scope(saved("test", H), "test", H).filter(
        (pl.col("model") == "đủ") & pl.col("r").is_not_nan()
    )  # noqa: E501
    m, r, c = (b[k].to_numpy().astype(float) for k in ("m", "r", "count"))
    lo, hi = (nbinom.ppf(q, r, r / (r + m)) for q in (0.025, 0.975))
    loss = run.crps(m, r, c)
    out += ["", "| Số người thật | Hàng | Phần trong tổng CRPS |", "|---|---|---|"]
    for label, z in {
        "trên khoảng 95%": c > hi,
        "dưới khoảng 95%": c < lo,
        "trong khoảng": (c >= lo) & (c <= hi),
    }.items():  # noqa: E501
        out.append(f"| {label} | {z.sum()} ({z.mean():.1%}) | {loss[z].sum() / loss.sum():.0%} |")

    claims, words = registry(cfg, True).claims, {0: "giảm", 1: "chưa rõ", 2: "tăng", -1: "quá ít"}
    rows = panel.load(cfg, "test")[0].filter(pl.col("T").is_in(origins("test")))
    out += [
        "",
        "| Case | Số hàng đủ điều kiện | T | Mệnh đề | p giảm / chưa rõ / tăng | Số người: trước → dự báo → thật | Nhãn chính | Trọng tài: trước → sau, hướng | Theo tuần (4 trước \\| 4 sau) |",
        "|---|---|---|---|---|---|---|---|---|",
    ]  # noqa: E501
    cases = {}
    for name, (size, x) in pick(a).items():
        T, k = x["T"], x["narrative"]
        cases[name] = [T, k]
        g = rows.filter((pl.col("T") == T) & (pl.col("narrative") == k))
        g = dict(
            g.group_by(w=(pl.col("t") - T) // (7 * DAY))
            .agg(pl.col("author").n_unique())
            .iter_rows()
        )  # noqa: E501
        g = [str(g.get(w, 0)) for w in range(-4, 4)]
        out.append(f"| {name} | {size} | {np.datetime64(T, 's').astype('datetime64[D]')} | {claims[k]} "
                   f"| {x['p0']:.0%} / {x['p1']:.0%} / {x['p2']:.0%} | {x['n28']:.0f} → {x['m']:.1f} → {x['count']} "  # noqa: E501
                   f"| {words[x['label']]} | {x['nA']} → {x['cA']}, {words[x['yA']]} | {', '.join(g[:4])} \\| {', '.join(g[4:])} |")  # fmt: skip  # noqa: E501
    Path("data/interim/s7/cases.json").write_text(json.dumps(cases))
    text = "\n".join(out) + "\n"
    Path("reports/tables/s7_system.md").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
