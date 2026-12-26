"""Bảng phân xử nhãn hướng theo luật docs/07_arbiter.md §3–4; gọi qua s7_arbiter.py report."""

from collections import Counter
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import polars as pl
import s7_read_open as ro
from scipy.stats import rankdata
from sklearn.metrics import cohen_kappa_score, roc_auc_score

from narrativecast.config import load_config
from narrativecast.direction import model, run
from narrativecast.forecast.intensity import deviance
from narrativecast.narratives.space import DAY, epoch

cfg, KEY, H, DRAWS = load_config(), ["T", "narrative"], 28, 2000
HEAD = "| {} | Giá trị | KTC theo origin | KTC theo narrative |"
NAMES = ["đủ", "trộn", "trộn + đặc trưng", "không ngữ nghĩa", "tỉ lệ nền"]


def counts(pairs: pl.DataFrame, alive: pl.DataFrame) -> pl.DataFrame:
    """n, c của mọi narrative còn sống từ (T, narrative, author, t); hàng không có ai là 0."""
    late = pl.col("t") >= pl.col("T")
    got = pairs.group_by(KEY).agg(
        n=pl.col("author").filter(~late).n_unique(), c=pl.col("author").filter(late).n_unique()
    )
    return alive.select(KEY).join(got, on=KEY, how="left").fill_null(0).sort(KEY)


