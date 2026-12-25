"""Khâu khóa và chấm test: phiếu không chứa nhãn, Holm đúng, nhãn chưa chín không đổi dự đoán."""

import numpy as np
import polars as pl
import pytest

from narrativecast.config import load_config
from narrativecast.forecast import final, run, verdict
from narrativecast.narratives.space import DAY

CFG = load_config()


def test_holm_matches_hand_calculation():
    assert np.allclose(verdict.holm([0.01, 0.04, 0.03]), [0.03, 0.06, 0.06])


def test_ticket_never_contains_outcomes(tmp_path, monkeypatch):
    cfg = CFG | {"paths": CFG["paths"] | {"processed": str(tmp_path)}}
    (tmp_path / "forecast").mkdir()
    monkeypatch.setattr(final, "TICKET", tmp_path / "ticket.json")
    part = pl.DataFrame({"T": [1], "narrative": [2], "h": [28], "method": "a", "s": [0.1], "y": 1})
    final.seal(cfg, "main", [part])
    assert "y" not in pl.read_parquet(final.ticket_file(cfg, "main")).columns
    with pytest.raises(ValueError, match="đã ghi"):
        final.seal(cfg, "main", [part])


def test_predictions_ignore_unmatured_and_current_labels():
    rng, weeks, h = np.random.default_rng(0), 40, 28
    d = pl.DataFrame(
        {
            "T": np.repeat(np.arange(weeks) * 7 * DAY, 10),
            "narrative": np.tile(np.arange(10), weeks),
            "a": rng.normal(size=400),
            "y": rng.random(400) < 0.3,
        }
    )
    U = 35 * 7 * DAY
    flipped = d.with_columns(
        y=pl.when(pl.col("T") + h * DAY > U).then(~pl.col("y")).otherwise(pl.col("y"))
    )

    def upto(x):
        got = run.forward(x, h, 26, run.learner("logistic", 0.1, ["a"], 0))
        return got.filter(pl.col("T") <= U)["s"].to_list()

    assert upto(d) == upto(flipped)


def test_chosen_tier_adds_only_the_semantic_column():
    assert set(final.TIERS["TXS"]) - set(final.TIERS["TX"]) == {f"delta_{final.CHOSEN}"}
