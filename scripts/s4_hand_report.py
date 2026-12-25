"""So người chấm với các mô hình trên 100 mục rút từ mẫu nghiệm thu lần 2.

Dùng: uv run python scripts/s4_hand_report.py > reports/tables/s4_human.md
"""

import json

import polars as pl

from narrativecast.config import load_config
from narrativecast.narratives.gate import votes
from narrativecast.narratives.judge import cluster_ci
from narrativecast.narratives.space import folder, kappa

out = folder(load_config()) / "accept2_match"
human = pl.read_csv(out / "human.csv", has_header=False, new_columns=["i", "human"])
sample = pl.read_parquet(out / "sample.parquet").with_columns(pl.col("i").cast(pl.Int64))
judged, _ = votes(out)
table = human.join(sample, on="i").join(judged.rename({"label": "majority"}), on="i").sort("i")
if len(table) != len(human) or human["i"].n_unique() != len(human):
    raise ValueError("phiếu người không khớp mẫu")


def share(column: str) -> str:
    hit = (table[column].fill_null("?") == "S").to_numpy().astype(float)
    return "{:.2f} | {:.2f}–{:.2f}".format(*cluster_ci(hit, table["narrative"].to_numpy()))


print(f"""# S4 — Người chấm so với mô hình ({len(table)} mục)

Một người (tác giả đồ án) chấm trên bản dịch máy kèm bản gốc, không thấy nhãn của mô hình. Mẫu rút
ngẫu nhiên từ 400 mục nghiệm thu lần 2 (chỉ train). Phiếu gốc giữ nguyên, không sửa sau khi so.

| Bên chấm | Bài khớp đúng mệnh đề | KTC 95% (theo narrative) |
|---|---|---|
| Người | {share("human")} |
| Đa số mô hình | {share("majority")} |
| Codex | {share("codex")} |
| Claude | {share("claude")} |

| Cặp | Trùng nhau | κ |
|---|---|---|""")
for a, b in [("human", "majority"), ("human", "codex"), ("human", "claude"), ("codex", "claude")]:
    both = table.drop_nulls([a, b])
    same = (both[a] == both[b]).mean()
    print(f"| {a}–{b} | {same:.2f} | {kappa(both[a], both[b]):.2f} |")
cross = table.group_by("human", "majority").len().sort("len", descending=True)
print(
    "\nBảng chéo người / đa số mô hình: " + "; ".join(f"{a}/{b}: {n}" for a, b, n in cross.rows())
)
rows = {
    r["i"]: r
    for f in out.glob("batch_*.jsonl")
    for r in map(json.loads, f.read_text().splitlines())
}
print("\n| Mục lệch | Người | Codex | Claude | Đa số | Mệnh đề |\n|---|---|---|---|---|---|")
for r in table.filter(pl.col("human") != pl.col("majority")).iter_rows(named=True):
    marks = " | ".join(str(r[c]) for c in ("human", "codex", "claude", "majority"))
    print(f"| {r['i']} | {marks} | {rows[r['i']]['claim']} |")
