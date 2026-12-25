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
    nar = d["narrative"].to_numpy()
    B = "trộn cuốn chiếu (cả hai)"
    for part, z in {"train": w + h * DAY <= dev, "val": w >= dev}.items():
        wk = np.unique(w[z])
        ids, ic = np.unique(nar[z], return_inverse=True)
        g = np.random.default_rng(0)
        for a, b in (("C336", B), ("V3", B), ("V3", "C336")):
            A, Bb = e[a][z], e[b][z]
            sa, sb = np.bincount(ic, A), np.bincount(ic, Bb)
            q = []
            for _ in range(2000):
                j = g.integers(len(ids), size=len(ids))
                q.append(1 - sa[j].sum() / sb[j].sum())
            wins = np.mean([A[w[z] == T].sum() < Bb[w[z] == T].sum() for T in wk])
            ga = sb - sa
            top = np.sort(ga)[::-1]
            print(
                f"h={h} {part} tuần={len(wk)} narrative={len(ids)} {a} so {b}: {1 - A.sum() / Bb.sum():+.1%} KTC theo narrative ({np.quantile(q, 0.025):+.1%}..{np.quantile(q, 0.975):+.1%}); thắng {wins:.0%} tuần; bỏ 5 narrative lợi nhất {1 - (sa.sum() - sa[np.argsort(-ga)[:5]].sum()) / (sb.sum() - sb[np.argsort(-ga)[:5]].sum()):+.1%}"
            )
