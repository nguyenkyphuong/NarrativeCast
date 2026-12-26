"""Chấm dự báo đăng ký trước theo các luật trong reports/registered/.

M=narrativecast.registered.score
python -m $M check                     # dựng lại nhãn đã lưu của các origin đã chín
python -m $M run <ngày cuối dữ liệu> <tên bảng> <origin> [origin ...] [--main]
    → reports/registered/<tên bảng>.md; `--main`: chưa có điểm bộ gán hai
"""

from __future__ import annotations

import json
import sys

import numpy as np
import polars as pl
from sklearn.metrics import cohen_kappa_score

from narrativecast.config import ROOT, load_config
from narrativecast.direction import model
from narrativecast.direction.run import crps, rps
from narrativecast.forecast import panel
from narrativecast.forecast.intensity import deviance
from narrativecast.narratives.space import DAY, epoch
from narrativecast.registered.collect import HOME

KEY = ["T", "narrative"]
FORECAST = "data/processed/direction/forecast_v2_test.parquet"
REGISTERED = ROOT / "reports/registered/2026-12-25_h28.json"
NAMES = ["giảm", "chưa rõ", "tăng"]


def forecasts() -> pl.DataFrame:
    return pl.read_parquet(ROOT / FORECAST).filter(pl.col("h") == 28).cast({"T": pl.Int64})


def registered() -> pl.DataFrame:
    return pl.DataFrame(json.loads(REGISTERED.read_text())["rows"], infer_schema_length=None)


def entries(T: int) -> pl.DataFrame:
    """Dự báo của mọi mô hình tại T; hệ thống lấy đúng số trong tệp đăng ký, không lấy bản chưa làm tròn."""
    f, name = forecasts().filter(pl.col("T") == T), {"mean": "m", "giảm": "p0", "chưa rõ": "p1"}
    name |= {"tăng": "p2"}
    reg = registered().select(*KEY, *(pl.col(a).cast(pl.Float64).alias(b) for a, b in name.items()))
    ours = f.filter(pl.col("model") == "đủ")
    fixed = ours.update(reg, on=KEY, how="left")
    return pl.concat([fixed.select(f.columns), f.filter(pl.col("model") != "đủ")])


def covered(end: int, last: int) -> None:
    """Dữ liệu phải tới sát `end`: Hacker News không im quá một giờ."""
    if last < end - 3600:
        raise ValueError("bài tải về chưa tới ngày cuối được yêu cầu")


def people(rows: pl.DataFrame, column: str, name: str) -> pl.DataFrame:
    """Số tác giả khác nhau của mỗi (T, narrative)."""
    got = rows.filter(pl.col(column) >= 0).group_by("T", narrative=column)
    return got.agg(pl.col("author").n_unique().cast(pl.Int64).alias(name))


def label(n: np.ndarray, c: np.ndarray) -> np.ndarray:
    """Hướng của một origin; tỉ lệ mốc tính trên mọi narrative còn sống."""
    n, c = np.asarray(n, float), np.asarray(c, float)  # số không dấu làm 0 − 1 tràn
    return model.direction(c, n, c.sum() / n.sum())


def old_rows(cfg: dict) -> pl.DataFrame:
    """Bài tương lai của từng origin trong kho đã khóa, nhãn hai bộ gán."""
    main = pl.read_parquet(panel.file_of(cfg, "test", "panel"))
    main = main.filter(pl.col("t") >= pl.col("T"))
    second = pl.read_parquet(cfg["paths"]["interim"] / "s6b/second_panel.parquet")
    second = second.select("T", "post_id", "second")
    return main.join(second, on=["T", "post_id"], how="left")


def new_rows(f, T: int, end: int, both: bool) -> pl.DataFrame:
    part = f.cut(T, end)
    b = part.batch
    second = part.second(T) if both else np.full(len(b), None)
    return pl.DataFrame(
        {
            "T": np.full(len(b), T),
            "post_id": b.id,
            "t": b.t,
            "author": b.author,
            "narrative": part.reg.label(T, b),
            "second": pl.Series(second, dtype=pl.Int64),
        }
    )


