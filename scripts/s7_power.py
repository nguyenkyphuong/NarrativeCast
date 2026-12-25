"""Phép trọng tài (07_arbiter.md §4) có đủ sức thấy tín hiệu không? → reports/tables/s7_power.md

Giả định thuận lợi nhất: sự thật đúng bằng nhãn bộ gán chính, nơi hệ thống đã được biết là hơn hằng số.
Giữ ngẫu nhiên một phần tác giả của bộ chính, dựng lại n, c, nhãn, rồi chấm Q2, Q3 y như với trọng tài.
Không đọc nhãn nào của trọng tài. Ý tưởng từ bản soát của GPT-6.2 (docs/external/s7_review_code_codex.md).
"""

import sys

import numpy as np
import polars as pl

sys.path.insert(0, "scripts")
from s7_arbiter import tables
from s7_arbiter_report import KEY, H, counts, measure, rho, shift

from narrativecast.direction import model, run

DRAWS, REPEAT = 1000, 40


def low(a, b, unit, rng):
    """Cận dưới KTC 95% của mức giảm 1 − Σa/Σb, bootstrap theo đơn vị."""
    code = np.unique(unit, return_inverse=True)[1]
    A, B = np.bincount(code, a), np.bincount(code, b)
    w = rng.multinomial(len(A), np.full(len(A), 1 / len(A)), size=DRAWS)
    return np.quantile(1 - (w @ A) / (w @ B), 0.025)


def main():
    out = ["# S7 — Phép chấm bằng trọng tài có đủ sức không (h = 28)", "",
           "Sự thật giả định là nhãn bộ gán chính; giữ ngẫu nhiên một phần tác giả rồi chấm lại Q2, Q3.",
           f"{REPEAT} lần rút mỗi dòng. \"Đạt\" cần cả hai KTC trên 0, như luật.", "",
           "| Giai đoạn | Giữ tác giả | Hàng chấm | n trung vị | Q2: hơn hằng số | Q2 đạt | Q3: hơn trộn | Q3 đạt | Spearman dự báo–Δ |",
           "|---|---|---|---|---|---|---|---|---|"]  # fmt: skip  # noqa: E501
    for stage in ("val", "test"):
        rows, alive = tables(stage)
        rows = rows.filter(pl.col("narrative") >= 0).select(*KEY, "author", "t")
        order = alive.select(KEY).sort(KEY)
        full = measure(counts(rows, alive))
        saved = pl.read_parquet(f"data/processed/direction/forecast_v2_{stage}.parquet")
        saved = saved.filter(pl.col("h") == H).with_columns(pl.col("T").cast(pl.Int64))
        P = {k: order.join(saved.filter(pl.col("model") == k), on=KEY, how="left").select("p0", "p1", "p2").to_numpy() for k in ("đủ", "trộn")}  # fmt: skip  # noqa: E501
        whole = ~np.isnan(P["đủ"]).any(1) & ~np.isnan(P["trộn"]).any(1) & (full[0] >= model.ACTIVE)
        week, who = order["T"].to_numpy(), order["narrative"].to_numpy()
        people, code = np.unique(rows["author"].to_numpy(), return_inverse=True)
        for keep in (1.0, 0.75, 0.5, 0.25):
            rng, got = np.random.default_rng(0), []
            for _ in range(1 if keep == 1 else REPEAT):
                side = rng.random(len(people))[code] < keep
                n, d, y = measure(counts(rows.filter(pl.Series(side)), alive))
                z = whole & (n >= model.ACTIVE)
                y, w, g = y[z], week[z], who[z]
                p = {k: shift(v[z], y, full[2][z], w) for k, v in P.items()}
                p["hằng số"] = np.tile(np.bincount(y, minlength=3) / len(y), (len(y), 1))
                e = {k: run.rps(v, y) for k, v in p.items()}
                cell = [z.sum(), np.median(n[whole])]
                for other in ("hằng số", "trộn"):
                    ok = min(low(e["đủ"], e[other], u, rng) for u in (w, g)) > 0
                    cell += [1 - e["đủ"].sum() / e[other].sum(), ok]
                got.append([*cell, rho(P["đủ"][z][:, 2] - P["đủ"][z][:, 0], d[z])])
            m = np.mean(got, 0)
            out.append(f"| {stage} | {keep:.0%} | {m[0]:.0f} | {m[1]:.0f} | {m[2]:+.1%} | {m[3]:.0%} | {m[4]:+.1%} | {m[5]:.0%} | {m[6]:.2f} |")  # fmt: skip  # noqa: E501
    open("reports/tables/s7_power.md", "w").write("\n".join(out) + "\n")
    print("\n".join(out[5:]))


if __name__ == "__main__":
    main()
