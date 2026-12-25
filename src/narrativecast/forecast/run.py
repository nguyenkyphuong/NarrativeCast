"""Khung cuốn chiếu và các bước của S5.

python -m narrativecast.forecast.run data  train|val      # nhãn và đặc trưng
python -m narrativecast.forecast.run plain|learn|tabpfn|chronos  train|val   # điểm dự báo
"""

from __future__ import annotations

import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import polars as pl

from narrativecast.config import load_config
from narrativecast.forecast import features, labels, models
from narrativecast.forecast.panel import file_of, limit_of, load
from narrativecast.forecast.score import ap
from narrativecast.narratives.space import DAY

CHOICE = "configs/s5_choice.json"  # siêu tham số chọn trên train


def make(cfg: dict, stage: str) -> None:
    rule, limit = cfg["forecast"], limit_of(cfg, stage)
    views = labels.Views(*load(cfg, stage))
    x = pl.concat([features.at(views, T, rule) for T in views.times])
    x.write_parquet(file_of(cfg, stage, "x"))
    out = []
    for h in rule["horizons"]:
        for T in labels.origins_with_labels(views.times, h, limit):
            v = views.full(T, h)
            got = labels.label(v, h, rule)
            c = got["candidate"]
            out.append(
                pl.DataFrame(
                    {k: got[k][c] for k in ("y", "strict", "burst", "climbed", "future")}
                ).with_columns(
                    T=pl.lit(T),
                    h=pl.lit(h),
                    narrative=pl.Series(v.ids[c]),
                    winners=pl.lit(got["winners"]),
                )  # fmt: skip
            )
    pl.concat(out).write_parquet(file_of(cfg, stage, "y"))
    print(stage, len(x), "hàng đặc trưng")


def table(cfg: dict, stage: str, h: int) -> pl.DataFrame:
    x, y = (pl.read_parquet(file_of(cfg, stage, n)) for n in ("x", "y"))
    y = y.filter(pl.col("h") == h)
    got = y.join(x, on=["T", "narrative"], how="inner").sort("T", "narrative")
    if len(got) != len(y):
        raise ValueError("ứng viên của nhãn và của đặc trưng không khớp")
    return got


def forward(d: pl.DataFrame, h: int, first: int, predict) -> pl.DataFrame:
    """Cuốn chiếu từ origin thứ `first`: tại T' chỉ học origin có T + h ≤ T'."""
    out = []
    for T in sorted(d["T"].unique())[first:]:
        past = d.filter(pl.col("T") + h * DAY <= T)
        now = d.filter(pl.col("T") == T)
        s = predict(past, now)
        out.append(now.select("T", "narrative", "y").with_columns(s=pl.Series(s, dtype=pl.Float64)))
    return pl.concat(out)


def learner(name: str, setting, cols: list[str], seed: int):
    def predict(past, now):
        y = past["y"].to_numpy()
        if y.sum() < 5:
            return np.full(len(now), y.mean())
        model = models.LEARNERS[name](setting, seed).fit(past.select(cols).to_numpy(), y)
        return model.predict_proba(now.select(cols).to_numpy())[:, 1]

    return predict


def save(cfg, stage, step, parts: list[pl.DataFrame]) -> None:
    pl.concat(parts).write_parquet(file_of(cfg, stage, f"s_{step}"))


def tagged(got: pl.DataFrame, name: str, h: int) -> pl.DataFrame:
    return got.with_columns(method=pl.lit(name), h=pl.lit(h))


def plain(cfg: dict, stage: str) -> None:
    f, parts = cfg["forecast"], []
    for h in f["horizons"]:
        d = table(cfg, stage, h)
        for name, fn in models.PLAIN.items():
            got = forward(d, h, f["warm"], lambda past, now, fn=fn, h=h: fn(now, h, cfg))
            parts.append(tagged(got, name, h))
    save(cfg, stage, "plain", parts)