def measure(d: pl.DataFrame) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(n, Δ, nhãn hướng) theo tổng của chính phép đo đó."""
    n, c = (d[k].to_numpy().astype(float) for k in ("n", "c"))
    code = np.unique(d["T"].to_numpy(), return_inverse=True)[1]
    ratio = (np.bincount(code, c) / np.maximum(np.bincount(code, n), 1))[code]
    return n, np.log((c + 0.5) / (n + 0.5)) - np.log(ratio), model.direction(c, n, ratio)


def shift(p: np.ndarray, label: np.ndarray, main: np.ndarray, week: np.ndarray) -> np.ndarray:
    """Sửa tần suất lớp: tỉ lệ trọng tài / bộ chính, tính trên các origin khác."""
    out = np.empty_like(p)
    for T in np.unique(week):
        z = week != T
        a, b = (np.bincount(x[z], minlength=3) + 1 for x in (label, main))
        q = p[~z] * a / b
        out[~z] = q / q.sum(1, keepdims=True)
    return out


def spans(stat, week, who, seed=0):
    """KTC 95% bootstrap theo origin và theo narrative; `stat` nhận chỉ số hàng."""
    rng, out = np.random.default_rng(seed), []
    for unit in (week, who):
        code = np.unique(unit, return_inverse=True)[1]
        rows = [np.flatnonzero(code == k) for k in range(code.max() + 1)]
        draws = rng.integers(len(rows), size=(DRAWS, len(rows)))
        r = [stat(np.concatenate([rows[k] for k in q])) for q in draws]
        out.append(np.nanquantile(r, [0.025, 0.975]))
    return out


def rho(a, b):
    return float(np.corrcoef(rankdata(a), rankdata(b))[0, 1])


def line(name, stat, week, who, form="{:+.1%}"):
    x, (a, b) = stat(np.arange(len(week))), spans(stat, week, who)
    cell = [f"{form.format(lo)} đến {form.format(hi)}" for lo, hi in (a, b)]
    return f"| {name} | {form.format(x)} | {cell[0]} | {cell[1]} |"


def judge(job):
    """Một khối bảng: chấm mọi dự báo bằng một phép đo hướng."""
    title, y, d, main, w, g, raw = job
    fixed = {k: shift(v, y, main, w) for k, v in raw.items()}
    flat = np.tile(np.bincount(y, minlength=3) / len(y), (len(y), 1))
    lines = ["", HEAD.format(f"{title} ({len(y)} hàng)"), "|---|---|---|---|"]
    for kind, p in (("sửa tần suất", fixed), ("để nguyên", raw)):
        e = {k: run.rps(v, y) for k, v in (p | {"hằng số": flat}).items()}
        for a, b in (
            ("đủ", "hằng số"),
            ("đủ", "trộn"),
            ("trộn", "hằng số"),
            ("đủ", "trộn + đặc trưng"),
            ("đủ", "không ngữ nghĩa"),
        ):  # noqa: E501
            f = lambda i, a=e[a], b=e[b]: 1 - a[i].sum() / b[i].sum()  # noqa: E731
            lines.append(line(f"RPS, {kind}: {a} so với {b}", f, w, g))
    s = {k: raw[k][:, 2] - raw[k][:, 0] for k in ("đủ", "trộn")}
    for k in s:
        lines.append(
            line(f"Spearman dự báo–Δ: {k}", lambda i, k=k: rho(s[k][i], d[i]), w, g, "{:.2f}")
        )  # noqa: E501
    lines.append(
        line(
            "Spearman: đủ trừ trộn",
            lambda i: rho(s["đủ"][i], d[i]) - rho(s["trộn"][i], d[i]),
            w,
            g,
            "{:+.2f}",
        )
    )  # noqa: E501
    for u, word in ((2, "tăng"), (0, "giảm")):
        if 0 < (y == u).sum() < len(y):
            x = [f"{k} {roc_auc_score(y == u, raw[k][:, u]):.2f}" for k in ("đủ", "trộn")]
            lines.append(f"| AUC {word} | {'; '.join(x)} | | |")
    return lines


def report(stage):
    from s7_arbiter import POOL, READERS, folder, tables

    rows, alive = tables(stage)
    read = {k: ro.reading(folder(stage), READERS[k][1]) for k in ("gemini", "opus")}
    pool = ro.reading(folder(stage), *POOL)
    seen = pool[1]
    lots = Counter(f.name.split("__")[0] for f in ro.files(folder(stage), POOL))
    common = read["gemini"][1] & read["opus"][1]
    both = read["opus"][0].join(read["gemini"][0], on=["post_id", "narrative"])
    whose = {  # (cặp được nêu, tập bài đã đọc)
        "trọng tài": pool,
        "Gemini một mình": read["gemini"],
        "Bỏ GPT": ro.reading(folder(stage), *POOL[1:]),
        "Hai người đọc cùng nêu": (both, common),
        "Gemini, bài chung": (read["gemini"][0], common),
        "Opus 5.6, bài chung": (read["opus"][0], common),
    }

    def tally(pairs, posts):
        d = rows.filter(pl.col("post_id").is_in(list(posts))).select("T", "post_id", "t", "author")
        return d.join(pairs, on="post_id").join(alive.select(KEY), on=KEY)

    pairs = {k: tally(*v) for k, v in whose.items()}
    got = {k: measure(counts(v, alive)) for k, v in pairs.items()}
    order = alive.select(KEY).sort(KEY)
    assigned = rows.filter(pl.col("narrative") >= 0).select(*KEY, "author", "t")
    main = measure(counts(assigned, alive))
    saved = pl.read_parquet(f"data/processed/direction/forecast_v2_{stage}.parquet")
    saved = saved.filter(pl.col("h") == H).with_columns(pl.col("T").cast(pl.Int64))
    P = {
        k: order.join(saved.filter(pl.col("model") == k), on=KEY, how="left")
        .select("p0", "p1", "p2")
        .to_numpy()
        for k in NAMES
    }  # noqa: E501
    kept = order.join(saved.filter(pl.col("model") == "đủ"), on=KEY, how="left")
    if not np.array_equal(kept["n28"].to_numpy(), main[0]):
        raise ValueError("n của bộ chính khác bảng dự báo")
    whole = ~np.isnan(np.stack(list(P.values()))).any((0, 2)) & (main[0] >= model.ACTIVE)
    week, who = order["T"].to_numpy(), order["narrative"].to_numpy()

    out = [f"# S7 — Phân xử nhãn hướng bằng trọng tài đọc mở, {stage}, h = 28", "",
           "Luật: `docs/07_arbiter.md`. Sinh bởi `scripts/s7_arbiter.py report`.", "",
           f"Bài trọng tài đã đọc: {len(seen)} ({', '.join(f'{k} {v} lô' for k, v in lots.items())}); Gemini và Opus 5.6 cùng đọc {len(common)}; {len(set(week))} origin.", "",
           "| Phép đo | Cặp bài–narrative | n trung vị (hàng hệ thống nói) | Giảm / chưa rõ / tăng |", "|---|---|---|---|"]  # fmt: skip  # noqa: E501
    for k, (n, _, y) in {"bộ chính": main, **got}.items():
        z = whole & (n >= model.ACTIVE)
        share = " / ".join(f"{x:.0%}" for x in np.bincount(y[z], minlength=3) / z.sum())
        size = len(assigned) if k == "bộ chính" else len(pairs[k])
        out.append(f"| {k} | {size} | {np.median(n[whole]):.0f} | {share} |")

    # Mốc nhiễu
    n = got["trọng tài"][0]
    z = whole & (n >= model.ACTIVE)
    mine = rows.select("post_id", "t").unique("post_id").with_columns(
        w=(pl.col("t") - week.min()) // (H * DAY), read=pl.col("post_id").is_in(list(seen)))  # fmt: skip
    part = mine.group_by("w").agg(pl.col("read").mean()).sort("w")["read"].to_list()
    out += ["", f"Hàng chấm: {z.sum()} trên {whole.sum()} hàng hệ thống nói.", "",
            "Phần bài đã đọc theo từng cửa sổ 28 ngày (của mọi bài, mẫu là 25% tác giả): "
            + ", ".join(f"{x:.0%}" for x in part) + ".", "",
            "| Đồng ý về hướng | Spearman Δ | κ nhãn |", "|---|---|---|"]  # fmt: skip
    rng, mine = np.random.default_rng(0), pairs["trọng tài"]
    people, code = np.unique(mine["author"].to_numpy(), return_inverse=True)
    halves = []
    for _ in range(20):
        side = rng.random(len(people))[code] < 0.5
        a, b = (measure(counts(mine.filter(pl.Series(s)), alive)) for s in (side, ~side))
        halves.append([rho(a[1][z], b[1][z]), cohen_kappa_score(a[2][z], b[2][z])])
    half = np.mean(halves, 0)
    out.append(f"| Hai nửa tác giả của trọng tài (20 lần chia) | {half[0]:.2f} | {half[1]:.2f} |")

    def pair(name, a, b, keep):
        out.append(
            f"| {name} | {rho(a[1][keep], b[1][keep]):.2f} | {cohen_kappa_score(a[2][keep], b[2][keep]):.2f} |"
        )  # noqa: E501

    pair("Gemini và Opus 5.6 (cùng bài)", got["Opus 5.6, bài chung"], got["Gemini, bài chung"], z)
    pair("Trọng tài và bộ chính", got["trọng tài"], main, z)

    if stage == "test":  # bộ hai chỉ có cửa sổ sau T; n lấy từ origin T − 28 ngày
        raw = pl.read_parquet("data/interim/s6b/second_panel.parquet").filter(pl.col("second") >= 0)
        raw = raw.select("T", "author", "t", narrative="second")
        late = raw.join(alive.select(KEY), on=KEY)
        early = raw.with_columns(pl.col("T") + H * DAY).join(alive.select(KEY), on=KEY)
        second = measure(counts(pl.concat([early, late]).select(*KEY, "author", "t"), alive))
        q = z & (week > epoch(cfg["forecast"]["test_first"]))
        old = set(zip(week + H * DAY, who, strict=True))
        lived = np.array([(T, k) in old for T, k in zip(week, who, strict=True)])
        pair("Trọng tài và bộ hai", got["trọng tài"], second, q)
        pair("Bộ chính và bộ hai", main, second, q)
        a, b, c = (x[1][q] for x in (got["trọng tài"], main, second))
        out += ["", HEAD.format(f"Q1 ({q.sum()} hàng)"), "|---|---|---|---|",
                line("Spearman với bộ chính", lambda i: rho(a[i], b[i]), week[q], who[q], "{:.2f}"),
                line("Spearman với bộ hai", lambda i: rho(a[i], c[i]), week[q], who[q], "{:.2f}"),
                line("Chênh (chính trừ hai)", lambda i: rho(a[i], b[i]) - rho(a[i], c[i]), week[q], who[q], "{:+.2f}")]  # fmt: skip  # noqa: E501
        k = q & lived
        k3 = q & (second[0] >= model.ACTIVE)
        out.append(f"\nChỉ hàng bộ hai có n ≥ 3 ({k3.sum()} hàng): bộ chính "
                   f"{rho(got['trọng tài'][1][k3], main[1][k3]):.2f}, bộ hai {rho(got['trọng tài'][1][k3], second[1][k3]):.2f}.")
        out.append(f"\nChỉ narrative đã sống ở T−28 ngày ({k.sum()} hàng): bộ chính "
                   f"{rho(got['trọng tài'][1][k], main[1][k]):.2f}, bộ hai {rho(got['trọng tài'][1][k], second[1][k]):.2f}.")

    def job(title, truth, keep):
        raw = {k: v[keep] for k, v in P.items()}
        return title, truth[2][keep], truth[1][keep], main[2][keep], week[keep], who[keep], raw

    jobs = [
        job("Q2, Q3: chấm bằng trọng tài", got["trọng tài"], z),
        job("Đối chiếu: cùng hàng, nhãn bộ chính", main, z),
        job("Độ nhạy: n trọng tài ≥ 10", got["trọng tài"], z & (n >= 10)),
        job("Độ nhạy: bỏ GPT-6.2", got["Bỏ GPT"], whole & (got["Bỏ GPT"][0] >= model.ACTIVE)),
        job(
            "Độ nhạy: Gemini một mình",
            got["Gemini một mình"],
            whole & (got["Gemini một mình"][0] >= model.ACTIVE),
        ),
        job(
            "Độ nhạy: Gemini và Opus 5.6 cùng nêu",
            got["Hai người đọc cùng nêu"],
            whole & (got["Hai người đọc cùng nêu"][0] >= model.ACTIVE),
        ),
    ]
    jobs = [j for j in jobs if len(set(j[4])) > 2]
    with ProcessPoolExecutor(4) as pool:
        for lines in pool.map(judge, jobs):
            out += lines
    # Q4 (luật §6.9): chia tổng thật của tuần cho các narrative
    m = {k: order.join(saved.filter(pl.col("model") == k), on=KEY, how="left")["m"].to_numpy()
         for k in ("đủ", "trộn", "giữ nguyên", "không ngữ nghĩa")}  # fmt: skip
    fine = ~np.isnan(np.stack(list(m.values()))).any(0)
    judges = {"trọng tài": counts(pairs["trọng tài"], alive), "bộ chính": counts(assigned, alive)}
    if stage == "test":
        judges["bộ hai"] = counts(late.select(*KEY, "author", "t"), alive)
    out += ["", "| Q4: thị phần tương lai khi biết tổng của tuần (độ lệch Poisson) | Giá trị | KTC theo origin | KTC theo narrative |", "|---|---|---|---|"]  # noqa: E501
    for who_, table in judges.items():
        y = table["c"].to_numpy().astype(float)
        for title, q in (("mọi narrative", fine), ("n ≥ 3", fine & (main[0] >= model.ACTIVE))):
            code = np.unique(week[q], return_inverse=True)[1]
            top, e = np.bincount(code, y[q]), {}
            for k, v in m.items():
                e[k] = deviance(y[q], v[q] * (top / np.maximum(np.bincount(code, v[q]), 1e-9))[code])
            for b in ("giữ nguyên", "trộn", "không ngữ nghĩa"):
                f = lambda i, a=e["đủ"], b=e[b]: 1 - a[i].sum() / b[i].sum()  # noqa: E731
                out.append(line(f"{who_}, {title} ({q.sum()} hàng): đủ so với {b}", f, week[q], who[q]))  # noqa: E501

    y, w = got["trọng tài"][2][z], week[z]
    e = {k: run.rps(shift(P[k][z], y, main[2][z], w), y) for k in ("đủ", "trộn")}
    e["hằng số"] = run.rps(np.tile(np.bincount(y, minlength=3) / len(y), (len(y), 1)), y)
    code = np.unique(w, return_inverse=True)[1]
    size, rng = code.max() + 1, np.random.default_rng(0)
    first = rng.integers(size, size=(DRAWS, (size + 1) // 2))
    pick = np.stack([first, (first + 1) % size], 2).reshape(DRAWS, -1)[:, :size]
    out += ["", "Bootstrap khối hai origin kề nhau (sửa tần suất, chấm bằng trọng tài):", ""]
    for b in ("hằng số", "trộn"):
        A, B = np.bincount(code, e["đủ"]), np.bincount(code, e[b])
        lo, hi = np.quantile(1 - A[pick].sum(1) / B[pick].sum(1), [0.025, 0.975])
        out.append(f"- đủ so với {b}: {1 - A.sum() / B.sum():+.1%} ({lo:+.1%} đến {hi:+.1%})")
    text = "\n".join(out) + "\n"
    open(f"reports/tables/s7_arbiter_{stage}.md", "w").write(text)
    print(text)
