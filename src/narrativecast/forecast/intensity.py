"""Phần thêm ngữ nghĩa δ = log λ̂(T+X+S) − log λ̂(T+X) (docs/06_design.md §8).

λ̂ là hồi quy Poisson số tác giả đã xác nhận trong [T, T+h) trên mọi narrative của kho, học cuốn
chiếu: tại T chỉ dùng origin có nhãn đã chín. Chạy: python -m narrativecast.forecast.intensity train
"""

from __future__ import annotations

import sys
import warnings
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import polars as pl
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import PoissonRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from narrativecast.config import load_config
from narrativecast.forecast import features, labels
from narrativecast.forecast.panel import file_of, limit_of, load
from narrativecast.forecast.semantic import FAMILIES
from narrativecast.narratives.space import DAY

FIRST = 8  # số origin tối thiểu trước khi khớp λ̂; trước đó δ = 0
PENALTY = (0.03, 0.1, 0.3, 1.0)
PARTS = 16
CONTENT = [f"pc{k}" for k in range(PARTS)]
ALL = [c for f in FAMILIES.values() for c in f]
VARIANTS = {
    "V1": ("poisson", ALL),
    "V2": ("poisson", ALL + CONTENT),
    "V3": ("boosting", ALL),
    "V4": ("poisson", FAMILIES["S3"] + FAMILIES["S5"]),
}

CONTROL = "C336"  # đối chứng: T+X cộng số đếm cứng 336 ngày, không có ngữ nghĩa
MODELS = VARIANTS | {CONTROL: ("boosting", ["hard_long"])}


def everyone(views: labels.Views, T: int, rule: dict) -> pl.DataFrame:
    """Đặc trưng T+X cho mọi narrative trong kho, không chỉ ứng viên."""
    x = features.at(views, T, rule | {"top": 0, "candidate_authors": 0})
    a = x["n28"].to_numpy()
    line = np.sort(a)[::-1][min(rule["top"], len(a)) - 1]
    return x.with_columns(gap=pl.Series(np.log1p(line) - np.log1p(a)))


def outcomes(views: labels.Views, T: int, h: int) -> pl.DataFrame:
    v = views.full(T, h)
    f = v.t >= T
    count = labels.distinct(v.k[f], v.author[f], len(v.ids))
    return pl.DataFrame({"T": T, "narrative": v.ids, "count": count})


def contents(cfg: dict, stage: str) -> pl.DataFrame:
    """Thành phần chính của tâm narrative; PCA chỉ học trên bài trước origin đầu tiên."""
    from sklearn.decomposition import PCA

    from narrativecast.forecast.extra import registry

    reg = registry(cfg, stage != "train")
    warm = reg.feed.window(cfg["data"]["start_epoch"], reg.feed.space.first)
    pca = PCA(PARTS, random_state=cfg["seed"], svd_solver="randomized").fit(warm.z)
    parts = []
    for T, s in reg.snapshots.items():
        if T < limit_of(cfg, stage):
            z = pca.transform(s.centers)
            columns = {c: z[:, k] for k, c in enumerate(CONTENT)}
            parts.append(pl.DataFrame({"T": T, "narrative": s.ids} | columns))
    return pl.concat(parts)


def model(kind: str, penalty: float, seed: int):
    if kind == "poisson":
        return make_pipeline(
            StandardScaler(),
            PoissonRegressor(alpha=penalty, solver="newton-cholesky", max_iter=300),
        )
    return HistGradientBoostingRegressor(
        loss="poisson", max_depth=3, max_iter=100, learning_rate=0.05, min_samples_leaf=40,
        l2_regularization=penalty, early_stopping=False, random_state=seed,
    )  # fmt: skip


def deviance(y: np.ndarray, m: np.ndarray) -> np.ndarray:
    m = np.maximum(m, 1e-6)
    return 2 * (np.where(y > 0, y * np.log(np.maximum(y, 1) / m), 0) - (y - m))


