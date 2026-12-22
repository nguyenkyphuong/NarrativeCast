"""Cắt bài đăng thành đơn vị văn bản để nhúng.

Bốn cách cắt được so sánh ở S3:
- comment: cả bài;
- passage: đoạn gồm các câu liền nhau, khoảng 60 từ;
- sentence: từng câu;
- opinion: câu có thể chứa ý kiến về chủ đề (câu trần thuật có từ về AI hoặc lập trình).

Mỗi đơn vị chỉ phụ thuộc vào chính bài đó và bảng từ của tháng đăng (học từ các tháng trước).
"""

from __future__ import annotations

import hashlib
import json
import re
from concurrent.futures import ProcessPoolExecutor
from datetime import UTC, datetime
from pathlib import Path

import polars as pl

from narrativecast.config import load_config
from narrativecast.data.candidates import CODE, ai_pattern

KINDS = ["comment", "passage", "sentence", "opinion"]
# Dấu chấm sau các từ này không kết thúc câu.
ABBREVIATION = re.compile(r"(?:\b(?:e\.g|i\.e|etc|vs|mr|mrs|dr|prof|approx|cf|fig|al|st)\.)$", re.I)
BOUNDARY = re.compile(r"(?<=[.!?])[\"')\]]*\s+(?=[\"'(\[]*[A-Z0-9])")
MIN_WORDS = 5
PASSAGE_WORDS = 60


def split_sentences(text: str, min_words: int = MIN_WORDS) -> list[str]:
    """Tách câu theo dòng rồi theo dấu câu; mảnh quá ngắn được nhập vào câu trước."""
    out: list[str] = []
    for line in text.split("\n"):
        line = " ".join(line.split())
        if not line:
            continue
        pieces, start = [], 0
        for m in BOUNDARY.finditer(line):
            if ABBREVIATION.search(line[: m.start()]):
                continue
            pieces.append(line[start : m.end()].strip())
            start = m.end()
        pieces.append(line[start:].strip())
        for piece in pieces:
            if out and len(piece.split()) < min_words:
                out[-1] = f"{out[-1]} {piece}"
            elif piece:
                out.append(piece)
    if len(out) > 1 and len(out[0].split()) < min_words:
        out[1] = f"{out[0]} {out[1]}"
        out.pop(0)
    return out


def group_passages(sentences: list[str], words: int = PASSAGE_WORDS) -> list[str]:
    """Gộp các câu liền nhau thành đoạn không chồng lấn, dừng khi đạt `words` từ."""
    out, buffer, n = [], [], 0
    for s in sentences:
        buffer.append(s)
        n += len(s.split())
        if n >= words:
            out.append(" ".join(buffer))
            buffer, n = [], 0
    if buffer:
        out.append(" ".join(buffer))
    return out


def opinion_sentences(sentences: list[str], anchor: re.Pattern) -> list[str]:
    """Câu trần thuật có nhắc tới chủ đề. Nếu bài không có câu nào như vậy thì giữ mọi câu."""
    keep = [s for s in sentences if not s.rstrip("\"')]").endswith("?") and anchor.search(s)]
    return keep or sentences


def make_units(text: str, anchor: re.Pattern) -> dict[str, list[str]]:
    sentences = split_sentences(text)
    return {
        "comment": [" ".join(text.split())],
        "passage": group_passages(sentences),
        "sentence": sentences,
        "opinion": opinion_sentences(sentences, anchor),
    }


def anchor_pattern(words: list[str]) -> re.Pattern:
    """Biểu thức nhận từ về AI (gồm từ mở rộng của tháng đó) hoặc về lập trình."""
    return re.compile(f"{python_regex(ai_pattern(words))}|{python_regex(CODE)}", re.I)


def python_regex(pattern: str) -> str:
    """Đổi cú pháp regex của polars (Rust) sang cú pháp của Python."""
    return pattern.replace("(?i)", "").replace(r"(?-u:\b)", r"\b")


def text_hash(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def build_units(posts: pl.DataFrame, vocabulary: dict[str, list[str]]) -> pl.DataFrame:
    """Bảng dài: post_id, month, kind, k (thứ tự trong bài), text, hash."""
    patterns = {m: anchor_pattern(w) for m, w in vocabulary.items()}
    rows = []
    for post_id, t, text in posts.select("id", "t", "text").iter_rows():
        month = datetime.fromtimestamp(t, UTC).strftime("%Y-%m")
        for kind, units in make_units(text, patterns[month]).items():
            rows += [(post_id, month, kind, k, u, text_hash(u)) for k, u in enumerate(units)]
    schema = {
        "post_id": pl.Int64,
        "month": pl.String,
        "kind": pl.String,
        "k": pl.Int32,
        "text": pl.String,
        "hash": pl.String,
    }
    return pl.DataFrame(rows, schema=schema, orient="row")


def run() -> None:
    cfg = load_config()
    vocabulary = json.loads((cfg["paths"]["interim"] / "vocabulary.json").read_text())
    posts = pl.read_parquet(cfg["paths"]["processed"] / "topic.parquet")
    chunks = [posts[i : i + 10_000] for i in range(0, len(posts), 10_000)]
    with ProcessPoolExecutor(max_workers=6) as pool:  # map giữ nguyên thứ tự các phần
        units = pl.concat(pool.map(build_units, chunks, [vocabulary] * len(chunks)))
    out = Path(cfg["paths"]["processed"]) / "units"
    out.mkdir(parents=True, exist_ok=True)
    for (kind,), part in units.partition_by("kind", as_dict=True).items():
        part.write_parquet(out / f"{kind}.parquet")
        n = part["text"].str.split(" ").list.len()
        per_post = len(part) / part["post_id"].n_unique()
        print(f"{kind}: {len(part)} đơn vị, {per_post:.2f}/bài, trung vị {n.median():.0f} từ")


if __name__ == "__main__":
    run()
