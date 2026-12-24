"""Baseline và bộ học. Mọi hàm chỉ nhận hàng của T và hàng quá khứ có nhãn đã chín."""

from __future__ import annotations

import numpy as np
import polars as pl
from scipy.stats import nbinom
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

W = ["w3", "w2", "w1", "w0"]


def level(x: pl.DataFrame, h: int, cfg: dict) -> np.ndarray:
    return x["n28"].to_numpy()


def recent(x: pl.DataFrame, h: int, cfg: dict) -> np.ndarray:
    """Mức của cửa sổ gần nhất dài đúng h ngày (dự báo ngây thơ)."""
    return x[f"n{h}"].to_numpy()


def momentum(x: pl.DataFrame, h: int, cfg: dict) -> np.ndarray:
    return x["momentum"].to_numpy()


def ewma(x: pl.DataFrame, h: int, cfg: dict) -> np.ndarray:
    return x.select(W).to_numpy() @ (0.5 ** np.arange(3, -1, -1))


def reversion(x: pl.DataFrame, h: int, cfg: dict) -> np.ndarray:
    """Quay về trung bình: trung bình của mức hiện tại và mức dài hạn (thang log)."""
    return (x["level"].to_numpy() + x["long"].to_numpy()) / 2


def poisson_gamma(x: pl.DataFrame, h: int, cfg: dict) -> np.ndarray:
    """P(số tác giả đạt sàn của h) khi cường độ có tiên nghiệm gamma khớp từ ứng viên tại T."""
    weeks = x.select(W).to_numpy()
    mean = weeks.mean()
    spread = max(weeks.mean(axis=1).var() - mean / 4, 0.05 * mean**2 + 1e-6)
    b = mean / spread
    a = mean * b
    need = cfg["forecast"]["floors"][h][0]
    return nbinom.sf(need - 1, a + weeks.sum(axis=1), (b + 4) / (b + 4 + h / 7))


def bertrend(x: pl.DataFrame, h: int, cfg: dict) -> np.ndarray:
    """Phỏng theo BERTrend: độ phổ biến suy giảm mũ, chia noise/weak/strong theo phân vị.

    Điểm: weak đang tăng > strong > weak không tăng > noise; trong nhóm xếp theo độ phổ biến.
    """
    p, weeks = cfg["forecast"]["bertrend"], x.select(W).to_numpy()
    pop, series = np.zeros(len(weeks)), []
    quiet = np.zeros(len(weeks))
    for w in weeks.T:
        quiet = np.where(w > 0, 0, quiet + 7)
        pop = np.where(w > 0, pop + w, pop * np.exp(-p["decay"] * quiet**2))
        series.append(pop)
    if not len(pop):
        return pop
    lo, hi = np.percentile(pop, [p["low"], p["high"]])
    rising = series[-1] > series[-2]
    group = np.select([pop < lo, (pop <= hi) & rising, pop > hi], [0, 3, 2], 1)
    return group + pop / (pop.max() + 1)


PLAIN = {
    "Mức 28 ngày": level,
    "Mức h ngày gần nhất": recent,
    "Đà": momentum,
    "EWMA": ewma,
    "Quay về trung bình": reversion,
    "Poisson–Gamma": poisson_gamma,
    "BERTrend phỏng theo": bertrend,
}


def logistic(c: float, seed: int):
    return make_pipeline(StandardScaler(), LogisticRegression(alpha=1 / c, max_iter=2000))


def boosting(setting: list, seed: int):
    depth, rounds = setting
    return HistGradientBoostingClassifier(
        max_depth=depth,
        max_iter=rounds,
        learning_rate=0.05,
        min_samples_leaf=20,
        l2_regularization=1.0,
        early_stopping=False,
        random_state=seed,
    )


LEARNERS = {"logistic": logistic, "boosting": boosting}
