import numpy as np, polars as pl
from narrativecast.config import load_config
from narrativecast.forecast import intensity, labels, panel, score
from narrativecast.narratives.space import DAY
from scipy.optimize import minimize_scalar
from scipy.stats import nbinom

cfg, K = load_config(), ["T", "narrative"]
end, dev = panel.limit_of(cfg, "val"), cfg["data"]["dev_end_epoch"]
views = labels.Views(*panel.load(cfg, "val"))
x = pl.concat([intensity.everyone(views, T, cfg["forecast"]) for T in views.times if T < end])
sem = (
    pl.read_parquet(panel.file_of(cfg, "test", "sem"))
    .filter(pl.col("T") < end)
    .select(*K, "hard_long")
)
x = x.join(sem, on=K)
lam = pl.read_parquet("data/interim/s6b/intensity_val.parquet")
dv = intensity.deviance


def nbk(c, m):
    f = lambda a: -nbinom.logpmf(c, np.exp(a), np.exp(a) / (np.exp(a) + m)).sum()
    return np.exp(minimize_scalar(f, bounds=(-3, 6), method="bounded").x)


def floor(c, m, k, mode, rng):
    out = 0
    for _ in range(100):
        t = rng.gamma(c + k, 1 / (1 + k / m)) if mode == "post" else rng.gamma(k, m / k)
        t = np.maximum(t, 1e-9)
        out = out + dv(rng.poisson(t).astype(float), t)
    return out / 100


