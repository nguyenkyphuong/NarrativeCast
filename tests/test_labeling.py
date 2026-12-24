"""Gộp phiếu ba bên: đủ phiếu, đúng miền giá trị, nhãn theo đa số."""

import polars as pl
import pytest

from narrativecast.data.labeling import RATERS, gather, majority


def test_majority_needs_three_valid_votes_for_every_post(tmp_path):
    ids = pl.Series(range(4), dtype=pl.UInt32)
    pl.DataFrame({"i": ids, "id": range(4)}).write_parquet(tmp_path / "sample.parquet")
    votes = {"claude": [1, 0, 1, 0], "agy": [1, 0, 0, 1], "codex": [0, 1, 1, 0]}
    for name in RATERS:
        rows = "".join(f"{i},{v}\n" for i, v in enumerate(votes[name]))
        (tmp_path / f"{name}_batch_00.csv").write_text(rows)
    assert majority(gather(tmp_path)).to_list() == [1, 0, 1, 0]
    (tmp_path / "codex_batch_00.csv").write_text("0,0\n1,1\n2,1\n")
    with pytest.raises(ValueError, match="1 bài chưa đủ ba phiếu"):
        gather(tmp_path)
    (tmp_path / "codex_batch_00.csv").write_text("0,2\n1,1\n2,1\n3,0\n")
    with pytest.raises(ValueError, match="khác 0 và 1"):
        gather(tmp_path)
