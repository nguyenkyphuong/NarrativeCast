"""Vòng lọc rộng: chọn bài có dấu vết của cả "AI" lẫn "viết phần mềm".

Dấu vết được tìm trong lời của chính tác giả, đoạn được trích, bài cha và tiêu đề bài gốc. Tất cả
đều có trước khi bài được đăng; không bao giờ dùng phản hồi đăng sau. Danh sách gốc chỉ gồm
từ tổng quát và tên đã tồn tại trước 01/2023, để không chọn mẫu theo hiểu biết về sau.

Cộng đồng dần gọi thẳng tên công cụ mới thay vì nói "AI". Vì vậy nhóm từ "AI" được mở rộng tự động
mỗi tháng: một từ được thêm khi trong ba tháng TRƯỚC ĐÓ nó đủ phổ biến và thường đi cùng từ gốc.
Không ai chọn tay các từ này.
"""

from __future__ import annotations

import json
import re
from datetime import UTC, datetime

import polars as pl

from narrativecast.config import load_config
from narrativecast.data.download import months

# Ranh giới từ kiểu ASCII: nhanh hơn khoảng mười lần mà kết quả gần như không đổi.
EDGE = r"(?-u:\b)"
AI = (
    rf"(?i){EDGE}(?:ai|a\.i|artificial intelligence|llms?|language models?|"
    rf"gpt(?:-?[0-9][a-z0-9_]*)?|chat-?gpt|copilot|codex|generative|chat-?bots?){EDGE}"
)
CODE = (
    rf"(?i){EDGE}(?:cod(?:e|es|ed|er|ers|ing|ebases?)|program(?:s|mers?|ming)|developers?|devs?|"
    r"software|engineers?|engineering|refactor[a-z0-9_]*|pull requests?|prs?|ides?|bugs?|"
    r"debug[a-z0-9_]*|unit tests?|scripts?|open source|maintainers?|repos?(?:itory|itories)?|"
    rf"compilers?|boilerplate|github){EDGE}"
)
# Từ kỹ thuật phổ thông, đều có trước 2023. Thêm sau khi đo thấy khoảng 14,5% bài đúng chủ đề bị
# loại ở vòng này vì chỉ nhắc tên công cụ hay ngôn ngữ (reports/tables/s2_outside_v1.md).
TECH = (
    rf"(?i){EDGE}(?:sql|regex(?:es|p)?|regular expressions?|apis?|sdks?|cli|command[- ]?line|bash|"
    r"shell|terminal|librar(?:y|ies)|frameworks?|front-?end|back-?end|full-?stack|python|"
    r"javascript|typescript|java|golang|rust|php|ruby|kotlin|haskell|perl|react|django|rails|"
    r"html|css|node(?:\.?js)?|numpy|pandas|git|commits?|diffs?|patch(?:es)?|stack ?overflow|"
    r"vs ?code|vim|neovim|emacs|jetbrains|intellij|xcode|syntax|algorithms?|functions?|snippets?|"
    r"test suites?|tests|tech(?:nical)? debt|legacy|deploy(?:ment|ing|ed)?|docker|kubernetes|"
    rf"devops|web ?apps?|websites?|apps?|cto|swes?|leetcode|hackathons?){EDGE}"
)
# Hacker News khóa bình luận sau khoảng hai tuần, nên bài cha và bài gốc luôn nằm trong dải id này.
ID_LOOKBACK = 450_000


TOKEN = r"[a-z][a-z0-9\-]{2,24}"


def token_counts(own: pl.Series) -> pl.DataFrame:
    """Với mỗi từ: số bài chứa nó (n) và số bài trong đó có từ gốc nhóm "AI" (n_ai)."""
    parts = []
    for start in range(0, len(own), 50_000):  # chia nhỏ để không tràn bộ nhớ
        df = pl.DataFrame({"own": own[start : start + 50_000]})
        parts.append(
            df.select(
                ai=pl.col("own").str.contains(AI),
                w=pl.col("own").str.to_lowercase().str.extract_all(TOKEN).list.unique(),
            )
            .explode("w")
            .group_by("w")
            .agg(n=pl.len(), n_ai=pl.col("ai").sum())
        )
    return pl.concat(parts).group_by("w").sum().filter(pl.col("n") >= 5)


