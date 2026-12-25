"""Bộ gán nào đúng? (docs/s6b_log.md). Dùng: s7_audit.py sample|report"""

import sys

import numpy as np
import polars as pl

from narrativecast.config import load_config
from narrativecast.forecast import panel
from narrativecast.forecast.extra import registry
from narrativecast.narratives.build import texts
from narrativecast.narratives.judge import merge_votes
from narrativecast.narratives.space import DAY, folder, kappa, write_batches

cfg, N = load_config(), 75
out = folder(cfg) / "audit_match"
KEYS = ["part", "young"]


def pairs():
    alive = pl.read_parquet(panel.file_of(cfg, "test", "alive"))
    d = pl.read_parquet("data/interim/s6b/second_panel.parquet")
    a = d.filter(pl.col("narrative") >= 0).select("T", "post_id", "narrative", main=pl.lit(True))
    b = d.filter(pl.col("second") >= 0).select(
        "T", "post_id", narrative="second", other=pl.lit(True)
    )
    d = a.join(b, on=["T", "post_id", "narrative"], how="full", coalesce=True)
    d = d.with_columns(
        part=pl.when(pl.col("main") & pl.col("other")).then(pl.lit("cả hai"))
        .when(pl.col("main")).then(pl.lit("chỉ chính")).otherwise(pl.lit("chỉ thứ hai"))
    )  # fmt: skip
    d = d.join(alive, on=["T", "narrative"], how="inner")
    return d.with_columns(young=(pl.col("T") - pl.col("born")) / DAY < 28).sort(
        "T", "post_id", "narrative"
    )


def sample():
    d, rng = pairs(), np.random.default_rng([cfg["seed"], 725])
    print(d.group_by(KEYS).agg(pl.len(), pl.col("narrative").n_unique()).sort(KEYS))
    got, used = [], set()
    for _, g in d.group_by(KEYS, maintain_order=True):
        picked = 0
        for k in rng.permutation(len(g)).tolist():
            if picked == N:
                break
            if (p := g["post_id"][k]) not in used:
                used.add(p)
                got.append(g[k])
                picked += 1
    d = pl.concat(got).sample(fraction=1, shuffle=True, seed=cfg["seed"]).with_row_index("i")
    text, claims = texts(cfg, used, cfg["data"]["end_epoch"]), registry(cfg, True).claims
    rows = [
        {"i": r["i"], "claim": claims[r["narrative"]], "title": text[r["post_id"]][0],
         "post": text[r["post_id"]][1][:2500]} for r in d.iter_rows(named=True)
    ]  # fmt: skip
    write_batches(rows, out, 25)
    d.write_parquet(out / "sample.parquet")
    print(len(d), "cặp")


def report():
    size = {r[:2]: r[2] for r in pairs().group_by(KEYS).len().select(*KEYS, "len").iter_rows()}
    v = merge_votes(out, ["codex", "claude"])
    d = pl.read_parquet(out / "sample.parquet").with_columns(pl.col("i").cast(pl.Int64))
    d = d.join(v, on="i", how="left")
    both = d.drop_nulls(["codex", "claude"])
    lines = ["# S7: bộ gán nào đúng?", "", f"{len(d)} cặp, đủ hai phiếu {len(both)}; "
             f"κ {kappa(both['codex'], both['claude']):.2f}. Đúng = cả hai bên cho S.", ""]  # fmt: skip
    ok = ((pl.col("codex") == "S") & (pl.col("claude") == "S")).fill_null(False)
    one = ((pl.col("codex") == "S") | (pl.col("claude") == "S")).fill_null(False)
    # Cặp chưa đủ phiếu bị bỏ, không tính là sai; các lô đã xáo nên phần còn lại vẫn ngẫu nhiên.
    d = d.with_columns(ok=ok, one=one).drop_nulls(["codex", "claude"])
    lines += [
        "| Tầng | Dưới 28 ngày | Số cặp thật | Mẫu | Codex S | Claude S | Cả hai S | Trái (O, một bên) |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for (p, y), g in d.sort(KEYS).group_by(KEYS, maintain_order=True):
        opp = ((g["codex"] == "O") | (g["claude"] == "O")).mean()
        lines.append(
            f"| {p} | {'có' if y else 'không'} | {size[p, y]} | {len(g)} | {(g['codex'] == 'S').mean():.2f} | {(g['claude'] == 'S').mean():.2f} | {g['ok'].mean():.2f} | {opp:.2f} |"
        )
    names, code = np.unique(d["narrative"].to_numpy(), return_inverse=True)
    part, young = d["part"].to_numpy(), d["young"].to_numpy()

    def stats(w, ages, hit):
        n, s = {}, {}
        for p in ("cả hai", "chỉ chính", "chỉ thứ hai"):
            n[p] = sum(size[p, y] for y in ages)
            s[p] = 0.0
            for y in ages:
                z = (part == p) & (young == y)
                s[p] += size[p, y] * (w[z] @ hit[z]) / max(w[z].sum(), 1e-9)
        a, b = (s["cả hai"] + s[f"chỉ {x}"] for x in ("chính", "thứ hai"))
        pa, pb = (x / (n["cả hai"] + n[f"chỉ {k}"]) for x, k in ((a, "chính"), (b, "thứ hai")))
        return np.array([pa, pb, pa - pb, a / sum(s.values()), b / sum(s.values())])

    rng = np.random.default_rng(0)
    draws = rng.multinomial(len(names), np.full(len(names), 1 / len(names)), size=4000)
    lines += [
        "",
        "| Nhóm | Luật đúng | Precision chính | Precision thứ hai | Chênh | Độ phủ chính | Độ phủ thứ hai |",
        "|---|---|---|---|---|---|---|",
    ]
    for name, ages in {"mới sinh": [True], "còn lại": [False], "tất cả": [True, False]}.items():
        for rule in ("ok", "one"):
            hit = d[rule].to_numpy().astype(float)
            x = stats(np.ones(len(d)), ages, hit)
            r = np.array([stats(w[code].astype(float), ages, hit) for w in draws])
            lo, hi = np.nanquantile(r, [0.025, 0.975], axis=0)
            cells = " | ".join(
                f"{a:.2f} ({b:.2f} đến {c:.2f})" for a, b, c in zip(x, lo, hi, strict=True)
            )
            lines.append(f"| {name} | {'cả hai S' if rule == 'ok' else 'một bên S'} | {cells} |")
    open("reports/tables/s7_audit.md", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    {"sample": sample, "report": report}[sys.argv[1]]()
