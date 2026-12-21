"""Kiểm tra bước nhảy ở mốc đổi mô hình lọc chủ đề.

Tháng đầu mỗi kỳ được chấm thêm bằng mô hình của kỳ trước. Cả hai mô hình chỉ học nhãn trước
tháng đó, nên phép so sánh không rò rỉ. Nếu số bài giữ lại tăng vì mô hình đổi chứ không vì
thảo luận đổi, hai con số sẽ lệch nhau nhiều. Chỉ đếm, không đọc nội dung.
"""

import json

import numpy as np
import polars as pl

from narrativecast.config import load_config
from narrativecast.data.topic import apply_calibration, load_model, predict


def keep_count(df, root, period, params, cal) -> int:
    models = {n: load_model(root / "topic_model" / period / n) for n in params["models"]}
    score = predict(*models["small"], df, params["models"]["small"]["max_length"])
    passed = np.flatnonzero(apply_calibration(score, cal["small"]) >= params["min_first"])
    big = predict(*models["big"], df[passed], params["models"]["big"]["max_length"], 64)
    prob = apply_calibration(score[passed] + big, cal["sum"])
    return int((prob >= cal["limit"]).sum())


def run() -> None:
    cfg = load_config()
    params, root = cfg["topic"], cfg["paths"]["interim"]
    info = json.loads((root / "topic_model" / "calibration.json").read_text())
    periods = params["periods"]
    rows = []
    for old, new in zip(periods, periods[1:], strict=False):
        df = pl.read_parquet(root / "candidates" / f"{new}.parquet",
                             columns=["id", "own", "parent_text", "root_title"])  # fmt: skip
        actual = int(pl.read_parquet(root / "topic_scores" / f"{new}.parquet")["kept"].sum())
        before = keep_count(df, root, old, params, info[old])
        rows.append((new, before, actual))
        print(new, before, actual, flush=True)
    lines = [
        "| Tháng | Giữ bởi mô hình kỳ trước | Giữ bởi mô hình kỳ này | Tỉ số |",
        "|---|---|---|---|",
    ]
    lines += [f"| {m} | {b:,} | {a:,} | {a / b:.2f} |" for m, b, a in rows]
    head = "# S2 — Bước nhảy ở mốc đổi mô hình lọc\n\n"
    head += "Sinh tự động bởi `narrativecast.data.boundary`.\n\n"
    (cfg["paths"]["tables"] / "s2_topic_boundary.md").write_text(head + "\n".join(lines) + "\n")


if __name__ == "__main__":
    run()
