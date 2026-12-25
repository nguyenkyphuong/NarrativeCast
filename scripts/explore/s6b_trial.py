"""S6b: mô phỏng Top-5 đủ luật nhãn từ λ̂ có sẵn. Dùng: s6b_trial.py <h> [seed] [train|val]

val chỉ chấm origin từ 07/2025 và nhãn chín trước 2026; λ̂ của val do s6b_intensity.py dựng.

N = trung bình hình học mọi λ̂ chỉ dùng số đếm; S = thêm mọi biến thể ngữ nghĩa V1–V4 (không chọn).
"""

import sys

import numpy as np
import polars as pl

from narrativecast.config import load_config
from narrativecast.forecast import intensity, labels, panel, score
from narrativecast.narratives.space import DAY

cfg, h = load_config(), int(sys.argv[1])
rng = np.random.default_rng(int(sys.argv[2]) if len(sys.argv) > 2 else 0)
K, DRAWS, WARM = ["T", "narrative"], 20_000, 12
NUM = ["TX boosting", "TX poisson", "C336"]
SEM = ["V1", "V2", "V3", "V4"]
stage = sys.argv[3] if len(sys.argv) > 3 else "train"
if stage not in ("train", "val"):
    raise SystemExit("chỉ train hoặc val")
least = cfg["forecast"]["floors"][h][0]
views = labels.Views(*panel.load(cfg, stage))
limit = panel.limit_of(cfg, stage)
times = labels.origins_with_labels(views.times, h, limit)


def seen(T):
    v = views.full(T, h)
    f = v.t >= T
    a, r = (labels.distinct(v.k[f], c[f], len(v.ids)) for c in (v.author, v.root))
    return pl.DataFrame({"T": T, "narrative": v.ids, "count": a, "threads": r})


past = pl.concat([seen(T) for T in times])
file = "data/interim/s6b/intensity_val.parquet"
if stage == "train":
    file = panel.file_of(cfg, stage, "intensity")
lam = pl.read_parquet(file).filter((pl.col("h") == h) & (pl.col("T") + h * DAY <= limit))
lam = lam.pivot("model", index=K, values="m").sort(K)
logs = {m: np.log(np.maximum(lam[m].to_numpy(), 1e-3)) for m in NUM + SEM}
lam = lam.select(K).with_columns(
    N=pl.Series(np.exp(np.mean([logs[m] for m in NUM], axis=0))),
    S=pl.Series(np.exp(np.mean([logs[m] for m in NUM + SEM], axis=0))),
)


def simulate(name):
    d, out = lam.join(past, on=K, how="left"), []
    for T in sorted(lam["T"].unique()):
        old = d.filter((pl.col("T") + h * DAY <= T) & pl.col("count").is_not_null())
        if old["T"].n_unique() < WARM:
            continue
        m, c = old[name].to_numpy(), old["count"].to_numpy()
        week = old.group_by("T").agg(pl.col(name).sum(), pl.col("count").sum())
        ratio = np.log(week["count"].to_numpy() / week[name].to_numpy())
        a = max(1e-3, ((c - m) ** 2 - m).sum() / (m**2).sum())
        ok = np.array(
            [
                (
                    old.filter(pl.col("count") == n)["threads"] >= cfg["forecast"]["floors"][h][1]
                ).mean()
                or 0
                for n in range(least, 12)
            ]
        )  # P(đủ thread | số tác giả); từ 12 tác giả coi như luôn đủ
        now = d.filter(pl.col("T") == T)
        mu = now[name].to_numpy() * np.exp(rng.normal(0, ratio.std(), (DRAWS, 1)))
        x = rng.poisson(mu * rng.gamma(1 / a, a, (DRAWS, len(now))))
        line = np.partition(x, x.shape[1] - 5, axis=1)[:, [-5]]
        chance = np.where(x >= 12, 1.0, ok[np.clip(x - least, 0, 11 - least)])
        p = ((x >= least) & (x >= line)) * chance
        out.append(now.select(K).with_columns(pl.Series(name, p.mean(0))))
    return pl.concat(out)


y = pl.read_parquet(panel.file_of(cfg, stage, "y")).filter(pl.col("h") == h)
d = y.select(*K, "y", "strict").join(simulate("N"), on=K).join(simulate("S"), on=K)
for f in ("s_learn", "s_plain"):
    s = pl.read_parquet(panel.file_of(cfg, stage, f)).filter(pl.col("h") == h)
    s = s.filter(pl.col("method").is_in(["logistic T", "Quay về trung bình"]))
    d = d.join(s.pivot("method", index=K, values="s"), on=K)
if stage == "val":
    d = d.filter(pl.col("T") >= cfg["data"]["dev_end_epoch"])
d = d.sort(K)
A, w = {c: d[c].to_numpy() for c in d.columns}, d["T"].to_numpy()


def lo(p):
    p = np.clip(p, 2.5e-4, 1 - 2.5e-4)
    return np.log(p / (1 - p))


for n in "NS":
    A["mix " + n] = (lo(A[n]) + lo(A["logistic T"])) / 2
print(f"h={h} hàng {len(d)} dương {A['y'].sum()} chặt {A['strict'].sum()}")
names = ["Quay về trung bình", "logistic T", "N", "S", "mix N", "mix S"]
cut = np.unique(w)[len(np.unique(w)) // 2]
for n in names:
    f = [score.ap(A["y"][z], A[n][z]) for z in (w > 0, w < cut, w >= cut)]
    print(
        f"{n:20s} AP {f[0]:.3f} (nửa đầu {f[1]:.3f}, sau {f[2]:.3f}) chặt {score.ap(A['strict'], A[n]):.3f}"
    )
pairs = [("mix N", "logistic T"), ("mix S", "mix N"), ("mix S", "logistic T"), ("S", "N"),
         ("N", "logistic T"), ("mix S", "Quay về trung bình")]  # fmt: skip
for lab in ("y", "strict"):
    for a, b in pairs:

        def gap(i, a=a, b=b, lab=lab):
            return score.ap(A[lab][i], A[a][i]) - score.ap(A[lab][i], A[b][i])

        r = [score.interval(gap, w, k, 1000, cfg["seed"]) for k in (4, 8)]
        print(
            f"{lab:6s} {a} − {b}: {gap(slice(None)):+.3f} | "
            + " | ".join(f"{u:+.3f}..{v:+.3f}" for u, v in r)
        )
