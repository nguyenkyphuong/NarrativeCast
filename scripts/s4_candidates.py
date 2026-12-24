"""Số ứng viên và nhãn dương theo vài luật "nổi bật"/"ứng viên", chỉ trên train (tới 30/06/2025).

Để S5 chọn luật trước khi khóa; S4 không quyết. Không đụng validation hay test.
Dùng: uv run python scripts/s4_candidates.py > reports/tables/s4_candidates.md
"""

import polars as pl

from narrativecast.config import load_config
from narrativecast.narratives.registry import Registry
from narrativecast.narratives.space import DAY

cfg = load_config()
reg = Registry(cfg)
end = cfg["data"]["dev_end_epoch"]
BACK = 28 * DAY


def ranked(table: pl.DataFrame, past: dict, k: int) -> set:
    """Đúng thứ tự của Registry.prominent: lấy K hạng đầu rồi mới áp sàn tác giả và thread."""
    rows = [
        (-a, -past.get(i, 0), i, t)
        for i, a, t in table.select("narrative", "authors", "threads").iter_rows()
    ]
    return {i for a, _, i, t in sorted(rows)[:k] if -a >= 5 and t >= 3}


RULES = {
    "Hiện nay: top 10, ứng viên ≥5 tác giả": (lambda a: 10, 5),
    "Top 5, ứng viên ≥5 tác giả": (lambda a: 5, 5),
    "K(A) = min(10, ⌊A/4⌋), ứng viên ≥5": (lambda a: min(10, a // 4), 5),
    "Top 10, ứng viên gồm mầm ≥2 tác giả": (lambda a: 10, 2),
    "Top 5, ứng viên gồm mầm ≥2": (lambda a: 5, 2),
    "K(A), ứng viên gồm mầm ≥2": (lambda a: min(10, a // 4), 2),
}
H = (3, 7, 14)
got = {r: {h: [0, 0, 0, 0] for h in H} for r in RULES}  # origin, cặp, dương, origin có dương
for T in [t for t in reg.snapshots if t < end]:
    now = reg.strength(T, T - BACK, T)
    past = dict(now.select("narrative", "authors").iter_rows())
    size = sum(a >= 5 for a in past.values())
    ahead = {h: reg.strength(T, T, T + h * DAY) for h in H if T + h * DAY <= end}
    for name, (top, least) in RULES.items():
        k = top(size)
        out = ranked(now, past, k)
        cand = {i for i, a in past.items() if a >= least} - out
        if name.startswith("Hiện nay") and cand != set(reg.candidates(T)):
            raise ValueError("luật hiện nay không khớp Registry.candidates")
        for h, table in ahead.items():
            hit = len(cand & ranked(table, past, k))
            for j, v in enumerate((1, len(cand), hit, hit > 0)):
                got[name][h][j] += v
print("# S4 — Số ứng viên và nhãn dương theo từng luật (train, tới 30/06/2025)\n")
print(
    "Để S5 chọn trước khi khóa. Nổi bật luôn cần ≥5 tác giả và ≥3 thread trong khoảng đang xét. "
    "A trong K(A) là số narrative có ≥5 tác giả trong 28 ngày trước T "
    "(không phải số tác giả A_i).\n"
)
print(
    "| Luật | h | Origin | Ứng viên/origin | Cặp (i, T) | Dương | Tỉ lệ dương | Origin có dương |"
)
print("|---|---|---|---|---|---|---|---|")
for name, by in got.items():
    for h, (n, pairs, hits, days) in by.items():
        rate = hits / max(pairs, 1)
        print(f"| {name} | {h} | {n} | {pairs / n:.1f} | {pairs} | {hits} | {rate:.2f} | {days} |")
