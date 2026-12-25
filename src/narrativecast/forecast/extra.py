"""Điểm chấm bù cho bài trong [T+14, T+28), để h = 28 được đếm trọn bằng kho đóng băng tại T.

Cùng hai mô hình, cùng lời nhắc và ngưỡng đã khóa ở S4; điểm nằm ở tệp riêng nên khóa không đổi.
Bảng việc gồm cả giai đoạn test (thuê GPU một lần, như S4); chỉ in tổng, không in theo giai đoạn.

python -m narrativecast.forecast.extra todo judge|second
python -m narrativecast.forecast.extra add judge|second <kết quả.parquet>
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import polars as pl

from narrativecast.config import load_config
from narrativecast.narratives.build import ASK, pair_key, texts
from narrativecast.narratives.registry import Registry
from narrativecast.narratives.space import DAY

AHEAD = 28
LOCK = Path(__file__).parents[3] / "configs/s5_lock.json"  # mã băm hai tệp điểm bù
CONTROL = 100  # cặp train đã có điểm khóa, chấm lại để đo độ lệch giữa hai máy


def folder(cfg: dict) -> Path:
    out = Path(cfg["paths"]["interim"]) / "s5"
    out.mkdir(parents=True, exist_ok=True)
    return out


def odds(cfg: dict, role: str) -> dict[str, float]:
    path = folder(cfg) / f"scores_{role}.parquet"
    if not path.exists():
        return {}
    if LOCK.exists() and json.loads(LOCK.read_text())[path.name] != digest(path):
        raise ValueError(f"{path.name} khác bản đã khóa trong {LOCK}")
    d = pl.read_parquet(path)
    return dict(zip(d["pair"], d["odds"], strict=True))


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def registry(cfg: dict, after_dev: bool) -> Registry:
    """Kho đã khóa cộng điểm bù; điểm cũ luôn được ưu tiên."""
    reg = Registry(cfg, after_dev=after_dev)
    reg.odds = odds(cfg, "judge") | reg.odds
    reg.second = odds(cfg, "second") | reg.second
    return reg


def todo(cfg: dict, role: str) -> None:
    reg, end = registry(cfg, True), cfg["data"]["end_epoch"]
    screen, wanted = cfg["narratives"]["verifier"]["screen"], {}
    for T, snap in reg.snapshots.items():
        if T + 14 * DAY >= end:
            continue
        batch = reg.feed.window(T + 14 * DAY, min(T + AHEAD * DAY, end))
        for post, i in zip(batch.id.tolist(), snap.nearest(batch.z, 1)[:, 0].tolist(), strict=True):
            if i < 0:
                continue
            key = pair_key(reg.claims[i], post)
            if role == "judge":
                need = key not in reg.odds
            else:
                need = reg.odds[key] >= screen and key not in reg.second
            if need:
                wanted.setdefault(post, set()).add(reg.claims[i])
    rows = [(p, sorted(c)[k : k + ASK]) for p, c in wanted.items() for k in range(0, len(c), ASK)]
    rows += control(cfg, reg, role)
    text = texts(cfg, {p for p, _ in rows}, end)
    pl.DataFrame(
        {
            "i": range(len(rows)),
            "post_id": [p for p, _ in rows],
            "claims": [c for _, c in rows],
            "title": [text[p][0] for p, _ in rows],
            "post": [text[p][1] for p, _ in rows],
        }
    ).write_parquet(folder(cfg) / f"todo_{role}.parquet")
    print("cặp cần chấm:", sum(len(c) for _, c in rows))


def control(cfg: dict, reg: Registry, role: str) -> list[tuple[int, list[str]]]:
    """Cặp đã có điểm khóa ở S4, rải đều theo thời gian, chỉ lấy trong train."""
    from narrativecast.narratives.build import odds_of

    found, locked = {}, odds_of(cfg, role)
    for T in [t for t in reg.snapshots if t < cfg["data"]["dev_end_epoch"]][::4]:
        batch = reg.feed.window(T - 28 * DAY, T)
        near = reg.snapshots[T].nearest(batch.z, 1)[:, 0]
        for post, i in zip(batch.id.tolist(), near.tolist(), strict=True):
            if i >= 0 and pair_key(reg.claims[i], post) in locked:
                found[post] = [reg.claims[i]]
    rows = sorted(found.items())
    return rows[:: max(1, len(rows) // CONTROL)][:CONTROL]


def compare(cfg: dict, role: str, fresh: pl.DataFrame) -> None:
    """So điểm mới với điểm khóa trên các cặp đối chứng."""
    import numpy as np

    from narrativecast.narratives.build import odds_of

    old = odds_of(cfg, role)
    both = [(old[p], o) for p, o in fresh.iter_rows() if p in old]
    if both:
        a, b = np.array(both).T
        print(
            f"đối chứng {role}: {len(a)} cặp, tương quan {np.corrcoef(a, b)[0, 1]:.4f}, "
            f"lệch tuyệt đối TB {np.abs(a - b).mean():.3f}, lớn nhất {np.abs(a - b).max():.2f}"
        )


def add(cfg: dict, role: str, result: str, partial: bool = False) -> None:
    """Thêm điểm vào tệp bù. `partial`: máy hỏng giữa chừng, nhận phần đã xong rồi chạy lại todo."""
    import numpy as np

    sent = pl.read_parquet(folder(cfg) / f"todo_{role}.parquet").select("i", "post_id", "claims")
    got = sent.join(pl.read_parquet(result), on="i", how="full", coalesce=True)
    if partial:
        done = got.drop_nulls()
        print(f"nhận {len(done)}/{len(sent)} dòng")
        got = done
    if len(got) > len(sent) or got.null_count().sum_horizontal().item():
        raise ValueError("kết quả không khớp với bảng việc đã gửi")
    rows = [
        (pair_key(c, r["post_id"]), s, o + d)
        for r in got.iter_rows(named=True)
        for c, s, o, d in zip(r["claims"], r["p_S"], r["p_O"], r["p_D"], strict=True)
    ]
    d = pl.DataFrame(rows, schema=["pair", "yes", "no"], orient="row")
    value = np.log(np.maximum(d["yes"], 1e-12)) - np.log(np.maximum(d["no"], 1e-12))
    fresh = d.select("pair", odds=pl.Series(value))
    compare(cfg, role, fresh)
    path = folder(cfg) / f"scores_{role}.parquet"
    if path.exists():
        fresh = pl.concat([pl.read_parquet(path), fresh]).unique("pair", keep="first")
    fresh.write_parquet(path)
    print("đã thêm", len(d), role)


if __name__ == "__main__":
    step, role = sys.argv[1:3]
    if step == "todo":
        todo(load_config(), role)
    else:
        add(load_config(), role, sys.argv[3], partial="partial" in sys.argv[4:])
