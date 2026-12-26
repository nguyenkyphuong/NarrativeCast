"""Đối chứng phi-4 giữa hai máy: chấm lại 200 bài 14–20/12/2026 đã có điểm khóa.

python scripts/s8_phi4_control.py todo | compare <kết quả.parquet>
"""

import sys

import numpy as np
import polars as pl

from narrativecast.config import load_config
from narrativecast.embed.encode import corpus_window
from narrativecast.forecast import second_opinion as so
from narrativecast.narratives.space import DAY, epoch
from narrativecast.registered import assign

TABLE = assign.HOME / "control_phi4/todo.parquet"
T = epoch("2026-12-14")


def todo() -> None:
    cfg, vec = load_config(), {}
    for role in ("main", "leak_check"):
        ids, x = corpus_window(cfg, T, T + 7 * DAY, role, True)
        vec[role] = dict(zip(ids["post_id"].to_list(), x, strict=True))
    assign.vectors = lambda ids, role: np.stack([vec[role][i] for i in ids])
    f, known = assign.Fresh(), so.scores(cfg)
    old = pl.read_parquet(cfg["paths"]["processed"] / "topic.parquet")
    f.posts = old.filter(pl.col("t").is_between(T, T + 7 * DAY, closed="left")).sort("t", "id")
    text = {i: (a or "", b) for i, a, b in f.posts.select("id", "root_title", "text").iter_rows()}
    rows = []
    for post, near in zip(f.batch.id.tolist(), f.near(T, "phi4").tolist(), strict=True):
        claims = list(dict.fromkeys(f.reg.claims[i] for i in near if i >= 0))
        odds = [known.get(so.pair_key(c, post)) for c in claims]
        if claims and None not in odds:
            rows.append((post, claims, odds, *text[post]))
    d = pl.DataFrame(rows, schema=["post_id", "claims", "old", "title", "post"], orient="row")
    d = d.sample(200, seed=cfg["seed"]).with_row_index("i").cast({"i": pl.Int64})
    d.write_parquet(TABLE)
    print(len(d), "bài đối chứng trên", len(rows))


def compare(result: str) -> None:
    d = pl.read_parquet(TABLE).join(pl.read_parquet(result), on="i", validate="1:1")
    old = np.concatenate(d["old"].to_list())
    s, o, n = (np.concatenate(d[k].to_list()) for k in ("p_S", "p_O", "p_D"))
    new = np.log(np.maximum(s, 1e-12)) - np.log(np.maximum(o + n, 1e-12))
    flip = ((old >= so.CHOICE["limit"]) != (new >= so.CHOICE["limit"])).sum()
    gap = np.abs(old - new)
    print(f"đối chứng phi4: {len(old)} cặp, tương quan {np.corrcoef(old, new)[0, 1]:.4f}, "
          f"lệch TB {gap.mean():.3f}, lớn nhất {gap.max():.2f}, đổi phía {flip}")  # fmt: skip


if __name__ == "__main__":
    todo() if sys.argv[1] == "todo" else compare(sys.argv[2])
