"""Kiểm chứng horizon trên train theo luật ghi trước ở docs/05_design.md §10.

Dùng: uv run python scripts/s5_horizon.py > reports/tables/s5_horizon.md
"""

import numpy as np
import polars as pl
from scipy.stats import spearmanr

from narrativecast.config import load_config
from narrativecast.forecast import features, labels, models, score
from narrativecast.forecast.panel import limit_of, load
from narrativecast.narratives.space import DAY

cfg = load_config()
f, limit = cfg["forecast"], limit_of(cfg, "train")
views, H = labels.Views(*load(cfg, "train")), (3, 7, 14, 21, 28)
rule = f | {"floors": {3: [3, 2], 7: [4, 3], 14: [5, 3], 21: [5, 3], 28: [5, 3]}}
times = [T for T in views.times if T + max(H) * DAY <= limit]
SPLITS = 40
# Mỗi thread thuộc cùng một nửa ở mọi origin và mọi h, để các h so được với nhau.
ROOTS = np.unique(np.concatenate([d["root"].to_numpy() for d in views.panel.values()]))
SIDE = np.random.default_rng(cfg["seed"]).integers(0, 2, (SPLITS, len(ROOTS)))


def halves(v: labels.View, k: np.ndarray) -> np.ndarray:
    """(lần chia, 2): tổng tích và tổng bình phương độ lệch thị phần của hai nửa thread."""
    _, pick = np.unique(np.stack([v.author, v.root, k, v.t >= v.T]), axis=1, return_index=True)
    k, late = k[pick], (v.t >= v.T)[pick]
    at = np.searchsorted(ROOTS, v.root[pick])
    old = np.r_[(v.T - v.born) >= 28 * DAY, False]  # ô cuối: bài chưa khớp
    size, out = len(v.ids) + 1, []
    k = np.where(k < 0, size - 1, k)
    total = np.bincount(k, minlength=size)
    keep = old & (total >= 5)
    for split in range(SPLITS):
        side = SIDE[split][at]
        d = []
        for s in (0, 1):
            m = side == s
            F = np.bincount(k[m & late], minlength=size)
            A = np.bincount(k[m & ~late], minlength=size)
            d.append((F - F.sum() * (A + F) / max((A + F).sum(), 1))[keep] / total[keep] ** 0.5)
        out.append([(d[0] * d[1]).sum(), ((d[0] ** 2).sum() + (d[1] ** 2).sum()) / 2])
    return np.mean(out, axis=0)


