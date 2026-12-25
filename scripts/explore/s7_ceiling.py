"""Trần của bài toán hướng (thăm dò, train và validation).

Giả sử một nhà tiên tri biết đúng cường độ kỳ vọng của từng narrative trong [T, T+h). Số tác giả đếm được vẫn là
Poisson quanh cường độ đó, nên nhãn "thị phần tăng" vẫn có phần may rủi. Cường độ thật không quan sát được; ở đây
lấy ước lượng co rút Gamma từ chính số đếm tương lai (biết trước kết cục). Mô phỏng lại số đếm rồi đo tiên tri đó.
"""

import numpy as np
import polars as pl

from narrativecast.config import load_config
from narrativecast.forecast import intensity, labels, panel, score
from narrativecast.narratives.space import DAY

cfg, K = load_config(), ["T", "narrative"]
end, dev = panel.limit_of(cfg, "val"), cfg["data"]["dev_end_epoch"]
views, rng = labels.Views(*panel.load(cfg, "val")), np.random.default_rng(0)
x = pl.concat(
    [
        intensity.everyone(views, T, cfg["forecast"]).select(*K, "n28")
        for T in views.times
        if T < end
    ]
)
lam = pl.read_parquet("data/interim/s6b/intensity_val.parquet").filter(pl.col("model") == "C336")
for h in (28, 14, 7):
    y = pl.concat(
        [intensity.outcomes(views, T, h) for T in labels.origins_with_labels(views.times, h, end)]
    )
    d = x.join(y, on=K).join(lam.filter(pl.col("h") == h).select(*K, "m"), on=K).sort(K)
    w, n, c, m = (d[k].to_numpy().astype(float) for k in ("T", "n28", "count", "m"))
    # Phương sai quá mức quanh dự báo: E[(c-m)^2] = m + m^2/k
    k = (m**2).sum() / max(((c - m) ** 2 - m).sum(), 1e-9)
    # Cường độ thật rút từ hậu nghiệm Gamma khi đã biết kết cục; mỗi lần mô phỏng rút một lần.
    share = lambda v: v / np.bincount(code, v)[code]  # noqa: E731
    code = np.unique(w, return_inverse=True)[1]
    big = n >= 3
    for part, z in {"train": (w + h * DAY <= dev) & big, "val": (w >= dev) & big}.items():
        print(f"h={h} {part}: k={k:.2f}, số tác giả giữa {np.median(n[z]):.0f}")
        for times in (1, 1.5, 2, 4):  # nếu đếm được gấp từng này số tác giả, hiện tại và tương lai
            aucs, hits = [], []
            for _ in range(200):
                truth = rng.gamma(c + k, 1 / (1 + k / m))
                # Mức hiện tại cũng nhiễu đếm: khi đếm nhiều hơn, phần nhiễu này nhỏ đi.
                level = n if times == 1 else rng.poisson(rng.gamma(n + 0.5, 1.0) * (times - 1)) + n
                now = share(np.maximum(level, 0.5))
                up = share(rng.poisson(truth * times).astype(float)) > now
                r = np.log(share(truth)) - np.log(now)
                aucs.append(score.auc(up[z].astype(int), r[z]))
                hits.append(((r > 0) == up)[z].mean())
            print(
                f"   đếm gấp {times}: trần AUC {np.mean(aucs):.3f}, trần đúng hướng {np.mean(hits):.3f}"
            )