def expand_vocabulary(past: list[pl.DataFrame], min_docs: int, min_share: float) -> list[str]:
    """Từ mới của nhóm "AI", tính từ thống kê của các tháng đã qua."""
    if not past:
        return []
    total = pl.concat(past).group_by("w").agg(pl.col("n").sum(), pl.col("n_ai").sum())
    keep = (pl.col("n") >= min_docs) & (pl.col("n_ai") / pl.col("n") >= min_share)
    words = total.filter(keep & ~pl.col("w").str.contains(AI))["w"]
    return sorted(words.to_list())


def ai_pattern(words: list[str]) -> str:
    return AI if not words else f"{AI}|{EDGE}(?:{'|'.join(map(re.escape, words))}){EDGE}"


def with_context(df: pl.DataFrame, context: pl.DataFrame) -> pl.DataFrame:
    """Gắn ngữ cảnh có trước: bài cha và tiêu đề gốc.

    `context` có các cột id, title, text và phải chứa bài cha, bài gốc của `df`.
    """
    own = pl.concat_str("title", "text", separator="\n").str.strip_chars()
    parents = context.select(parent="id", parent_text=own)
    roots = context.filter(pl.col("title") != "").select(root="id", root_title="title")
    return (
        df.with_columns(own=own)
        .join(parents, on="parent", how="left")
        .join(roots, on="root", how="left")
        .with_columns(pl.col("parent_text", "root_title").fill_null(""))
    )


EVIDENCE = pl.concat_str("own", "quote", "parent_text", "root_title", separator="\n")


def select_candidates(df: pl.DataFrame, context: pl.DataFrame, ai: str = AI) -> pl.DataFrame:
    """Gắn ngữ cảnh rồi giữ bài có đủ hai nhóm dấu vết (AI và lập trình hoặc kỹ thuật)."""
    technical = EVIDENCE.str.contains(CODE) | EVIDENCE.str.contains(TECH)
    keep = EVIDENCE.str.contains(ai) & technical
    return with_context(df, context).filter(keep).drop("title", "text").sort("id")


def month_epoch(month: str) -> int:
    return int(datetime.strptime(month, "%Y-%m").replace(tzinfo=UTC).timestamp())


def run() -> None:
    cfg = load_config()
    interim, params = cfg["paths"]["interim"], cfg["topic"]["vocabulary"]
    out = interim / "candidates"
    out.mkdir(parents=True, exist_ok=True)
    everything = pl.scan_parquet(interim / "clean" / "*.parquet")
    lo, hi = cfg["data"]["start_epoch"], cfg["data"]["end_epoch"]
    last = datetime.fromtimestamp(hi - 1, UTC).strftime("%Y-%m")
    names = months(cfg["data"]["first_month"], last)
    past: list[pl.DataFrame] = []
    vocabulary = {}
    for name, following in zip(names, [*names[1:], None], strict=True):
        end = min(month_epoch(following), hi) if following else hi
        df = everything.filter(
            pl.col("t").is_between(month_epoch(name), end, closed="left")
        ).collect()
        if df.is_empty():
            continue
        words = expand_vocabulary(past, params["min_docs"], params["min_share"])
        if month_epoch(name) >= lo:
            vocabulary[name] = words
            refs = pl.concat([df["parent"], df["root"]]).unique()
            context = (
                everything.filter(
                    pl.col("id").is_between(df["id"].min() - ID_LOOKBACK, df["id"].max())
                    & pl.col("id").is_in(refs.implode())
                )
                .select("id", "title", "text")
                .collect()
            )
            cand = select_candidates(df, context, ai_pattern(words))
            cand.write_parquet(out / f"{name}.tmp")
            (out / f"{name}.tmp").replace(out / f"{name}.parquet")
            print(name, len(df), len(cand), "từ thêm:", len(words), flush=True)
        own = df.select(pl.concat_str("title", "text", separator="\n")).to_series()
        past = [*past, token_counts(own)][-params["months"] :]
    (interim / "vocabulary.json").write_text(json.dumps(vocabulary, ensure_ascii=False))


if __name__ == "__main__":
    run()
