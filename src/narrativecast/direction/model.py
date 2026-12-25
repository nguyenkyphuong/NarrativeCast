"""Mô hình dự báo hướng (docs/09_forecast.md §2): mức chung × chia phần → phân phối → hướng.

Mọi hàm học tại T chỉ nhận hàng của origin có T' + h ≤ T.
"""

from __future__ import annotations

import warnings

import numpy as np
import polars as pl
from scipy.stats import binom, nbinom
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import LogisticRegression, PoissonRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from narrativecast.direction.table import HALF
from narrativecast.forecast.intensity import FAMILIES, deviance
from narrativecast.narratives.space import DAY

RATES = [f"r{w}" for w in HALF] + ["r_now", "r_long"]
SHAPE = [
    "momentum", "accel", "volatility", "age", "rank", "gap", "recency", "threads",
    "posts_per_author", "top_thread", "new_authors",
]  # fmt: skip
PLAIN = RATES + SHAPE
SEMANTIC = [c for f in FAMILIES.values() for c in f]
BLEND = [(a, e) for a in np.arange(0, 1.01, 0.1) for e in (0.03, 0.1, 0.25, 0.5)]
SPREAD = [(a, b) for a in (0.1, 0.2, 0.3, 0.5, 0.8, 1.2, 2, 3) for b in (0, 0.5, 1)]
WARM, RECENT, PRIOR = 16, 26, 4  # origin khởi động; số origin đặt mức; độ co của mức
ROWS, SHOWN = 300, 250  # số hàng đã chín tối thiểu cho độ phân tán và cho bộ học hướng
ACTIVE, ALPHA, TOP = 3, 0.2, 400  # n tối thiểu để chấm hướng; mức cắt nhãn; số đếm lớn nhất
BLOCK = 8  # TabPFN học lại sau mỗi 8 origin
MEMBERS = {
    "trộn": ["blend"],
    "không ngữ nghĩa": ["blend", "linear", "boost", "resid"],
    "đủ": ["blend", "linear", "boost", "resid", "resid_s"],
}


class Weeks:
    """Mảng của bảng học, sắp theo (T, narrative); `count` là nan khi nhãn chưa có."""

    def __init__(self, d: pl.DataFrame, h: int):
        self.h, self.T = h, d["T"].to_numpy()
        self.times, self.code = np.unique(self.T, return_inverse=True)
        self.n = d["n28"].to_numpy().astype(float)
        self.c = d["count"].cast(pl.Float64).fill_null(np.nan).to_numpy()
        self.long = np.expm1(d["hard_long"].to_numpy())
        self.now = np.maximum(np.bincount(self.code, self.n), 1)
        self.ahead = np.bincount(self.code, self.c)
        ema = {f"r{w}": (4 * d[f"ema{w}"].to_numpy() + 0.05) for w in HALF}
        ema |= {"r_now": self.n + 0.2, "r_long": self.long + 0.2}
        rates = [pl.Series(k, np.log(v / self.now[self.code])) for k, v in ema.items()]
        self.x = d.with_columns(rates)

    def ripe(self, T: int) -> np.ndarray:
        return (self.T + self.h * DAY <= T) & ~np.isnan(self.c)

    def spread(self, m: np.ndarray) -> np.ndarray:
        """Chia mỗi tuần cho tổng của nó."""
        return m / np.bincount(self.code, m)[self.code]


def level(w: Weeks) -> np.ndarray:
    """Tổng số tác giả dự kiến của mỗi tuần: hệ số đã chín, co về h/28."""
    out, base = np.empty(len(w.times)), w.h / 28
    for j, T in enumerate(w.times):
        z = np.flatnonzero((w.times + w.h * DAY <= T) & ~np.isnan(w.ahead))[-RECENT:]
        prior = PRIOR * w.now[z].mean() if len(z) else 1.0
        out[j] = w.now[j] * (w.ahead[z].sum() + prior * base) / (w.now[z].sum() + prior)
    return out


def blended(w: Weeks) -> np.ndarray:
    """Trộn mức gần và mức dài hạn; trọng số tốt nhất trên nhãn đã chín."""
    tried = np.stack([w.spread(a * w.n + (1 - a) * w.long + e) for a, e in BLEND])
    loss, out = deviance(np.nan_to_num(w.c), tried * w.ahead[w.code]), np.full(len(w.c), np.nan)
    for j, T in enumerate(w.times):
        z = w.ripe(T)
        if z.any():
            out[w.code == j] = tried[loss[:, z].sum(1).argmin()][w.code == j]
    return out


