"""Lợi thế về hướng có còn khi mốc đo là người khác không? → reports/tables/s7_halves_<val|test>.md

Cùng bộ gán chính, cùng narrative, cùng thời gian. Chia ngẫu nhiên tác giả làm hai nửa A, B. Mô hình chỉ thấy
nửa A (học và dự báo). Nhãn hướng cần mốc n và tương lai c; mỗi thứ lấy từ A hoặc B, nên có bốn cách chấm.
Cột "mốc A" giống cách chấm chính (n vừa là đầu vào vừa là mốc của nhãn). Bản không ngữ nghĩa, logistic, h = 28.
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
from narrativecast.narratives.space import epoch

H, SPLITS = 28, 8


def views(rows, alive, keep):
    """Bài của tác giả ngoài nửa này coi như không được gán."""
    return labels.Views(rows.filter(keep), alive)


def one(job):
    seed, stage = job
    cfg = load_config()
    begin = cfg["data"]["dev_end_epoch"] if stage == "val" else epoch(cfg["forecast"]["test_first"])
    rows, alive = panel.load(cfg, stage)
    people = np.sort(rows["author"].unique().to_numpy())
    half = people[np.random.default_rng(seed).random(len(people)) < 0.5]
    inside, limit = pl.col("author").is_in(half.tolist()), panel.limit_of(cfg, stage)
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
    z = (T >= begin) & (na >= 3) & (nb >= 3)
    z &= ~np.isnan(np.stack(list(P.values()))).any((0, 2)) & ~np.isnan(ca)
    out = []
    for n, c in ((na, ca), (na, cb), (nb, ca), (nb, cb)):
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
        q = (T >= begin) & ~np.isnan(ca) & ~np.isnan(m["trộn"]) & near
        q &= ~np.isnan(m["không ngữ nghĩa"])
        for c in (ca, cb):
            loss = {}
            for k, v in m.items():
                top, low = np.bincount(code[q], c[q]), np.bincount(code[q], v[q])
                loss[k] = deviance(c[q], v[q] * (top / np.maximum(low, 1e-9))[code[q]]).sum()
            out += [1 - loss["không ngữ nghĩa"] / loss[k] for k in ("giữ nguyên", "trộn")]
    return [z.sum(), *out]


def cell(got, j, kind="{:+.1%}"):
    x = got[:, j]
    return f"{kind.format(x.mean())} ({kind.format(x.min())} đến {kind.format(x.max())})"


if __name__ == "__main__":
    stage = sys.argv[1]
    with ProcessPoolExecutor(4) as pool:
        got = np.array(list(pool.map(one, [(k, stage) for k in range(SPLITS)])))
    lines = [f"# S7 — Lợi thế về hướng khi mốc đo là người khác ({stage}, h = 28)", "",
             f"Mô hình chỉ thấy nửa tác giả A. {SPLITS} lần chia; trung bình (nhỏ nhất đến lớn nhất, không phải KTC); "
             f"khoảng {got[:, 0].mean():.0f} hàng mỗi lần, n ≥ 3 ở cả hai nửa.", "",
             "| Mốc n | Tương lai c | Hơn hằng số | Hơn trộn | Trộn hơn hằng số | Spearman dự báo–Δ |", "|---|---|---|---|---|---|"]  # fmt: skip  # noqa: E501
    for i, (n, c) in enumerate((("A (đầu vào)", "A"), ("A (đầu vào)", "B"), ("B (người khác)", "A"), ("B (người khác)", "B"))):  # noqa: E501
        k = 1 + 4 * i
        lines.append(f"| {n} | {c} | {cell(got, k)} | {cell(got, k + 1)} | {cell(got, k + 2)} | {cell(got, k + 3, '{:.2f}')} |")  # noqa: E501
    lines += ["", "Cùng dự báo, đích là **thị phần tương lai** (chia tổng thật của tuần cho các narrative, độ lệch Poisson):", "",
              "| Hàng | Chấm bằng | Hơn giữ nguyên | Hơn trộn |", "|---|---|---|---|"]  # fmt: skip  # noqa: E501
    names = [(r, k) for r in ("mọi narrative", "n ≥ 3 ở nửa A") for k in ("nửa A", "nửa B")]
    for i, (r, k) in enumerate(names):
        lines.append(f"| {r} | {k} | {cell(got, 17 + 2 * i)} | {cell(got, 18 + 2 * i)} |")
    open(f"reports/tables/s7_halves_{stage}.md", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
