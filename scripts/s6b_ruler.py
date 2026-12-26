"""Hướng có phụ thuộc bộ gán nhãn không → reports/tables/s6b_ruler.md

Hậu nghiệm, làm sau khi mở test, do leakage-auditor gợi ra. Bản 2, test; không khớp lại gì.
Ba nhãn: chính (n, c đều của bộ chính); lẫn (n chính, c bộ hai); cùng thước (n, c đều của bộ hai,
n lấy từ bảng của origin T−28 nên chỉ có từ tháng 2/2026 và chỉ với narrative đã sống lúc đó).
"""

import numpy as np
import polars as pl
from s6b_after import KEY, run, saved, scope
from sklearn.metrics import cohen_kappa_score, roc_auc_score

from narrativecast.direction import model
from narrativecast.forecast import score
from narrativecast.narratives.space import DAY

raw = pl.read_parquet("data/interim/s6b/second_panel.parquet")
have = raw["T"].unique().to_list()
raw = raw.filter(pl.col("second") >= 0)


def people(days, name, shift=0):
    got = raw.filter(pl.col("t") < pl.col("T") + days * DAY)
    got = got.group_by("T", narrative="second").agg(pl.col("author").n_unique().cast(pl.Int64).alias(name))
    return got.with_columns(pl.col("T") + shift * DAY)


def cut(n, c, week):
    code = np.unique(week, return_inverse=True)[1]
    return model.direction(c, n, (np.bincount(code, c) / np.bincount(code, n))[code])


def gain(P, label, week, z, a, b):
    x, y = run.rps(P[a], label)[z], run.rps(P[b], label)[z]

    def f(i):
        return 1 - x[i].sum() / y[i].sum()

    lo, hi = score.interval(f, week[z], 8, 1000, 0)
    return f"{f(slice(None)):+.1%} ({lo:+.1%} đến {hi:+.1%})"


out = ["# S6b — Hướng có phụ thuộc bộ gán nhãn không (test, hậu nghiệm)", "", __doc__.split("\n\n")[1],  # noqa: E501
       "| h | Nhãn | Hàng | Giảm / chưa rõ / tăng | κ với nhãn chính | Đủ so với trộn | Đủ so với tỉ lệ nền "  # noqa: E501
       "| Đủ so với hằng số tốt nhất của nhãn đó | AUC tăng (đủ / trộn) | AUC giảm (đủ / trộn) |",
       "|---|---|---|---|---|---|---|---|---|---|"]  # fmt: skip
for h in (28, 14, 7):
    d = scope(saved("test", h), "test", h).filter(pl.col("T").is_in(have))
    d = d.join(people(h, "c2"), on=KEY, how="left").join(people(28, "n2", 28), on=KEY, how="left")
    d = d.with_columns(pl.col("c2", "n2").fill_null(0)).sort(KEY)
    by = {k[0]: v for k, v in d.group_by("model", maintain_order=True)}
    P = {k: v.select("p0", "p1", "p2").to_numpy() for k, v in by.items()}
    a = by["đủ"]
    week, n, c2, n2 = (a[k].to_numpy() for k in ("T", "n28", "c2", "n2"))
    main = a["label"].to_numpy()
    ok = ~np.isnan(np.stack(list(P.values()))).any((0, 2))
    past = np.isin(week - 28 * DAY, have) & (n2 >= model.ACTIVE)
    same = np.ones(len(n), int)
    early = np.isin(week - 28 * DAY, have)
    same[early] = cut(n2[early], c2[early], week[early])
    kinds = {"chính": (main, ok), "lẫn": (cut(n, c2, week), ok), "cùng thước": (same, ok & past),
             "chính, cùng tập hàng": (main, ok & past)}  # fmt: skip
    for name, (label, z) in kinds.items():
        share = np.bincount(label[z], minlength=3) / z.sum()
        P["hằng số"] = np.tile(share, (len(n), 1))
        auc = [" / ".join(f"{roc_auc_score(label[z] == u, P[m][z][:, u]):.2f}" for m in ("đủ", "trộn"))  # noqa: E501
               for u in (2, 0)]  # fmt: skip
        out.append(
            f"| {h} | {name} | {z.sum()} | {share[0]:.0%} / {share[1]:.0%} / {share[2]:.0%} "
            f"| {cohen_kappa_score(main[z], label[z]):.2f} | {gain(P, label, week, z, 'đủ', 'trộn')} "  # noqa: E501
            f"| {gain(P, label, week, z, 'đủ', 'tỉ lệ nền')} | {gain(P, label, week, z, 'đủ', 'hằng số')} "  # noqa: E501
            f"| {auc[0]} | {auc[1]} |"
        )
text = "\n".join(out) + "\n"
open("reports/tables/s6b_ruler.md", "w").write(text)
print(text)
