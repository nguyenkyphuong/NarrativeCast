"""Vì sao lợi thế của hệ thống có thể không lan sang người đo khác? → reports/tables/s7_halves.md

Cùng bộ gán chính, cùng narrative, cùng thời gian. Chia ngẫu nhiên tác giả làm hai nửa A, B. Mô hình chỉ
thấy nửa A (học và dự báo); chấm hướng bằng số đếm của A (như cách chấm chính: n vừa là đầu vào vừa là mốc
của nhãn) và của B (mốc đo độc lập). Phần mất đi khi chuyển từ A sang B là phần "đoán được" chỉ nhờ nhiễu
của chính mốc đo (n lỡ cao thì sau đó giảm). Bản không ngữ nghĩa, logistic, h = 28, validation; không đụng test.
"""

import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import polars as pl

sys.path.insert(0, "scripts")
from s7_arbiter_report import KEY, rho

from narrativecast.config import load_config
from narrativecast.direction import model, run, table
from narrativecast.forecast import labels, panel
from narrativecast.forecast.intensity import deviance

H, SPLITS = 28, 8


def views(rows, alive, keep):
    """Bài của tác giả ngoài nửa này coi như không được gán."""
    return labels.Views(rows.filter(keep), alive)


def one(seed):
    cfg = load_config()
    rows, alive = panel.load(cfg, "val")
    people = np.sort(rows["author"].unique().to_numpy())
    half = people[np.random.default_rng(seed).random(len(people)) < 0.5]
    inside, limit = pl.col("author").is_in(half.tolist()), panel.limit_of(cfg, "val")
    a, b = views(rows, alive, inside), views(rows, alive, ~inside)
    d = table.build(a, cfg["forecast"]).with_columns(
        hard_long=(4 * pl.col("ema64")).log1p(), **{c: pl.lit(0.0) for c in model.SEMANTIC})  # fmt: skip
    x = d.join(table.target(a, H, limit), on=KEY, how="left")
    got = model.run(x, H, seed, every=4)
    other = table.build(b, cfg["forecast"]).select(*KEY, nb="n28")
    other = other.join(table.target(b, H, limit).select(*KEY, cb="count"), on=KEY).sort(KEY)
    by = {k[0]: v.sort(KEY).join(other, on=KEY, how="inner") for k, v in got.group_by("model")}
    o = by["trộn"]
    na, ca, nb, cb = (o[k].cast(pl.Float64).to_numpy() for k in ("n28", "count", "nb", "cb"))
    T = o["T"].to_numpy()
    code = np.unique(T, return_inverse=True)[1]
    P = {k: by[k].select("p0", "p1", "p2").to_numpy() for k in ("không ngữ nghĩa", "trộn")}
    z = (T >= cfg["data"]["dev_end_epoch"]) & (na >= 3) & (nb >= 3)
    z &= ~np.isnan(np.stack(list(P.values()))).any((0, 2)) & ~np.isnan(ca)
    out = []
    for n, c in ((na, ca), (nb, cb)):
        ratio = (np.bincount(code, np.nan_to_num(c)) / np.maximum(np.bincount(code, n), 1))[code]
        y = model.direction(np.nan_to_num(c), n, ratio)[z]
        delta = (np.log((c + 0.5) / (n + 0.5)) - np.log(ratio))[z]
        e = {k: run.rps(v[z], y).sum() for k, v in P.items()}
        flat = run.rps(np.tile(np.bincount(y, minlength=3) / len(y), (len(y), 1)), y).sum()
        up = P["không ngữ nghĩa"][z][:, 2] - P["không ngữ nghĩa"][z][:, 0]
        out += [1 - e["không ngữ nghĩa"] / flat, 1 - e["không ngữ nghĩa"] / e["trộn"],
                1 - e["trộn"] / flat, rho(up, delta)]  # fmt: skip
    # Chia phần: dự báo số tác giả tương lai, mỗi tuần quy về đúng tổng của nửa được chấm.
    m = {k: by[k]["m"].to_numpy() for k in ("không ngữ nghĩa", "trộn", "giữ nguyên")}
    for near in (T >= 0, na >= 3):
        q = (T >= cfg["data"]["dev_end_epoch"]) & ~np.isnan(ca) & ~np.isnan(m["trộn"]) & near
        q &= ~np.isnan(m["không ngữ nghĩa"])
        for c in (ca, cb):
            loss = {}
            for k, v in m.items():
                top, low = np.bincount(code[q], c[q]), np.bincount(code[q], v[q])
                loss[k] = deviance(c[q], v[q] * (top / np.maximum(low, 1e-9))[code[q]]).sum()
            out += [1 - loss["không ngữ nghĩa"] / loss[k] for k in ("giữ nguyên", "trộn")]
    return [z.sum(), *out]


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as pool:
        got = np.array(list(pool.map(one, range(SPLITS))))
    lines = ["# S7 — Bao nhiêu phần là đoán nhiễu của chính mốc đo (validation, h = 28)", "",
             f"Mô hình chỉ thấy nửa tác giả A. {SPLITS} lần chia; trung bình (nhỏ nhất đến lớn nhất); "
             f"khoảng {got[:, 0].mean():.0f} hàng mỗi lần, n ≥ 3 ở cả hai nửa.", "",
             "| Chấm bằng | Hơn hằng số | Hơn trộn | Trộn hơn hằng số | Spearman dự báo–Δ |", "|---|---|---|---|---|"]  # fmt: skip
    for name, k in (("nửa A (mốc trùng đầu vào)", 1), ("nửa B (mốc độc lập)", 5)):
        cell = [f"{got[:, j].mean():+.1%} ({got[:, j].min():+.1%} đến {got[:, j].max():+.1%})" for j in range(k, k + 3)]  # fmt: skip  # noqa: E501
        r = got[:, k + 3]
        lines.append(f"| {name} | {' | '.join(cell)} | {r.mean():.2f} ({r.min():.2f} đến {r.max():.2f}) |")  # fmt: skip
    lines += ["", "Cùng dự báo, nhưng đích là **số tác giả tương lai** (chia phần theo tổng thật của tuần, độ lệch Poisson):", "",
              "| Hàng | Chấm bằng | Hơn giữ nguyên | Hơn trộn |", "|---|---|---|---|"]  # fmt: skip  # noqa: E501
    names = [(r, k) for r in ("mọi narrative", "n ≥ 3 ở nửa A") for k in ("nửa A", "nửa B")]
    for i, (r, k) in enumerate(names):
        cell = [f"{got[:, j].mean():+.1%} ({got[:, j].min():+.1%} đến {got[:, j].max():+.1%})" for j in (9 + 2 * i, 10 + 2 * i)]  # fmt: skip  # noqa: E501
        lines.append(f"| {r} | {k} | {cell[0]} | {cell[1]} |")
    open("reports/tables/s7_halves.md", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
