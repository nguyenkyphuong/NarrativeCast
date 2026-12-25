import numpy as np, polars as pl
from narrativecast.config import load_config
from narrativecast.forecast import intensity, labels, panel, score
from narrativecast.narratives.space import DAY

cfg, K = load_config(), ["T", "narrative"]
end, dev = panel.limit_of(cfg, "val"), cfg["data"]["dev_end_epoch"]
rows, alive = panel.load(cfg, "val")
full = labels.Views(rows, alive)
authors = rows["author"].unique().sort().to_numpy()
ev = lambda v: (
    pl.concat(
        [intensity.everyone(v, T, cfg["forecast"]).select(*K, "n28") for T in v.times if T < end]
    )
    .sort("narrative", "T")
    .with_columns(long=pl.col("n28").rolling_mean(48, min_samples=1).over("narrative"))
)
F = ev(full)
thin = {}
for keep in (0.75, 0.5, 0.25):
    for s in range(3):
        some = authors[np.random.default_rng(s).random(len(authors)) < keep]
        thin[keep, s] = ev(labels.Views(rows.filter(pl.col("author").is_in(some)), alive))
dv = intensity.deviance
lam = pl.read_parquet("data/interim/s6b/intensity_val.parquet")
for h in (28, 14, 7):
    y = pl.concat(
        [intensity.outcomes(full, T, h) for T in labels.origins_with_labels(full.times, h, end)]
    )
    base = F.join(y, on=K).sort(K)
    w = base["T"].to_numpy()
    c = base["count"].to_numpy().astype(float)
    n0 = base["n28"].to_numpy().astype(float)
    z = n0 >= 3
    code = np.unique(w, return_inverse=True)[1]
    sh = lambda v: v / np.maximum(np.bincount(code, v), 1e-9)[code]
    tot = np.bincount(code, c)[code]

    def run(d):
        n, l = (d[q].to_numpy().astype(float) for q in ("n28", "long"))
        m = sh((n + l) / 2 + 0.25) * tot
        e = dv(c, m)
        # nhãn cố định (đếm đủ), chỉ đầu vào thưa
        a = score.auc(
            (sh(c) > sh(n0)).astype(int)[z], (np.log(sh(l + 0.1)) - np.log(sh(n + 0.1)))[z]
        )
        return {
            p: e[q].mean() for p, q in {"train": w + h * DAY <= dev, "val": w >= dev}.items()
        }, a

    e0, a0 = run(base)
    print(f"h={h} đủ: độ lệch {e0['train']:.3f}/{e0['val']:.3f}, AUC nhãn cố định {a0:.3f}")
    for keep in (0.75, 0.5, 0.25):
        r = [run(base.select(K).join(thin[keep, s], on=K, how="left").sort(K)) for s in range(3)]
        print(
            f"  đầu vào giữ {keep:.0%}, kết cục đủ: độ lệch train {np.mean([q[0]['train'] for q in r]) / e0['train'] - 1:+.1%}, val {np.mean([q[0]['val'] for q in r]) / e0['val'] - 1:+.1%}; AUC nhãn cố định {np.mean([q[1] for q in r]):.3f}"
        )
    # mô phỏng: cường độ thật; có và không có thay đổi thật
    d = base.join(
        lam.filter((pl.col("h") == h) & (pl.col("model") == "C336")).select(*K, "m"), on=K
    ).sort(K)
    g = np.random.default_rng(1)
    w2 = d["T"].to_numpy()
    cd = np.unique(w2, return_inverse=True)[1]
    s2 = lambda v: v / np.maximum(np.bincount(cd, v), 1e-9)[cd]
    L = d["m"].to_numpy() * 28 / h
    for sd in (0, 0.5):
        for keep in (1, 0.5):
            o = []
            for _ in range(20):
                f = L * np.exp(sd * g.standard_normal(len(L)) - sd**2 / 2)
                n = g.poisson(L * keep).astype(float)
                cc = g.poisson(f * keep * h / 28).astype(float)
                q = L >= 5
                up = (s2(cc) > s2(n)).astype(int)
                sc = lambda v: (np.log(s2(v + 0.1)) - np.log(s2(n + 0.1)))[q]
                o.append(
                    [
                        score.auc(up[q], sc(L)),
                        score.auc(up[q], sc(f)),
                        score.auc(up[q], sc(L * np.exp(0.3 * g.standard_normal(len(L))))),
                    ]
                )
            print(
                f"  mô phỏng: đổi thật sd={sd}, giữ {keep}: AUC biết mức nền {np.mean(o, 0)[0]:.3f}; biết cả tương lai {np.mean(o, 0)[1]:.3f}; mức nền nhiễu {np.mean(o, 0)[2]:.3f}"
            )
