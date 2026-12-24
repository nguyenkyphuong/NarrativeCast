"""Bước nhảy của bộ lọc ngày 01/07/2025 (+13% số bài) có tạo "tăng trưởng" giả cho narrative không.

So thị phần tác giả của từng narrative 14 ngày trước và sau mốc, với các mốc khác trước đó.
Chỉ in số tổng; dùng tới 13/07/2025 (validation, tính bằng mã). Không đụng test.
"""

import numpy as np

from narrativecast.config import load_config
from narrativecast.narratives.registry import Registry
from narrativecast.narratives.space import DAY, epoch

reg = Registry(load_config(), after_dev=True)
print(
    "| Mốc | Tổng tác giả trước → sau | Narrative | Trung vị (|Δ log thị phần|) | Tương quan hạng |"
)
print("|---|---|---|---|---|")
for day in ("2025-03-10", "2025-04-07", "2025-05-05", "2025-06-02", "2025-06-30"):
    T = epoch(day)
    a, b = (
        dict(reg.strength(T, x, y).select("narrative", "authors").iter_rows())
        for x, y in ((T - 14 * DAY, T), (T, T + 14 * DAY))
    )
    keep = [i for i in sorted(a) if a[i] >= 3]
    x = np.array([a[i] for i in keep]) / sum(a.values())
    y = np.array([b.get(i, 0) + 0.5 for i in keep]) / sum(b.values())
    rank = [np.argsort(np.argsort(v)) for v in (x, y)]
    shift = np.median(np.abs(np.log(y / x)))
    rho = np.corrcoef(rank)[0, 1]
    print(
        f"| {day} | {sum(a.values())} → {sum(b.values())} | {len(keep)} | {shift:.2f} | {rho:.2f} |"
    )