def boosting(seed: int):
    return HistGradientBoostingRegressor(
        loss="poisson", max_depth=3, max_iter=100, learning_rate=0.05, min_samples_leaf=40,
        l2_regularization=1.0, early_stopping=False, random_state=seed,
    )  # fmt: skip


def shares(w: Weeks, seed: int, every: int) -> dict[str, np.ndarray]:
    """Phần của mỗi narrative trong tuần theo từng thành viên."""
    base = blended(w)
    out = {"blend": base} | {k: np.full(len(base), np.nan) for k in MEMBERS["đủ"][1:]}
    x = {c: w.x.select(c_).to_numpy() for c, c_ in (("p", PLAIN), ("s", PLAIN + SEMANTIC))}
    total, fits = w.ahead[w.code], {}
    for j, T in enumerate(w.times):
        if j < WARM:
            continue
        z, q = w.ripe(T) & ~np.isnan(base) & (np.nan_to_num(total) > 0), w.code == j
        if j % every == 0 or not fits:
            y, b, t = w.c[z] / total[z], base[z], total[z]
            line = make_pipeline(StandardScaler(), PoissonRegressor(alpha=0.03, max_iter=300))
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                line.fit(x["p"][z], y * 1000, poissonregressor__sample_weight=t / 1000)
            fits = {
                "linear": line,
                "boost": boosting(seed).fit(x["p"][z], y * 1000, sample_weight=t / 1000),
                "resid": boosting(seed).fit(x["p"][z], y / b, sample_weight=t * b),
                "resid_s": boosting(seed).fit(x["s"][z], y / b, sample_weight=t * b),
            }
        for k, f in fits.items():
            p = f.predict(x["s" if k == "resid_s" else "p"][q])
            p = p * base[q] if k.startswith("resid") else p
            out[k][q] = p / p.sum()
    return out


def pooled(w: Weeks, parts: dict, names: list[str]) -> np.ndarray:
    return w.spread(np.exp(np.mean([np.log(np.maximum(parts[k], 1e-6)) for k in names], 0)))


def dispersion(w: Weeks, m: np.ndarray) -> np.ndarray:
    """Tham số r của nhị thức âm cho từng hàng; (a, b) chọn trên dự báo đã chín."""
    r = np.stack([m**b / a for a, b in SPREAD])
    loss, out = -nbinom.logpmf(np.nan_to_num(w.c), r, r / (r + m)), np.full(len(m), np.nan)
    for j, T in enumerate(w.times):
        z = w.ripe(T) & ~np.isnan(m)
        if z.sum() >= ROWS:
            out[w.code == j] = r[loss[:, z].mean(1).argmin()][w.code == j]
    return out


def direction(c, n, ratio, alpha: float = ALPHA) -> np.ndarray:
    """2 tăng rõ, 0 giảm rõ, 1 chưa rõ; `ratio` là tổng cửa sổ sau / tổng cửa sổ trước."""
    p = ratio / (1 + ratio)
    up, down = binom.sf(c - 1, n + c, p) <= alpha, binom.cdf(c, n + c, p) <= alpha
    return np.where(up, 2, np.where(down, 0, 1))


def implied(w: Weeks, m, r, total, alpha: float) -> np.ndarray:
    """Xác suất ba hướng suy từ phân phối, với thị phần không đổi tính theo mức dự kiến."""
    out, grid = np.full((len(m), 3), np.nan), np.arange(TOP)[None]
    q = np.flatnonzero((w.n >= ACTIVE) & ~np.isnan(r))
    mass = nbinom.pmf(grid, r[q, None], (r / (r + m))[q, None])
    side = direction(grid, w.n[q, None], (total / w.now)[w.code][q, None], alpha)
    p = np.clip(np.stack([(mass * (side == u)).sum(1) for u in range(3)], 1), 1e-3, 1)
    out[q] = p / p.sum(1, keepdims=True)
    return out


def head_inputs(w: Weeks, p, columns: list[str]) -> np.ndarray:
    odds = np.log(p)
    x = np.column_stack([odds[:, 0] - odds[:, 1], odds[:, 2] - odds[:, 1], np.log1p(w.n)])
    if columns:
        x = np.column_stack([x, w.x.select(columns).to_numpy()])
    return x


