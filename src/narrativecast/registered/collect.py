"""Bài đăng sau kho đã khóa, xử lý đúng như S2 nhưng để riêng ở data/registered/.

Chỉ đọc kho cũ, không ghi vào đó. Dùng lại nguyên hàm của `narrativecast.data`.

python -m narrativecast.registered.collect candidates <ngày cuối, không gồm>
python -m narrativecast.registered.collect job <thư mục ra>     # gói huấn luyện và chấm chủ đề
python -m narrativecast.registered.collect topic <raw.parquet> <calibration.json>
python -m narrativecast.registered.collect more                 # đợt sau: chấm bằng trọng số đã lưu
"""

from __future__ import annotations

import json
import shutil
import sys
from datetime import UTC, datetime
from pathlib import Path

import polars as pl

from narrativecast.config import ROOT, load_config
from narrativecast.data import candidates as cd
from narrativecast.data import topic as tp
from narrativecast.data.clean import clean_text, split_quotes, thread_links
from narrativecast.data.dataset import COLUMNS, drop_repeats
from narrativecast.data.topic_remote import renumber
from narrativecast.narratives.space import epoch

HOME = ROOT / "data/registered"
CHECK = 4000  # bài 01–20/12 đã có điểm khóa, chấm lại để đo độ lệch của lần huấn luyện này


def month_of(t: int) -> str:
    return datetime.fromtimestamp(t, UTC).strftime("%Y-%m")


def cleaned(raw: list[Path], links: pl.DataFrame) -> pl.DataFrame:
    df = pl.concat([pl.read_parquet(f) for f in raw]).filter(pl.col("author").is_not_null())
    df = df.with_columns(clean_text("text"), clean_text("title"))
    df = split_quotes(df).drop("url", "t", "parent").join(links, on="id", how="left")
    return df.filter((pl.col("text") != "") | (pl.col("title") != ""))


def words_of(cfg: dict, month: str, every: pl.LazyFrame) -> list[str]:
    """Từ mở rộng của tháng: lấy bản đã khóa nếu có, không thì học từ ba tháng trước đó."""
    known = json.loads((cfg["paths"]["interim"] / "vocabulary.json").read_text())
    if month in known:
        return known[month]
    p, past = cfg["topic"]["vocabulary"], []
    names = cd.months(cfg["data"]["first_month"], month)[-p["months"] - 1 :]
    for a, b in zip(names[:-1], names[1:], strict=True):
        inside = pl.col("t").is_between(cd.month_epoch(a), cd.month_epoch(b), closed="left")
        own = every.filter(inside).select(pl.concat_str("title", "text", separator="\n"))
        past.append(cd.token_counts(own.collect().to_series()))
    return cd.expand_vocabulary(past, p["min_docs"], p["min_share"])


def run_candidates(day: str) -> None:
    cfg, end = load_config(), epoch(day)
    start = cfg["data"]["end_epoch"]
    fresh = sorted((HOME / "raw").glob("*.parquet"))
    files = [*sorted(cfg["paths"]["raw"].glob("*.parquet")), *fresh]
    links = pl.concat([pl.read_parquet(f, columns=["id", "parent", "t"]) for f in files])
    raw_end = pl.concat([pl.read_parquet(f, columns=["t"]) for f in fresh])["t"].max()
    if raw_end < end:
        raise SystemExit("chưa tải đủ tới ngày cuối")
    new = cleaned(fresh, thread_links(links))
    old = pl.scan_parquet(cfg["paths"]["interim"] / "clean" / "*.parquet")
    every = pl.concat([old.select(new.columns), new.lazy()])
    new = new.filter(pl.col("t").is_between(start, end, closed="left"))
    parts, vocabulary = [], {}
    for month in sorted({month_of(t) for t in new["t"].to_list()}):
        df = new.filter(pl.col("t").map_elements(month_of, return_dtype=pl.String) == month)
        refs = pl.concat([df["parent"], df["root"]]).unique()
        near = pl.col("id").is_between(df["id"].min() - cd.ID_LOOKBACK, df["id"].max())
        context = every.filter(near & pl.col("id").is_in(refs.implode()))
        vocabulary[month] = words_of(cfg, month, every)
        pattern = cd.ai_pattern(vocabulary[month])
        parts.append(
            cd.select_candidates(df, context.select("id", "title", "text").collect(), pattern)
        )
    got = pl.concat(parts)
    got.write_parquet(HOME / "candidates.parquet")
    (HOME / "vocabulary.json").write_text(json.dumps(vocabulary, ensure_ascii=False))
    days = (end - start) / 86_400
    print(f"bài mới {len(new)}, ứng viên {len(got)} ({len(got) / days:.0f}/ngày), tới {day}")