def outcomes(cfg: dict, T: int, rows: pl.DataFrame, before: pl.DataFrame) -> pl.DataFrame:
    """Một hàng cho mỗi narrative còn sống: n, c và nhãn của hai bộ gán."""
    d = forecasts().filter((pl.col("T") == T) & (pl.col("model") == "đủ")).select(*KEY, "n28")
    d = d.join(people(rows, "narrative", "c"), on=KEY, how="left")
    d = d.join(people(rows, "second", "c2"), on=KEY, how="left")
    past = people(before, "second", "n2").with_columns(pl.col("T") + 28 * DAY)
    d = d.join(past, on=KEY, how="left").with_columns(pl.col("c", "c2", "n2").fill_null(0))
    d = d.sort(KEY)
    n, c = d["n28"].to_numpy(), d["c"].to_numpy()
    d = d.with_columns(y=pl.Series(label(n, c)))
    n2, c2 = d["n2"].to_numpy(), d["c2"].to_numpy()
    y2 = label(n2, c2) if c2.sum() and n2.sum() else np.full(len(d), -1)
    return d.with_columns(y2=pl.Series(y2))


def check(cfg: dict) -> None:
    rows, wrong = old_rows(cfg), 0
    done = forecasts().filter((pl.col("model") == "đủ") & (pl.col("label") >= 0))
    first = epoch(cfg["forecast"]["test_first"])
    for T in sorted(done.filter(pl.col("T") >= first)["T"].unique()):
        got = outcomes(cfg, T, rows.filter(pl.col("T") == T), rows)
        both = got.join(done.select(*KEY, "count", "label"), on=KEY)
        shown = (both["n28"] >= model.ACTIVE).to_numpy()
        wrong += int((both["c"] != both["count"]).sum())
        wrong += int(((both["y"] != both["label"]).to_numpy() & shown).sum())
    print("origin kiểm:", done.filter(pl.col("T") >= first)["T"].n_unique(), "| ô lệch:", wrong)
    reg = registered()
    mine = forecasts().filter(pl.col("model") == "đủ").join(reg, on=KEY)
    gap = max(
        (mine["m"] - mine["mean"]).abs().max(),
        (mine["p2"].fill_nan(None) - mine["tăng"]).abs().max(),
    )
    print("dự báo đăng ký khớp tệp dự báo, lệch lớn nhất:", round(gap, 5), "| hàng:", len(mine))
    if wrong or gap > 6e-4 or len(mine) != len(reg):
        raise SystemExit("Error: mã chấm không dựng lại được số đã lưu")


def gain(a: np.ndarray, b: np.ndarray) -> str:
    return f"{1 - a.sum() / b.sum():+.1%}".replace(".", ",")


RIVALS = ("giữ nguyên", "trộn", "trộn + đặc trưng", "không ngữ nghĩa", "tỉ lệ nền")


def errors(got: pl.DataFrame, T: int) -> dict:
    """(bộ gán, thước đo) → mô hình → sai số từng hàng của một origin."""
    f = entries(T).join(got.drop("n28"), on=KEY).sort("model", *KEY)
    by = {k[0]: v for k, v in f.group_by("model", maintain_order=True)}
    a, out = by["đủ"], {}
    n, counted = a["n28"].to_numpy(), [k for k in by if k != "tỉ lệ nền"]
    P = {k: v.select("p0", "p1", "p2").to_numpy() for k, v in by.items()}
    for who, c_name, y_name in (("chính", "c", "y"), ("hai", "c2", "y2")):
        c, y = a[c_name].to_numpy().astype(float), a[y_name].to_numpy()
        if (y < 0).all():  # chưa có bộ gán này
            continue
        for part, z in (("mọi narrative", n >= 0), ("n ≥ 3", n >= 3)):
            if not c[z].sum():
                continue
            m = {k: by[k]["m"].to_numpy()[z] for k in counted}
            out[who, f"Mức thảo luận, {part}"] = {
                k: deviance(c[z], v * c[z].sum() / v.sum()) for k, v in m.items()
            }
        size = n if who == "chính" else a["n2"].to_numpy()
        z = (size >= model.ACTIVE) & (y >= 0) & ~np.isnan(np.stack(list(P.values()))).any((0, 2))
        if z.any():
            out[who, "Hướng (RPS)"] = {k: rps(p[z], y[z]) for k, p in P.items()}
        out[who, "Số người (CRPS)"] = {
            k: crps(*(by[k][x].to_numpy().astype(float) for x in ("m", "r")), c) for k in counted
        }
    return out


