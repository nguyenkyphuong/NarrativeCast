"""Vòng lọc rộng: chọn bài có dấu vết của cả "AI" lẫn "viết phần mềm".

Dấu vết được tìm trong lời của chính tác giả, đoạn được trích, bài cha và tiêu đề bài gốc. Tất cả
đều có trước khi bài được đăng; không bao giờ dùng phản hồi đăng sau. Danh sách chỉ gồm từ tổng quát
và tên đã tồn tại trước 01/2023, để không chọn mẫu theo hiểu biết về sau.
"""

from __future__ import annotations

from pathlib import Path

import polars as pl

from narrativecast.config import load_config

AI = (
    r"(?i)\b(?:ai|a\.i|artificial intelligence|llms?|language models?|gpt(?:-?\d\w*)?|chat-?gpt|"
    r"copilot|codex|generative|chat-?bots?)\b"
)
CODE = (
    r"(?i)\b(?:cod(?:e|es|ed|er|ers|ing|ebases?)|program(?:s|mers?|ming)|developers?|devs?|software|"
    r"engineers?|engineering|refactor\w*|pull requests?|prs?|ides?|bugs?|debug\w*|unit tests?|"
    r"scripts?|open source|maintainers?|repos?(?:itory|itories)?|compilers?|boilerplate|github)\b"
)
# Hacker News khóa bình luận sau khoảng hai tuần, nên bài cha và bài gốc luôn nằm trong dải id này.
ID_LOOKBACK = 450_000


def select_candidates(df: pl.DataFrame, context: pl.DataFrame) -> pl.DataFrame:
    """Gắn ngữ cảnh có trước (bài cha, tiêu đề gốc) rồi giữ bài có đủ hai nhóm dấu vết.

    `context` có các cột id, title, text và phải chứa bài cha, bài gốc của `df`.
    """
    own = pl.concat_str("title", "text", separator="\n").str.strip_chars()
    parents = context.select(parent="id", parent_text=own)
    roots = context.filter(pl.col("title") != "").select(root="id", root_title="title")
    df = (
        df.with_columns(own=own)
        .join(parents, on="parent", how="left")
        .join(roots, on="root", how="left")
        .with_columns(pl.col("parent_text", "root_title").fill_null(""))
    )
    evidence = pl.concat_str("own", "quote", "parent_text", "root_title", separator="\n")
    keep = evidence.str.contains(AI) & evidence.str.contains(CODE)
    return df.filter(keep).drop("title", "text").sort("id")


def run() -> None:
    cfg = load_config()
    clean = Path(cfg["paths"]["interim"]) / "clean"
    out = Path(cfg["paths"]["interim"]) / "candidates"
    out.mkdir(parents=True, exist_ok=True)
    everything = pl.scan_parquet(clean / "*.parquet")
    lo, hi = cfg["data"]["start_epoch"], cfg["data"]["end_epoch"]
    groups = {f.stem: f for f in sorted(clean.glob("20*.parquet"))}
    groups |= {"gap": clean / "gap-*.parquet", "live": clean / "live-*.parquet"}
    for name, path in groups.items():
        if not list(clean.glob(Path(path).name)):
            continue
        df = pl.read_parquet(path).filter(pl.col("t").is_between(lo, hi, closed="left"))
        if df.is_empty():
            continue
        refs = pl.concat([df["parent"], df["root"]]).unique()
        context = (
            everything.filter(
                pl.col("id").is_between(df["id"].min() - ID_LOOKBACK, df["id"].max())
                & pl.col("id").is_in(refs.implode())
            )
            .select("id", "title", "text")
            .collect()
        )
        cand = select_candidates(df, context)
        cand.write_parquet(out / f"{name}.parquet")
        print(name, len(df), len(cand), flush=True)


if __name__ == "__main__":
    run()
