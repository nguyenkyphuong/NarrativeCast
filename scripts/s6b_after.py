"""Đọc dự báo đã lưu, không khớp lại gì: nhãn thứ hai, hiệu chỉnh, đăng ký trước.

python scripts/s6b_after.py calibrate train|val|test | second | register
"""

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import polars as pl
from scipy.stats import nbinom

from narrativecast.config import load_config
from narrativecast.direction import model, run
from narrativecast.forecast import score
from narrativecast.narratives.space import DAY, epoch

cfg = load_config()
KEY = ["T", "narrative"]
NOTE = "top5: xác suất nổi bật (ít hơn 5 narrative đông hơn hẳn, từ 5 tác giả), bỏ qua sàn 3 thread"
PAIRS = [("đủ", "tỉ lệ nền"), ("đủ", "trộn"), ("đủ", "trộn + đặc trưng"), ("đủ", "không ngữ nghĩa")]


def saved(stage, h):
    d = pl.read_parquet(f"data/processed/direction/forecast_v2_{stage}.parquet")
    return d.filter(pl.col("h") == h)


def scope(d, stage, h):
    dev, end = cfg["data"]["dev_end_epoch"], pl.col("T") + h * DAY
    first = epoch(cfg["forecast"]["test_first"])
    rule = {"train": end <= dev, "val": pl.col("T") >= dev, "test": pl.col("T") >= first}
    return d.filter(rule[stage] & (pl.col("label") >= 0))


def calibrate(stage):
    out = [f"# S6b — Độ hiệu chỉnh của bản 2, {stage}", "",
           "| h | Xác suất | Nhóm thấp → cao: nói / thật |", "|---|---|---|"]  # fmt: skip  # noqa: E501
    for h in (28, 14, 7):
        g = scope(saved(stage, h), stage, h).filter(pl.col("model") == "đủ")
        a = g.filter(~pl.col("p0").is_nan())
        for u, word in ((2, "tăng"), (0, "giảm")):
            p, y = a[f"p{u}"].to_numpy(), a["label"].to_numpy() == u
            bins = np.array_split(np.argsort(p), 5)
            cells = "; ".join(f"{p[b].mean():.0%} / {y[b].mean():.0%}" for b in bins)
            out.append(f"| {h} | {word} | {cells} |")
        b = g.filter(~pl.col("r").is_nan())
        m, r, c = (b[k].to_numpy().astype(float) for k in ("m", "r", "count"))
        lo, hi = (nbinom.ppf(q, r, r / (r + m)) for q in (0.1, 0.9))
        big = m >= 3
        out.append(f"| {h} | khoảng 80% phủ được | mọi narrative {((c >= lo) & (c <= hi)).mean():.0%};"  # noqa: E501
                   f" dự báo từ 3 người trở lên {((c >= lo) & (c <= hi))[big].mean():.0%} |")  # fmt: skip  # noqa: E501
    text = "\n".join(out) + "\n"
    Path(f"reports/tables/s6b_calibration_{stage}.md").write_text(text)
    print(text)


def second():
    raw = pl.read_parquet("data/interim/s6b/second_panel.parquet").filter(pl.col("second") >= 0)
    out = ["# S6b — Hướng trên test, nhãn thứ hai (MiniLM + phi-4)", "",
           "| h | So sánh | Giảm RPS | KTC khối 4 \\| 8 |", "|---|---|---|---|"]  # fmt: skip  # noqa: E501
    for h in (28, 14, 7):
        got = raw.filter(pl.col("t") < pl.col("T") + h * DAY)
        got = got.group_by("T", narrative="second").agg(other=pl.col("author").n_unique())
        d = scope(saved("test", h), "test", h).filter(
            pl.col("T").is_in(raw["T"].unique().to_list())
        )
        d = d.join(got, on=KEY, how="left").with_columns(pl.col("other").fill_null(0)).sort(KEY)
        by = {k[0]: v for k, v in d.group_by("model", maintain_order=True)}
        P = {k: v.select("p0", "p1", "p2").to_numpy() for k, v in by.items()}
        a = by["đủ"]
        week, n, c = a["T"].to_numpy(), a["n28"].to_numpy(), a["other"].to_numpy()
        code = np.unique(week, return_inverse=True)[1]
        ratio = (np.bincount(code, c) / np.bincount(code, n))[code]
        label = model.direction(c, n, ratio)
        z = ~np.isnan(np.stack(list(P.values()))).any((0, 2))
        e = {k: run.rps(p, label)[z] for k, p in P.items()}
        for x, y in PAIRS:
            f = lambda i, x=e[x], y=e[y]: 1 - x[i].sum() / y[i].sum()  # noqa: E731
            r = [score.interval(f, week[z], k, 1000, 0) for k in (4, 8)]
            span = " \\| ".join(f"{lo:+.1%} đến {hi:+.1%}" for lo, hi in r)
            out.append(f"| {h} | {x} so với {y} | {f(slice(None)):+.1%} | {span} |")
    text = "\n".join(out) + "\n"
    Path("reports/tables/s6b_second.md").write_text(text)
    print(text)


def register():
    """Dự báo h = 28 chưa chín, kèm câu mệnh đề và xác suất vào Top-5 (mô phỏng độc lập)."""
    from narrativecast.forecast import labels, panel
    from narrativecast.forecast.extra import registry

    claims, views = registry(cfg, True).claims, labels.Views(*panel.load(cfg, "test"))
    d = saved("test", 28).filter((pl.col("model") == "đủ") & (pl.col("label") < 0)).sort(KEY)
    rng, rows = np.random.default_rng(cfg["seed"]), []
    for T in sorted(d["T"].unique()):
        g = d.filter(pl.col("T") == T)
        v = views.past(T)
        size = len(v.ids)
        people, rooms = (labels.distinct(v.k, who, size) for who in (v.author, v.root))
        new = set(v.ids[labels.candidates(people, rooms, cfg["forecast"])].tolist())
        m, r = g["m"].to_numpy(), g["r"].to_numpy()
        draw = rng.negative_binomial(r, r / (r + m), size=(20000, len(m)))
        fifth = np.sort(draw, axis=1)[:, -5][:, None]
        top = ((draw >= fifth) & (draw >= cfg["forecast"]["floors"][28][0])).mean(0)
        lo, hi = (nbinom.ppf(q, r, r / (r + m)) for q in (0.1, 0.9))
        for j, x in enumerate(g.iter_rows(named=True)):
            sides = {k: None if np.isnan(x[p]) else round(x[p], 4)
                     for k, p in (("giảm", "p0"), ("chưa rõ", "p1"), ("tăng", "p2"))}  # fmt: skip  # noqa: E501
            rows.append({"T": T, "narrative": x["narrative"], "claim": claims[x["narrative"]],
                         "candidate": x["narrative"] in new, "n28": int(x["n28"]), "mean": round(x["m"], 3), "low80": int(lo[j]),  # noqa: E501
                         "high80": int(hi[j]), "top5": round(float(top[j]), 4)} | sides)  # fmt: skip  # noqa: E501
    path = Path("reports/registered/2026-12-25_h28.json")
    path.parent.mkdir(exist_ok=True)
    text = json.dumps({"h": 28, "note": NOTE, "lock": run.digest(cfg), "rows": rows}, ensure_ascii=False, indent=1)  # noqa: E501
    path.write_text(text + "\n")
    print(path, len(rows), "hàng, sha256", hashlib.sha256(path.read_bytes()).hexdigest())


if __name__ == "__main__":
    {"calibrate": calibrate, "second": second, "register": register}[sys.argv[1]](*sys.argv[2:])