def nested(tried: list[pl.DataFrame], h: int) -> pl.DataFrame:
    """Tại mỗi T dùng cấu hình có AP cao nhất trên dự đoán ngoài mẫu đã chín trước T."""
    out, whole = [], [d.sort("T", "narrative") for d in tried]
    for T in sorted(whole[0]["T"].unique()):
        past = [d.filter(pl.col("T") + h * DAY <= T) for d in whole]
        best = 0
        if past[0]["y"].sum() >= 5:
            best = int(np.argmax([ap(d["y"].to_numpy(), d["s"].to_numpy()) for d in past]))
        out.append(whole[best].filter(pl.col("T") == T))
    return pl.concat(out)


def one_learner(cfg: dict, stage: str, h: int, tier: str, name: str, fixed) -> tuple:
    f, d = cfg["forecast"], table(cfg, stage, h)
    grid, cols = f["grid"][name] if stage == "train" else [fixed], features.TIERS[tier]
    tried = [forward(d, h, f["warm"], learner(name, g, cols, cfg["seed"])) for g in grid]
    aps = [ap(x["y"].to_numpy(), x["s"].to_numpy()) for x in tried]
    chosen = {"setting": grid[int(np.argmax(aps))], "ap": [round(a, 4) for a in aps]}
    got = nested(tried, h) if stage == "train" else tried[0]
    return f"{name}/{tier}/{h}", chosen, tagged(got, f"{name} {tier}", h)


def learn(cfg: dict, stage: str) -> None:
    """Train: chọn cấu hình lồng bên trong. Val: một cấu hình duy nhất, chọn trên cả train."""
    path = Path(CHOICE)
    choice = {} if stage == "train" else json.loads(path.read_text())
    todo = [
        (h, t, n) for h in cfg["forecast"]["horizons"] for t in features.TIERS
        for n in models.LEARNERS
    ]  # fmt: skip
    fixed = [choice.get(f"{n}/{t}/{h}", {}).get("setting") for h, t, n in todo]
    with ProcessPoolExecutor(5) as pool:
        got = list(
            pool.map(
                one_learner, [cfg] * len(todo), [stage] * len(todo),
                *zip(*todo, strict=True), fixed,
            )
        )  # fmt: skip
    if stage == "train":
        path.write_text(json.dumps({k: c for k, c, _ in got}, indent=1) + "\n")
    save(cfg, stage, "learn", [g for _, _, g in got])


def tabpfn(cfg: dict, stage: str) -> None:
    os.environ.setdefault("TABPFN_DISABLE_TELEMETRY", "1")
    from tabpfn import TabPFNClassifier
    from tabpfn.constants import ModelVersion

    f, parts = cfg["forecast"], []

    def predict(past, now):
        model = TabPFNClassifier.create_default_for_version(
            ModelVersion.V2, device="mps", n_estimators=4, random_state=cfg["seed"]
        )
        model.fit(past.select(features.TIME).to_numpy(), past["y"].to_numpy().astype(int))
        return model.predict_proba(now.select(features.TIME).to_numpy())[:, 1]

    for h in f["horizons"]:
        d = table(cfg, stage, h)
        parts.append(tagged(forward(d, h, f["warm"], predict), "TabPFN T", h))
    save(cfg, stage, "tabpfn", parts)


def chronos(cfg: dict, stage: str) -> None:
    from chronos import Chronos2Pipeline

    f, parts = cfg["forecast"], []
    pipe = Chronos2Pipeline.from_pretrained(f["chronos"], device_map="cpu")
    views = labels.Views(*load(cfg, stage))
    for h in f["horizons"]:
        d = table(cfg, stage, h)

        def predict(past, now, h=h):
            x = features.daily(views, now["T"][0], now["narrative"].to_numpy())
            q, _ = pipe.predict_quantiles(x[:, None, :].astype(np.float32), prediction_length=h)
            # Trung bình các phân vị thay cho kỳ vọng: trung vị của chuỗi thưa gần như luôn là 0.
            return np.array([float(a.mean(-1).clamp(min=0).sum()) for a in q])

        parts.append(tagged(forward(d, h, f["warm"], predict), "Chronos-2", h))
    save(cfg, stage, "chronos", parts)


if __name__ == "__main__":
    step, stage = sys.argv[1:3]
    if stage == "test":
        raise SystemExit("test chỉ được mở qua forecast.final và forecast.verdict")
    todo = {"data": make, "plain": plain, "learn": learn, "tabpfn": tabpfn, "chronos": chronos}
    todo[step](load_config(), stage)