x = pl.concat([features.at(views, T, f) for T in views.times])
print("# S5 — Kiểm chứng horizon (chỉ train)\n")
print(
    f"{len(times)} origin chung cho mọi h. Luật chọn (đặt sau khi đã thấy số nhãn và cột "
    "B, xem §13) ở `docs/05_design.md` §10; "
    "mọi h đếm bằng kho đóng băng tại T. "
    f"A: tương quan giữa hai nửa thread của mức thay đổi thị phần, {SPLITS} lần chia, 0 là nhiễu "
    "thuần; 'gần nghĩa' là đếm theo khoảng cách, nhiều bài hơn nhưng lẫn ý. "
    "KTC 95%, khối 4 tuần.\n"
)
print(
    "| h | Dương | Giai đoạn test | A: bài đã xác nhận | A: bài gần nghĩa "
    "| B: tương quan với lượng bài | AP nền / mức / logistic T | C: logistic − mức |"
)
print("|---|---|---|---|---|---|---|---|")
for h in H:
    rows, busy, A = [], [], {"narrative": [], "near": []}
    for T in times:
        v = views.full(T, h)
        A["narrative"].append(halves(v, v.k))
        A["near"].append(halves(v, v.near))
        late = v.t >= T
        k = v.k
        a, r = (labels.distinct(k[~late], w[~late], len(v.ids)) for w in (v.author, v.root))
        b, s = (labels.distinct(k[late], w[late], len(v.ids)) for w in (v.author, v.root))
        c = labels.candidates(a, r, rule)
        y = c & labels.prominent(b, s, rule["top"], rule["floors"][h])
        # Lượng bài mỗi ngày, tương lai so với 28 ngày trước.
        busy.append((y.sum(), np.log((late.sum() / h) / ((~late).sum() / 28))))
        rows.append(pl.DataFrame({"narrative": v.ids[c], "y": y[c]}).with_columns(T=pl.lit(T)))
    d = pl.concat(rows).join(x, on=["T", "narrative"]).sort("T", "narrative")
    cells = []
    for got in A.values():
        got = np.array(got)
        lo, hi = score.interval(
            lambda i, g=got: g[i, 0].sum() / g[i, 1].sum(), np.arange(len(got)), 4, 2000, 0
        )
        cells.append(f"{got[:, 0].sum() / got[:, 1].sum():.3f} ({lo:.3f} đến {hi:.3f})")
    busy = np.array(busy)
    rho = spearmanr(busy[:, 0], busy[:, 1]).statistic
    ends = score.interval(
        lambda i, b=busy: spearmanr(b[i, 0], b[i, 1]).statistic, np.arange(len(busy)), 4, 1000, 0
    )
    out = []
    # Cùng tuần chấm cho mọi h, đủ xa để h = 28 cũng có nhãn chín.
    for T in times[f["score_from"] :]:
        past, now = d.filter(pl.col("T") + h * DAY <= T), d.filter(pl.col("T") == T)
        m = models.logistic(0.1, 0).fit(past.select(features.TIME).to_numpy(), past["y"].to_numpy())
        out.append(
            now.select("T", "y", "n28").with_columns(
                s=pl.Series(m.predict_proba(now.select(features.TIME).to_numpy())[:, 1])
            )
        )
    g = pl.concat(out)
    y, s, m, w = (g[c].to_numpy() for c in ("y", "s", "n28", "T"))
    lo, hi = score.interval(
        lambda i, y=y, s=s, m=m: score.ap(y[i], s[i]) - score.ap(y[i], m[i]), w, 4, 2000, 0
    )
    c = f"{score.ap(y, s) - score.ap(y, m):.3f} ({lo:.3f} đến {hi:.3f})"
    print(
        f"| {h} | {int(busy[:, 0].sum())} | {350 // h} | {cells[0]} | {cells[1]} "
        f"| {rho:.2f} ({ends[0]:.2f} đến {ends[1]:.2f}) | {y.mean():.3f} / {score.ap(y, m):.3f} / "
        f"{score.ap(y, s):.3f} | {c} |"
    )

# Đối chứng: mọi bài đếm bằng đúng một kho, để tâm dịch chuyển không tạo thay đổi giả.
print("\n## Đối chứng: một kho duy nhất, hai cửa sổ 14 ngày cách nhau xa dần\n")
print(
    "Kho tại U, chỉ narrative sinh trước U − 28 ngày. Nếu A tăng theo khoảng cách ở đây thì thay "
    "đổi không phải do nối kho.\n"
)
print("| Khoảng cách giữa tâm hai cửa sổ | A: bài đã xác nhận | A: bài gần nghĩa |")
print("|---|---|---|")
for gap, first in ((14, -14), (21, -21), (28, -28)):
    A = {"k": [], "near": []}
    for U in times:
        v = views.full(U, 14)
        v = v.cut((v.t >= U) | ((v.t >= U + first * DAY) & (v.t < U + (first + 14) * DAY)))
        for name in A:
            A[name].append(halves(v, getattr(v, name)))
    cells = []
    for got in A.values():
        got = np.array(got)
        lo, hi = score.interval(
            lambda i, g=got: g[i, 0].sum() / g[i, 1].sum(), np.arange(len(got)), 4, 2000, 0
        )
        cells.append(f"{got[:, 0].sum() / got[:, 1].sum():.3f} ({lo:.3f} đến {hi:.3f})")
    print(f"| {gap} ngày | {cells[0]} | {cells[1]} |")