def tabular(w: Weeks, p, label, columns: list[str], seed: int) -> np.ndarray:
    """TabPFN v2 (học sẵn trên dữ liệu tổng hợp), cùng đầu vào với logistic.

    Học lại mỗi `BLOCK` origin rồi đoán cả khối một lượt: hàng cần đoán không ảnh hưởng lẫn nhau
    nên kết quả như đoán từng tuần, chỉ nhanh hơn.
    """
    import os

    os.environ.setdefault("TABPFN_DISABLE_TELEMETRY", "1")
    from tabpfn import TabPFNClassifier
    from tabpfn.constants import ModelVersion

    x = head_inputs(w, p, columns)
    use, out, j = ~np.isnan(x).any(1), np.full(p.shape, np.nan), 0
    while j < len(w.times):
        z = w.ripe(w.times[j]) & use
        if z.sum() < SHOWN or len(set(label[z])) < 3:
            j += 1
            continue
        fit = TabPFNClassifier.create_default_for_version(
            ModelVersion.V2, device="mps", n_estimators=4, random_state=seed
        )
        fit.fit(x[z], label[z])
        q = (w.code >= j) & (w.code < j + BLOCK) & use
        if q.any():
            out[q] = fit.predict_proba(x[q])
        j += BLOCK
    return out


def learned(w: Weeks, p, label, columns: list[str], every: int) -> np.ndarray:
    """Logistic ba lớp trên xác suất suy ra, log n và đặc trưng."""
    x = head_inputs(w, p, columns)
    use, out, fit = ~np.isnan(x).any(1), np.full(p.shape, np.nan), None
    for j, T in enumerate(w.times):
        z, q = w.ripe(T) & use, (w.code == j) & use
        if (j % every == 0 or fit is None) and z.sum() >= SHOWN and len(set(label[z])) == 3:
            fit = make_pipeline(StandardScaler(), LogisticRegression(alpha=100, max_iter=500))
            fit.fit(x[z], label[z])
        if fit is not None and q.any():
            out[q] = fit.predict_proba(x[q])
    return out


def base_rate(w: Weeks, label) -> np.ndarray:
    out = np.full((len(label), 3), np.nan)
    for j, T in enumerate(w.times):
        z = w.ripe(T) & (w.n >= ACTIVE)
        if z.any():
            out[w.code == j] = np.bincount(label[z], minlength=3) / z.sum()
    return out


def run(
    d: pl.DataFrame, h: int, seed: int, alpha: float = ALPHA, every: int = 1, deep: bool = False
) -> pl.DataFrame:
    """Dự báo cuốn chiếu cho mọi hàng: m, r và p0/p1/p2 của từng mô hình.

    `deep`: bản 2, đầu học hướng của MỌI mô hình (kể cả đối thủ) có thêm TabPFN.
    """
    w = Weeks(d.sort("T", "narrative"), h)
    total, parts = level(w), shares(w, seed, every)
    label = direction(np.nan_to_num(w.c), w.n, np.nan_to_num(w.ahead / w.now)[w.code], alpha)
    extra = {"trộn": [], "không ngữ nghĩa": PLAIN, "đủ": PLAIN + SEMANTIC}
    guess = {k: pooled(w, parts, v) for k, v in MEMBERS.items()} | {"giữ nguyên": w.n + 0.1}
    keys, out = w.x.select("T", "narrative", "n28", "count"), []
    keys = keys.with_columns(label=pl.Series(np.where(np.isnan(w.c), -1, label)))
    for name, s in guess.items():
        m = np.maximum(w.spread(s) * total[w.code], 1e-3)
        r = dispersion(w, m)
        raw = implied(w, m, r, total, alpha)
        heads = {name: extra.get(name)}
        if name == "trộn":  # đối thủ phụ: cùng phân phối, đầu học được thấy mọi đặc trưng đếm
            heads["trộn + đặc trưng"] = PLAIN
        for head, columns in heads.items():
            p = raw
            if columns is not None:
                p = [raw, learned(w, raw, label, columns, every)]
                if deep:
                    p.append(tabular(w, raw, label, columns, seed))
                p = sum(p) / len(p)
            sides = {f"p{u}": pl.Series(p[:, u]) for u in range(3)}
            out.append(
                keys.with_columns(model=pl.lit(head), m=pl.Series(m), r=pl.Series(r), **sides)
            )
    p = base_rate(w, label)
    rate = {f"p{u}": pl.Series(p[:, u]) for u in range(3)}
    blank = {"m": pl.lit(None, pl.Float64), "r": pl.lit(None, pl.Float64)}
    out.append(keys.with_columns(model=pl.lit("tỉ lệ nền"), **blank, **rate))
    return pl.concat(out).with_columns(h=pl.lit(h))
