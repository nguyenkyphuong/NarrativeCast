"""Cơ chế của H6 (docs/s6b_log.md). Dùng: s7_mechanism.py lexical|fit|report"""

import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import polars as pl
import scipy.sparse as sp

from narrativecast.config import load_config
from narrativecast.forecast import features, intensity, labels, panel, score
from narrativecast.forecast.extra import registry
from narrativecast.forecast.labels import distinct, position
from narrativecast.forecast.semantic import BLOCKS, FAMILIES
from narrativecast.narratives.build import texts
from narrativecast.narratives.feed import LoadedFeed
from narrativecast.narratives.space import DAY, epoch

cfg, K, L = load_config(), ["T", "narrative"], np.log1p
OUT = "data/interim/s6b/"
S3, LEX = FAMILIES["S3"], ["lex", "lex_change", "lex_spread"]
MODELS = {
    "M1": ["hard_long", *S3],
    "M2": ["hard_long", *LEX],
    "M3": ["hard_long", *[c for f, v in FAMILIES.items() if f != "S3" for c in v]],
    "M4": ["hard_long", *[f"{c}_shuffled" for c in S3]],
}


def lexical():
    from sklearn.feature_extraction.text import HashingVectorizer

    reg, start = registry(cfg, True), cfg["data"]["start_epoch"]
    times = sorted(reg.snapshots)
    feed = LoadedFeed(reg.feed.space, start, times[-1], True)
    reg.feed, every = feed, feed.all
    hasher = HashingVectorizer(
        n_features=2**18, stop_words="english", ngram_range=(1, 2), alternate_sign=False, norm=None
    )
    known = texts(cfg, set(every.id.tolist()), times[-1])
    x = hasher.transform([known[i][1] for i in every.id.tolist()]).tocsr()
    x.data = 1 + np.log(x.data)
    warm = x[: int(np.searchsorted(every.t, times[0]))]  # idf chỉ học trước origin đầu tiên
    df = np.bincount(warm.indices, minlength=x.shape[1])
    idf = np.log((1 + warm.shape[0]) / (1 + df)) + 1

    def unit(m):
        m = m @ sp.diags(idf)
        size = np.sqrt(np.asarray(m.multiply(m).sum(1)).ravel())
        return sp.diags(1 / np.maximum(size, 1e-9)) @ m

    x, out = unit(x).tocsr(), []
    for T in times:
        snap = reg.snapshots[T]
        ids = np.sort(snap.ids)
        end = int(np.searchsorted(every.t, T))
        lo = int(np.searchsorted(every.t, max(start, T - 28 * DAY * (BLOCKS + 1))))
        cut = int(np.searchsorted(every.t, T - 28 * DAY))
        now = every.take(np.arange(cut, end))
        sure = position(ids, reg.label(T, now))
        got = np.flatnonzero(sure >= 0)
        member = sp.csr_matrix((np.ones(len(got)), (sure[got], got)), (len(ids), len(now)))
        size = np.maximum(np.asarray(member.sum(1)).ravel(), 1)
        said = hasher.transform([reg.claims[i] for i in ids.tolist()])
        center = sp.diags(1 / size) @ member @ x[cut:end] + unit(said)
        length = np.sqrt(np.asarray(center.multiply(center).sum(1)).ravel())
        s = np.asarray((x[lo:end] @ (sp.diags(1 / np.maximum(length, 1e-9)) @ center).T).todense())
        k, best = s.argmax(1), s.max(1)
        share = (snap.nearest(now.z, 1)[:, 0] >= 0).mean()
        k = np.where(best >= np.quantile(best[cut - lo :], 1 - share), k, -1)
        t, author = every.t[lo:end], every.author[lo:end]
        counts, crowds = np.zeros((BLOCKS, len(ids))), np.zeros(BLOCKS)
        for b in range(BLOCKS):
            e = T - 28 * DAY * (b + 1)
            if e - 28 * DAY < start:
                break
            m = (t >= e - 28 * DAY) & (t < e)
            counts[b], crowds[b] = distinct(k[m], author[m], len(ids)), len(np.unique(author[m]))
        m = t >= T - 28 * DAY
        wide, crowd, seen = (
            distinct(k[m], author[m], len(ids)),
            len(np.unique(author[m])),
            int((crowds > 0).sum()),
        )
        lex = L(crowd * counts.sum(0) / max(crowds.sum(), 1))
        spread = (counts[:seen] > 0).mean(0) if seen else np.zeros(len(ids))
        out.append(
            pl.DataFrame(
                {
                    "T": T,
                    "narrative": ids,
                    "lex": lex,
                    "lex_change": L(wide) - lex,
                    "lex_spread": spread,
                }
            )
        )
        if len(out) % 40 == 0:
            print(len(out), "/", len(times), flush=True)
    pl.concat(out).write_parquet(OUT + "lexical.parquet")