def rolling(x: pl.DataFrame, y: pl.DataFrame, h: int, cols: list[str], kind: str, penalty, seed):
    """λ̂ ngoài mẫu cho mọi origin từ `FIRST`; hàng học phải có T + h ≤ origin đang dự báo."""
    d, out = x.join(y, on=["T", "narrative"], how="inner"), []
    for T in sorted(x["T"].unique())[FIRST:]:
        past, now = d.filter(pl.col("T") + h * DAY <= T), x.filter(pl.col("T") == T)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            fit = model(kind, penalty, seed).fit(past.select(cols).to_numpy(), past["count"])
        out.append(
            now.select("T", "narrative").with_columns(
                m=pl.Series(fit.predict(now.select(cols).to_numpy()))
            )
        )
    return pl.concat(out)


def tuned(tried: list[pl.DataFrame], y: pl.DataFrame, h: int) -> pl.DataFrame:
    """Tại mỗi T lấy mức phạt có độ lệch nhỏ nhất trên dự đoán đã chín trước T."""
    joined = [d.join(y, on=["T", "narrative"], how="inner") for d in tried]
    loss = [
        d.with_columns(e=pl.Series(deviance(d["count"].to_numpy(), d["m"].to_numpy())))
        .group_by("T").agg(pl.col("e").sum()).sort("T")
        for d in joined
    ]  # fmt: skip
    out = []
    for T in sorted(tried[0]["T"].unique()):
        total = [d.filter(pl.col("T") + h * DAY <= T)["e"].sum() for d in loss]
        best = int(np.argmin(total)) if any(total) else len(tried) - 1
        out.append(tried[best].filter(pl.col("T") == T))
    return pl.concat(out)


def one(job: tuple) -> pl.DataFrame:
    x, y, h, cols, kind, name, seed = job
    grid = PENALTY if kind == "poisson" else PENALTY[-1:]  # boosting chậm hơn nhiều: một cấu hình
    tried = [rolling(x, y, h, cols, kind, a, seed) for a in grid]
    print(name, h, flush=True)
    return tuned(tried, y, h).with_columns(model=pl.lit(name), h=pl.lit(h))


def build(cfg: dict, stage: str, variants: tuple[str, ...] = tuple(MODELS)) -> None:
    views, limit, rule = labels.Views(*load(cfg, stage)), limit_of(cfg, stage), cfg["forecast"]
    x = pl.concat([everyone(views, T, rule) for T in views.times])
    x = x.join(pl.read_parquet(file_of(cfg, stage, "sem")), on=["T", "narrative"], how="inner")
    if any(set(MODELS[v][1]) & set(CONTENT) for v in variants):
        x = x.join(contents(cfg, stage), on=["T", "narrative"], how="inner")
    x, jobs = x.sort("T", "narrative"), []
    kinds = {MODELS[v][0] for v in variants}
    for h in rule["horizons"]:
        times = labels.origins_with_labels(views.times, h, limit)
        y = pl.concat([outcomes(views, T, h) for T in times])
        tx = features.TIERS["TX"]
        jobs += [(x, y, h, tx, k, f"TX {k}", cfg["seed"]) for k in sorted(kinds)]
        jobs += [(x, y, h, tx + MODELS[v][1], MODELS[v][0], v, cfg["seed"]) for v in variants]
    with ProcessPoolExecutor(4) as pool:
        got = pl.concat(pool.map(one, jobs))
    got.write_parquet(file_of(cfg, stage, "intensity"))
    print(stage, "đã khớp", len(jobs), "mô hình λ̂")


def increments(got: pl.DataFrame, h: int) -> pl.DataFrame:
    """Cột δ của mỗi biến thể và cột đối chứng log λ̂(T+X), theo (T, narrative)."""
    wide = got.filter(pl.col("h") == h).with_columns(pl.col("m").clip(1e-3).log())
    wide = wide.pivot("model", index=["T", "narrative"], values="m")
    have = [v for v in VARIANTS if v in wide.columns]
    return wide.select(
        "T",
        "narrative",
        count_only=pl.col("TX poisson") if "TX poisson" in wide.columns else pl.lit(0.0),
        **{f"delta_{v}": pl.col(v) - pl.col(f"TX {VARIANTS[v][0]}") for v in have},
    )


if __name__ == "__main__":
    build(load_config(), sys.argv[1])
