"""Chỉ số, hiệu chuẩn, bootstrap theo khối tuần và MDE."""

from __future__ import annotations

import numpy as np
from sklearn.linear_model import LogisticRegression


def ap(y: np.ndarray, s: np.ndarray) -> float:
    """Average precision; hòa điểm tính theo ngưỡng chung (như scikit-learn)."""
    if not y.any():
        return float("nan")
    order = np.argsort(-s, kind="stable")
    y, s = y[order], s[order]
    end = np.r_[np.flatnonzero(np.diff(s)), len(s) - 1]
    hit = np.cumsum(y)[end]
    return float((np.diff(np.r_[0, hit]) * hit / (end + 1)).sum() / hit[-1])


def auc(y: np.ndarray, s: np.ndarray) -> float:
    from scipy.stats import rankdata

    n = int(y.sum())
    if n in (0, len(y)):
        return float("nan")
    return float((rankdata(s)[y > 0].sum() - n * (n + 1) / 2) / (n * (len(y) - n)))


def precision_at(y, s, week, k: int = 5) -> float:
    """Trung bình theo tuần; hòa điểm lấy kỳ vọng, để thứ tự hàng không ảnh hưởng."""
    out = []
    for w in np.unique(week):
        a, b = y[week == w], s[week == w]
        n = min(k, len(a))
        cut = np.sort(b)[::-1][n - 1]
        sure, tie = b > cut, b == cut
        out.append((a[sure].sum() + (n - sure.sum()) * a[tie].mean()) / n)
    return float(np.mean(out))


def brier_skill(y, p, base) -> float:
    return float(1 - ((p - y) ** 2).sum() / ((base - y) ** 2).sum())


def platt(train_s, train_y, s) -> np.ndarray:
    """Hiệu chuẩn chung cho mọi phương pháp, học từ điểm ngoài mẫu trong quá khứ."""
    mean, sd = train_s.mean(), train_s.std() + 1e-9
    fit = LogisticRegression(alpha=1.0).fit(((train_s - mean) / sd)[:, None], train_y)
    return fit.predict_proba(((s - mean) / sd)[:, None])[:, 1]


def draws(week: np.ndarray, block: int, times: int, seed: int, size: int | None = None):
    """Chỉ số hàng cho từng lần rút khối tuần liên tiếp (vòng tròn)."""
    weeks, code = np.unique(week, return_inverse=True)
    n, rng = len(weeks), np.random.default_rng(seed)
    rows = [np.flatnonzero(code == w) for w in range(n)]
    size = size or n
    for _ in range(times):
        first = rng.integers(0, n, -(-size // block))
        pick = ((first[:, None] + np.arange(block)) % n).ravel()[:size]
        yield (
            np.concatenate([rows[w] for w in pick]),
            np.repeat(np.arange(size), [len(rows[w]) for w in pick]),
        )


def interval(stat, week, block: int, times: int, seed: int) -> tuple[float, float]:
    got = np.array([stat(i) for i, _ in draws(week, block, times, seed)])
    return tuple(np.nanquantile(got, [0.025, 0.975]))


def within_week_p(y, s, week, who, times: int, seed: int) -> tuple[float, float]:
    """(p, AP trung bình khi xáo nhãn giữa các ứng viên trong từng tuần).

    Nhãn h = 28 của hai tuần kề nhau chồng 3/4 nên xáo độc lập từng tuần cho p quá nhỏ. Ở đây mỗi
    narrative nhận hai khóa ngẫu nhiên cố định cho mọi tuần; trong tuần, nhãn xếp theo khóa thứ
    nhất được ghép vào điểm xếp theo khóa thứ hai, nên cả nhãn lẫn điểm vẫn kéo dài qua các tuần.
    """
    rng, seen = np.random.default_rng(seed), ap(y, s)
    _, code = np.unique(who, return_inverse=True)
    n, got = code.max() + 1, []
    for _ in range(times):
        a, b = (np.lexsort((rng.random(n)[code], week)) for _ in range(2))
        got.append(ap(y[a], s[b]))
    return (1 + sum(g >= seen for g in got)) / (times + 1), float(np.mean(got))


def mde(y, a, b, week, size, block, effects, sims=200, boots=200, seed=0) -> list[tuple]:
    """Lực của phép so ghép cặp AP giữa hai mô hình có thật (điểm logit `a`, `b`).

    Giữ nguyên bất đồng giữa hai mô hình, kể cả phần kéo dài nhiều tuần: rút khối cả cặp điểm.
    `b` được dời ở nhãn dương để AP hai bên bằng nhau (giả thuyết không), rồi cộng `effect`.
    Trả về (effect, chênh AP trung bình, tỉ lệ KTC 95% nằm hẳn trên 0).
    """
    lo, hi, goal = -5.0, 5.0, ap(y, a)
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if ap(y, b + mid * y) > goal else (mid, hi)
    out, rng = [], np.random.default_rng(seed)
    for effect in effects:
        moved, gain, hit = b + (hi + effect) * y, [], 0
        for i, w in draws(week, block, sims, seed + 1, size):
            gain.append(ap(y[i], moved[i]) - ap(y[i], a[i]))
            boot = [
                ap(y[i][j], moved[i][j]) - ap(y[i][j], a[i][j])
                for j, _ in draws(w, block, boots, int(rng.integers(1 << 31)))
            ]
            hit += np.nanquantile(boot, 0.025) > 0
        out.append((effect, float(np.nanmean(gain)), hit / sims))
    return out