def table(parts: list[dict]) -> list[str]:
    """Bảng kết quả; nhiều origin thì cộng sai số (mỗi origin đã quy tổng riêng)."""
    out = [
        "| Bộ gán | Thước đo | Hàng | So với giữ nguyên | So với trộn "
        "| So với trộn + đặc trưng | So với bỏ ngữ nghĩa | So với tỉ lệ nền |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for who, what in dict.fromkeys(k for p in parts for k in p):
        have = [p[who, what] for p in parts if (who, what) in p]
        e = {k: np.concatenate([p[k] for p in have]) for k in have[0]}
        cells = [gain(e["đủ"], e[k]) if k in e else "–" for k in RIVALS]
        out.append(f"| {who} | {what} | {len(e['đủ'])} | " + " | ".join(cells) + " |")
    return out


def cases(got: pl.DataFrame, T: int) -> list[str]:
    """Mọi hàng được chấm hướng, xếp theo mức dự báo."""
    d = forecasts().filter((pl.col("T") == T) & (pl.col("model") == "đủ"))
    d = d.join(got.drop("n28"), on=KEY).filter(pl.col("n28") >= model.ACTIVE)
    d = d.join(registered().select(*KEY, "claim", "low80", "high80"), on=KEY).sort(
        "m", descending=True
    )
    out = [
        "| Narrative | 28 ngày trước | Dự báo (80%) | Thật | Giảm / chưa rõ / tăng | Nhãn chính | Nhãn hai |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in d.iter_rows(named=True):
        p = " / ".join(f"{100 * r[k]:.0f}" for k in ("p0", "p1", "p2"))
        two = NAMES[r["y2"]] if r["y2"] >= 0 and r["n2"] >= model.ACTIVE else "–"
        out.append(
            f"| {r['claim']} | {r['n28']:.0f} | {r['m']:.1f} ({r['low80']}–{r['high80']}) "
            f"| {r['c']} | {p} | {NAMES[r['y']]} | {two} |"
        )
    return out


def run(day: str, name: str, days: list[str], both: bool) -> None:
    from narrativecast.registered.assign import Fresh

    cfg, end, fresh = load_config(), epoch(day), Fresh()
    covered(end, pl.read_parquet(HOME / "candidates.parquet")["t"].max())
    old, lines, keep, parts = old_rows(cfg), [f"# Chấm dự báo đăng ký trước: {name}", ""], [], []
    for x in days:
        T = epoch(x)
        span = (min(end, T + 28 * DAY) - T) // DAY
        rows = pl.concat(
            [old.filter((pl.col("T") == T) & (pl.col("t") < end)), new_rows(fresh, T, end, both)],
            how="diagonal_relaxed",
        )
        if rows["post_id"].is_duplicated().any():
            raise ValueError("một bài được đếm hai lần")
        if not both:
            rows = rows.with_columns(second=pl.lit(None, pl.Int64))
        got = outcomes(cfg, T, rows, old)
        keep.append(got.with_columns(days=pl.lit(span)))
        parts.append(errors(got, T))
        note = "" if span == 28 else f" — **sơ bộ, thiếu {28 - span} ngày**"
        lines += [
            f"## Origin {x}: {span}/28 ngày{note}",
            "",
            f"{got['c'].sum()} lượt tác giả theo bộ chính (28 ngày trước: {got['n28'].sum():.0f}). "
            "Dương là hệ thống tốt hơn đối thủ ở cột đó. Một origin: không kiểm định.",
            "",
            *table(parts[-1:]),
            "",
        ]
        z = got.filter((pl.col("n28") >= 3) & (pl.col("n2") >= 3) & (pl.col("y2") >= 0))
        if len(z):
            k = cohen_kappa_score(z["y"], z["y2"])
            lines += [f"Hai bộ gán về hướng: κ {k:.2f} trên {len(z)} narrative.", ""]
        lines += [*cases(got, T), ""]
    if len(days) > 1:
        lines += ["## Gộp các origin (chồng nhau, không kiểm định)", "", *table(parts), ""]
    text = "\n".join(lines).rstrip() + "\n"
    (ROOT / f"reports/registered/{name}.md").write_text(text)
    pl.concat(keep).write_parquet(HOME / f"outcomes_{name}.parquet")
    print(text)


if __name__ == "__main__":
    if sys.argv[1] == "check":
        check(load_config())
    else:
        args = [a for a in sys.argv[2:] if a != "--main"]
        run(args[0], args[1], args[2:], "--main" not in sys.argv)