for h in (28, 14, 7):
    y = pl.concat(
        [intensity.outcomes(views, T, h) for T in labels.origins_with_labels(views.times, h, end)]
    )
    f = x.join(y, on=K).sort(K)  # đủ mọi origin, để học trọng số trộn
    d = f.join(lam.filter(pl.col("h") == h).pivot("model", index=K, values="m"), on=K).sort(K)
    assert d["T"].max() + h * DAY <= end

    def arr(q):
        w = q["T"].to_numpy()
        c = q["count"].to_numpy().astype(float)
        n = q["n28"].to_numpy().astype(float)
        l = np.expm1(q["hard_long"].to_numpy())
        return w, c, n, l

    def norm(w, c):
        code = np.unique(w, return_inverse=True)[1]
        tot = np.bincount(code, c)[code]
        return lambda v: v * tot / np.bincount(code, v)[code]

    fw, fc, fn, fl = arr(f)
    ff = norm(fw, fc)
    w, c, n, l = arr(d)
    fit = norm(w, c)
    # lưới công thức: số học và hình học, a = trọng số hiện tại, e = làm trơn
    grid = [
        (kind, a, e)
        for kind in ("ari", "geo")
        for a in np.arange(0, 1.01, 0.1)
        for e in (0.1, 0.25, 0.5, 1.0)
    ]

    def form(kind, a, e, n, l):
        return a * n + (1 - a) * l + e if kind == "ari" else (n + e) ** a * (l + e) ** (1 - a)

    # trọng số theo mức: co cụm thêm luỹ thừa
    Ld = np.stack([dv(fc, ff(form(*g, fn, fl))) for g in grid])
    Pd = np.stack([fit(form(*g, n, l)) for g in grid])
    ari = np.array([g[0] == "ari" for g in grid])
    blend = {}
    for nm, ok in (
        ("trộn cuốn chiếu (số học)", ari),
        ("trộn cuốn chiếu (cả hai)", np.ones(len(grid), bool)),
    ):
        v = np.zeros(len(c))
        pick = []
        for T in np.unique(w):
            past = fw + h * DAY <= T
            L = Ld[:, past].sum(1)
            L = np.where(ok, L, np.inf)
            b = int(np.argmin(L))
            v[w == T] = Pd[b][w == T]
            pick.append(grid[b])
        blend[nm] = v
        print(h, nm, "chọn đầu/giữa/cuối", pick[0], pick[len(pick) // 2], pick[-1])
    raw = {
        "đều nhau": np.ones(len(c)),
        "giữ nguyên": n + 0.25,
        "dài hạn": l + 0.25,
        "nửa nửa": (n + l) / 2 + 0.25,
    }
    raw |= {m: d[m].to_numpy() for m in ("TX boosting", "C336", "V3")}
    p = {q: fit(v) for q, v in raw.items()} | blend
    e = {q: dv(c, v) for q, v in p.items()}
    m = p["C336"]
    k0 = (m**2).sum() / max(((c - m) ** 2 - m).sum(), 1e-9)
    kd = 1 / np.median(
        [
            ((c[w == T] - m[w == T]) ** 2 - m[w == T]).sum() / (m[w == T] ** 2).sum()
            for T in np.unique(w)
        ]
    )
    ks = {
        "gốc": k0,
        "trung vị tuần": kd,
        "NB hợp lý cực đại": nbk(c, m),
        "NB trên V3": nbk(c, p["V3"]),
        "NB chỉ m<20": nbk(c[m < 20], m[m < 20]),
    }
    r = np.random.default_rng(0)
    F = {q: floor(c, m, k, "post", r) for q, k in ks.items()}
    F["tiên nghiệm, k gốc"] = floor(c, m, k0, "prior", r)
    tot = (
        d.group_by("narrative")
        .agg(pl.col("count").sum())
        .sort("count", descending=True)["narrative"]
        .to_numpy()
    )
    big = np.isin(d["narrative"].to_numpy(), tot[:5])
    for part, z in {"train": w + h * DAY <= dev, "val": w >= dev}.items():
        print(
            f"\n== h={h} {part} n={z.sum()} | 5 lớn nhất chiếm {c[z & big].sum() / c[z].sum():.0%} tác giả, {e['đều nhau'][z & big].sum() / e['đều nhau'][z].sum():.0%} độ lệch của 'đều nhau'"
        )
        ex = lambda q, base, Fl, s: (
            (e[base][s].sum() - e[q][s].sum()) / (e[base][s].sum() - Fl[s].sum())
        )
        names = ["giữ nguyên", "nửa nửa", *blend, "TX boosting", "C336", "V3"]
        for lab, s in {
            "tất cả": z,
            "bỏ 5 lớn": z & ~big,
            "n28 3-20": z & (n >= 3) & (n <= 20),
            "n28<3": z & (n < 3),
        }.items():
            g = F["gốc"]
            print(
                f" {lab} ({s.sum()}): sàn {g[s].mean():.2f} đều {e['đều nhau'][s].mean():.2f} C336 {e['C336'][s].mean():.2f}; phần sai số C336 trên sàn {1 - g[s].sum() / e['C336'][s].sum():.0%}"
            )
            print("   mốc đều:", " ".join(f"{q}={ex(q, 'đều nhau', g, s):.0%}" for q in names))
            print("   mốc dài hạn:", " ".join(f"{q}={ex(q, 'dài hạn', g, s):.0%}" for q in names))
            print(
                "   mốc giữ nguyên:",
                " ".join(f"{q}={ex(q, 'giữ nguyên', g, s):.0%}" for q in names[1:]),
            )
        print(
            " đổi k (tất cả; C336): "
            + "; ".join(
                f"{q} k={ks.get(q, k0):.1f} sàn {Fl[z].mean():.2f} đều={ex('C336', 'đều nhau', Fl, z):.0%} dài hạn={ex('C336', 'dài hạn', Fl, z):.0%}"
                for q, Fl in F.items()
            )
        )
        for lab, s in {
            "tất cả": z,
            "n28 3-20": z & (n >= 3) & (n <= 20),
            "bỏ 5 lớn": z & ~big,
        }.items():
            for ref in ("nửa nửa", "trộn cuốn chiếu (cả hai)"):
                o = []
                for q in (["trộn cuốn chiếu (cả hai)"] if ref == "nửa nửa" else []) + [
                    "TX boosting",
                    "C336",
                    "V3",
                ]:
                    g = lambda i: 1 - e[q][s][i].sum() / e[ref][s][i].sum()
                    lo, hi = score.interval(g, w[s], 8, 500, 0)
                    o.append(f"{q} {g(slice(None)):+.1%} ({lo:+.1%}..{hi:+.1%})")
                print(f"  giảm so với {ref} [{lab}]: " + "; ".join(o))
            g = lambda i: 1 - e["V3"][s][i].sum() / e["C336"][s][i].sum()
            lo, hi = score.interval(g, w[s], 8, 500, 0)
            print(f"  V3 so với C336 [{lab}]: {g(slice(None)):+.1%} ({lo:+.1%}..{hi:+.1%})")