def run_job(out: Path) -> None:
    """Gói cho GPU: nhãn học kèm văn bản, bài mới, bài đối chứng. Id và thread thành số thứ tự."""
    cfg = load_config()
    path = ROOT / cfg["topic"]["labels"]
    cols = ["id", "t", "root", "own", "parent_text", "root_title"]
    train = tp.load_training(cfg).select(cols)
    new = pl.read_parquet(HOME / "candidates.parquet", columns=cols)
    old = pl.read_parquet(cfg["paths"]["interim"] / "candidates/2026-12.parquet", columns=cols)
    ids = pl.concat([train, new, old]).select("id").unique().sort("id")
    ids = ids.with_columns(n=pl.int_range(pl.len(), dtype=pl.Int64))
    roots = pl.concat([train, new, old]).select("root").unique().sort("root")
    roots = roots.with_columns(n=pl.int_range(pl.len(), dtype=pl.Int64) * 4 + pl.col("root") % 4)
    (out / "data/interim/candidates").mkdir(parents=True)
    (out / "configs").mkdir()
    renumber(train, ids, roots).write_parquet(out / "data/interim/candidates/train.parquet")
    check = old.sample(CHECK, seed=cfg["seed"])
    todo = pl.concat([new, check]).sort("id")
    renumber(todo, ids, roots).write_parquet(out / "todo.parquet")
    renumber(pl.read_csv(path), ids).write_csv(out / cfg["topic"]["labels"])
    shutil.copy(ROOT / "configs/default.yaml", out / "configs")
    ids.join(todo.select("id"), on="id", how="semi").write_parquet(HOME / "job_ids.parquet")
    print(f"học {len(train)}, chấm {len(new)} bài mới và {len(check)} bài đối chứng")


def run_more() -> None:
    """Chấm chủ đề cho ứng viên tải thêm bằng trọng số ĐÃ LƯU; bài đã chấm giữ nguyên điểm."""
    cfg = load_config()
    model, period = HOME / "topic_out/model", cfg["topic"]["periods"][-1]
    done = pl.read_parquet(HOME / "topic_raw.parquet")
    new = pl.read_parquet(HOME / "candidates.parquet").join(done, on="id", how="anti")
    where = HOME / "topic_model" / period
    where.parent.mkdir(exist_ok=True)
    if not where.exists():
        where.symlink_to(model, target_is_directory=True)
    cfg["paths"]["interim"] = HOME
    scorer = tp.Scorer(cfg)
    for name in tp.members(cfg["topic"]):
        new = new.with_columns(pl.Series(name, scorer.raw(new, period, name), dtype=pl.Float64))
        print("đã chấm", name, len(new), flush=True)
    pl.concat([done, new.select(done.columns)]).write_parquet(HOME / "topic_raw.parquet")


def run_first(raw: str) -> None:
    """Điểm thô của lượt học lại (số thứ tự) → id thật, lưu một lần rồi không chấm lại."""
    got = pl.read_parquet(raw).rename({"id": "n"})
    ids = pl.read_parquet(HOME / "job_ids.parquet")
    names = tp.members(load_config()["topic"])
    got = got.join(ids, on="n").select("id", *(pl.col(n).cast(pl.Float64) for n in names))
    got.write_parquet(HOME / "topic_raw.parquet")


def run_topic(calibration: str) -> None:
    """Điểm thô → bài đúng chủ đề, bỏ bản lặp so với cả kho cũ."""
    cfg = load_config()
    info = json.loads(Path(calibration).read_text())
    period = cfg["topic"]["periods"][-1]
    names = tp.members(cfg["topic"])
    got = pl.read_parquet(HOME / "topic_raw.parquet")
    score = tp.apply_stack(got.select(names).to_numpy(), info[period])
    got = got.with_columns(score=pl.Series(score), keep=pl.Series(score >= info[period]["limit"]))
    locked = pl.read_parquet(cfg["paths"]["interim"] / "topic_scores/2026-12.parquet")
    both = got.join(locked, on="id")
    old, now = both["kept"], both["keep"]
    print(f"đối chứng {len(both)} bài: khóa giữ {old.sum()}, lần này {now.sum()}, "
          f"trùng quyết định {(old == now).mean():.1%}, tương quan điểm "
          f"{both.select(pl.corr('score', 'topic_score')).item():.4f}")  # fmt: skip
    if (old == now).mean() < 0.95:
        print("CẢNH BÁO: dưới 95%, theo luật phải báo thêm bản chỉ dùng 21 ngày đã khóa")
    cand = pl.read_parquet(HOME / "candidates.parquet")
    if cand.join(got, on="id", how="anti").height:
        raise ValueError("có bài mới chưa được chấm")
    new = cand.join(got.filter("keep").select("id"), on="id", how="semi")
    new = new.drop("parent_text").unique("id").rename({"own": "text"}).select(COLUMNS)
    past = pl.read_parquet(cfg["paths"]["processed"] / "topic.parquet")
    df = drop_repeats(pl.concat([past, new])).filter(pl.col("t") >= cfg["data"]["end_epoch"])
    df.write_parquet(HOME / "topic.parquet")
    print(f"ứng viên {len(cand)}, đúng chủ đề {len(new)}, sau khi bỏ bản lặp {len(df)}")


if __name__ == "__main__":
    step, *rest = sys.argv[1:]
    if step == "candidates":
        run_candidates(rest[0])
    elif step == "job":
        run_job(Path(rest[0]))
    elif step == "more":
        run_more()
        run_topic(str(HOME / "topic_out/calibration.json"))
    else:
        run_first(rest[0])
        run_topic(rest[1])
