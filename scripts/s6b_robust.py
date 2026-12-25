"""P1 trên test có phụ thuộc vài narrative không → reports/tables/s6b_robust.md

Mô tả, nghĩ ra sau khi mở test. Bản 2, h = 28, RPS hướng; không khớp lại gì.
"""

import numpy as np
from s6b_after import KEY, run, saved, scope

d = scope(saved("test", 28), "test", 28).sort(KEY)
by = {k[0]: v for k, v in d.group_by("model", maintain_order=True)}
P = {k: v.select("p0", "p1", "p2").to_numpy() for k, v in by.items()}
z = ~np.isnan(np.stack(list(P.values()))).any((0, 2))
a = by["đủ"]
label, who, week = a["label"].to_numpy(), a["narrative"].to_numpy()[z], a["T"].to_numpy()[z]
e = {k: run.rps(p, label)[z] for k, p in P.items()}
code = np.unique(who, return_inverse=True)[1]
size, rng = code.max() + 1, np.random.default_rng(0)
out = [
    "# S6b — Lợi ích trên test có dựa vào vài narrative không",
    "",
    f"h = 28, {z.sum()} hàng, {size} narrative.",
    "",
    "| Bản đủ so với | Giảm RPS | KTC bootstrap theo narrative | Narrative được lợi "
    "| Bỏ 5 lợi nhất | Nửa đầu / nửa sau 2026 |",
    "|---|---|---|---|---|---|",
]
for b in ("tỉ lệ nền", "trộn", "trộn + đặc trưng", "không ngữ nghĩa"):
    x, y = np.bincount(code, e["đủ"]), np.bincount(code, e[b])
    w = rng.multinomial(size, np.full(size, 1 / size), 4000)
    lo, hi = np.quantile(1 - w @ x / (w @ y), [0.025, 0.975])
    keep = np.argsort(y - x)[:-5]
    half = week < np.median(week)
    parts = [1 - e["đủ"][h].sum() / e[b][h].sum() for h in (half, ~half)]
    out.append(
        f"| {b} | {1 - x.sum() / y.sum():+.1%} | {lo:+.1%} đến {hi:+.1%} | {(x < y).mean():.0%} "
        f"| {1 - x[keep].sum() / y[keep].sum():+.1%} | {parts[0]:+.1%} / {parts[1]:+.1%} |"
    )
text = "\n".join(out) + "\n"
open("reports/tables/s6b_robust.md", "w").write(text)
print(text)