def fit():
    views = labels.Views(*panel.load(cfg, "test"))
    limit = panel.limit_of(cfg, "test")
    x = pl.concat([intensity.everyone(views, T, cfg["forecast"]) for T in views.times])
    x = x.join(pl.read_parquet(panel.file_of(cfg, "test", "sem")), on=K, how="inner")
    x = x.join(pl.read_parquet(OUT + "lexical.parquet"), on=K, how="inner").sort(K)
    rng, mixed = np.random.default_rng(cfg["seed"]), []
    for _, g in x.group_by("T", maintain_order=True):
        p = rng.permutation(len(g))
        mixed.append(g.with_columns(**{f"{c}_shuffled": g[c][p] for c in S3}))
    x, jobs = pl.concat(mixed), []
    for h in cfg["forecast"]["horizons"]:
        times = labels.origins_with_labels(views.times, h, limit)
        y = pl.concat([intensity.outcomes(views, T, h) for T in times])
        y.write_parquet(OUT + f"outcomes_{h}.parquet")
        for name, cols in MODELS.items():
            jobs.append((x, y, h, features.TIERS["TX"] + cols, "boosting", name, cfg["seed"]))
    with ProcessPoolExecutor(4) as pool:
        pl.concat(pool.map(intensity.one, jobs)).write_parquet(OUT + "mechanism.parquet")


def report():
    alive = pl.read_parquet(panel.file_of(cfg, "test", "alive"))
    sealed = pl.read_parquet(panel.file_of(cfg, "test", "intensity"))
    lam = pl.concat(
        [
            pl.read_parquet(OUT + "mechanism.parquet"),
            sealed.select("T", "narrative", "m", "model", "h"),
        ]
    )
    dev, first = cfg["data"]["dev_end_epoch"], epoch(cfg["forecast"]["test_first"])
    for h in cfg["forecast"]["horizons"]:
        d = lam.filter(pl.col("h") == h).pivot("model", index=K, values="m")
        d = d.join(pl.read_parquet(OUT + f"outcomes_{h}.parquet"), on=K).join(alive, on=K)
        d = d.filter((pl.col("T") - pl.col("born")) / DAY < 28).sort(K)
        w, c = d["T"].to_numpy(), d["count"].to_numpy()
        e = {m: intensity.deviance(c, d[m].to_numpy()) for m in ("C336", "V3", *MODELS)}
        parts = {
            "train": w + h * DAY <= dev,
            "val": (w >= dev) & (w + h * DAY <= epoch(cfg["forecast"]["val_end"])),
            "test": w >= first,
            "cả ba": w > 0,
        }
        for name, z in parts.items():
            print(
                f"== h={h} {name}: {z.sum()} hàng, {d.filter(pl.Series(z))['narrative'].n_unique()} narrative"
            )
            for a, b in (
                ("V3", "C336"),
                ("M1", "C336"),
                ("M2", "C336"),
                ("M3", "C336"),
                ("M4", "C336"),
                ("M1", "M2"),
            ):
                p, q, u = e[a][z], e[b][z], w[z]
                f = lambda i, p=p, q=q: 1 - p[i].sum() / q[i].sum()  # noqa: E731
                r = [score.interval(f, u, k, 1000, 0) for k in (4, 8)]
                print(
                    f"  {a} so với {b}: {f(slice(None)):+.3f}  "
                    + "  ".join(f"{lo:+.3f}..{hi:+.3f}" for lo, hi in r)
                )


if __name__ == "__main__":
    {"lexical": lexical, "fit": fit, "report": report}[sys.argv[1]]()
