"""Phân xử nhãn hướng (docs/07_arbiter.md).

python scripts/s7_arbiter.py build val|test        # ghi các lô bài
python scripts/s7_arbiter.py ask val|test gemini|opus|opus55|gpt [số luồng]   # chạy tiếp được
python scripts/s7_arbiter.py freeze val|test       # khóa danh sách lô đem chấm
python scripts/s7_arbiter.py report val|test       # → reports/tables/s7_arbiter_<stage>.md
"""

import hashlib
import json
import sys
from pathlib import Path

import polars as pl
import s7_read_open as ro

from narrativecast.config import load_config
from narrativecast.forecast import panel
from narrativecast.forecast.extra import registry
from narrativecast.narratives.build import texts
from narrativecast.narratives.space import DAY, epoch

cfg, H, SHARE = load_config(), 28, 0.25
READERS = {  # người đã qua mẫu thử train
    "gemini": ("agy", "gemini-4-neon-medium"),
    "opus": ("claude", "claude-opus-5-6"),
    "opus55": ("agy", "claude-opus-5-5-low"),
    "gpt": ("codex", "gpt-6.2-astra"),
}
FIRST, COUNT = {"test": "2026-01-05", "val": "2025-07-21"}, {"test": 12, "val": 5}


POOL = [READERS[k][1] for k in ("gpt", "opus", "opus55", "gemini")]  # thứ tự ưu tiên, luật §6.8


def origins(stage):
    return [epoch(FIRST[stage]) + k * H * DAY for k in range(COUNT[stage])]


def chosen(author: int) -> bool:
    """Một phần tác giả cố định, không phụ thuộc cửa sổ hay narrative."""
    return int(hashlib.sha256(f"s7:{author}".encode()).hexdigest()[:8], 16) < SHARE * 2**32


def tables(stage):
    """Bảng bài và narrative còn sống ở các origin của giai đoạn (mã bảng `test` phủ mọi origin)."""
    rows, alive = panel.load(cfg, "test")
    keep = pl.col("T").is_in(origins(stage))
    return rows.filter(keep), alive.filter(keep)


def folder(stage):
    return Path("data/interim/s7") / f"arbiter_{stage}"


def build(stage):
    rows, alive = tables(stage)
    if rows["T"].n_unique() != COUNT[stage]:
        raise ValueError("thiếu origin")
    who = [a for a in rows["author"].unique().to_list() if chosen(a)]
    ids = sorted(rows.filter(pl.col("author").is_in(who))["post_id"].unique().to_list())
    text, claims = texts(cfg, set(ids), cfg["data"]["end_epoch"]), registry(cfg, True).claims
    claims = {i: claims[i] for i in alive["narrative"].unique().to_list()}
    ro.write(folder(stage), [(i, *text[i]) for i in ids], claims, 40, cfg["seed"])
    print(
        stage,
        len(ids),
        "bài",
        len(claims),
        "mệnh đề",
        len(list(folder(stage).glob("batch_*.json"))),
        "lô",
    )  # noqa: E501


if __name__ == "__main__":
    step, stage, *rest = sys.argv[1:]
    if step == "build":
        build(stage)
    elif step == "ask":
        who, model = READERS[rest[0]]
        ro.ask(folder(stage), who, model, int(rest[1]) if len(rest) > 1 else 6, rest[0] == "gpt")
    elif step == "freeze":  # khóa danh sách lô đem chấm (luật §6.7), chỉ một lần
        lots = sorted(f.name for f in folder(stage).glob("*__batch_*.json"))
        with open(f"data/interim/s7/frozen_{stage}.json", "x") as f:
            json.dump(lots, f)
        body = b"".join(f.encode() + (folder(stage) / f).read_bytes() for f in lots)
        Path(f"reports/tables/s7_frozen_{stage}.txt").write_text(
            f"sha256 {hashlib.sha256(body).hexdigest()}\n" + "\n".join(lots) + "\n")  # fmt: skip
        print(stage, "khóa", len(lots), "tệp,", len(ro.files(folder(stage), POOL)), "lô")
    elif step == "report":
        if stage == "test" and not Path("data/interim/s7/frozen_test.json").exists():
            raise SystemExit("chưa khóa danh sách lô: chạy freeze test trước")
        from s7_arbiter_report import report

        report(stage)
    else:
        raise SystemExit(f"lệnh lạ: {step}")
