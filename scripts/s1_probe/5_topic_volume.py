"""Vì sao chọn chủ đề "viết phần mềm": đếm bài nói về AI và năm chủ đề ứng viên (docs/01_problem.md §0).

Chỉ đếm bằng từ khóa trên lời của chính tác giả, không đọc nội dung. Dùng: uv run python <file này>
"""

import polars as pl

from narrativecast.config import load_config
from narrativecast.data.candidates import AI, CODE, EDGE, month_epoch

TOPICS = {
    "viết phần mềm": CODE,
    "việc làm": r"jobs?|employment|unemployed|layoffs?|laid off|careers?|hiring|workforce|salar(?:y|ies)",
    "bản quyền": r"copyright(?:ed|s)?|fair use|licens(?:e|es|ing)|infring[a-z]*|plagiari[a-z]*",
    "giáo dục": r"students?|teachers?|schools?|homework|education|universit(?:y|ies)|classrooms?|essays?",
    "năng lượng": r"energy|electricity|power (?:plants?|grid|consumption)|data ?cent(?:er|re)s?|emissions",
}
MONTHS = {"2024-06": "2024-07", "2025-06": "2025-07", "2026-07": "2026-08"}
clean = pl.scan_parquet(load_config()["paths"]["interim"] / "clean" / "*.parquet")
own = pl.concat_str("title", "text", separator="\n")
rows = {}
for month, after in MONTHS.items():
    inside = pl.col("t").is_between(month_epoch(month), month_epoch(after), closed="left")
    part = clean.filter(inside).filter(own.str.contains(AI)).select(own=own).collect()
    for name, words in TOPICS.items():
        pattern = words if name == "viết phần mềm" else rf"(?i){EDGE}(?:{words}){EDGE}"
        rows.setdefault(name, []).append(int(part["own"].str.contains(pattern).sum()))
for name, counts in rows.items():
    print(f"| {name} | " + " | ".join(f"{c:,}".replace(",", ".") for c in counts) + " |")
