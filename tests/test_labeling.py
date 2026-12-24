"""Gộp phiếu ba bên khi bên thứ ba chỉ phân xử các bài hai bên đầu trái nhau."""

import json

import polars as pl
import pytest

from narrativecast.data.labeling import gather, independent, majority, write_tie


def folder(tmp_path, claude, agy):
    n = len(claude)
    pl.DataFrame({"i": pl.Series(range(n), dtype=pl.UInt32), "id": list(range(n))}).write_parquet(
        tmp_path / "sample.parquet"
    )
    rows = [json.dumps({"i": i, "text": str(i)}) for i in range(n)]
    (tmp_path / "batch_00.jsonl").write_text("\n".join(rows) + "\n")
    for name, votes in (("claude", claude), ("agy", agy)):
        text = "".join(f"{i},{v}\n" for i, v in enumerate(votes))
        (tmp_path / f"{name}_batch_00.csv").write_text(text)
    return tmp_path


def test_tie_break_gives_the_same_majority_as_a_full_third_rater(tmp_path):
    claude, agy = [1, 0, 1, 0, 1, 0, 1, 0], [1, 0, 0, 1, 1, 0, 1, 0]
    third = [0, 1, 1, 0, 1, 0, 1, 0]
    f = folder(tmp_path, claude, agy)
    (f / "codex_batch_00.csv").write_text("")  # lô hỏng của bên thứ ba
    with pytest.raises(ValueError, match="2 bài chưa đủ phiếu"):
        majority(gather(f))
    write_tie(f)
    asked = [json.loads(x)["i"] for x in (f / "tie.jsonl").read_text().splitlines()]
    assert {2, 3} <= set(asked) and len(asked) == 4
    (f / "codex_batch_tie.csv").write_text("".join(f"{i},{third[i]}\n" for i in asked))
    votes = gather(f)
    full = [int(a + b + c >= 2) for a, b, c in zip(claude, agy, third, strict=True)]
    assert majority(votes).to_list() == full
    # Phiếu phân xử chỉ có ở bài khó nên không được tính vào đồng thuận.
    assert len(independent(votes, "claude", "codex")) == 0
    assert len(independent(votes, "claude", "agy")) == 8
