"""Kiểm tra bước nhảy ở mốc đổi mô hình lọc chủ đề.

Tháng đầu mỗi kỳ được chấm thêm bằng mô hình của kỳ trước. Cả hai mô hình chỉ học nhãn trước
tháng đó, nên phép so sánh không rò rỉ. Nếu số bài giữ lại tăng vì mô hình đổi chứ không vì
thảo luận đổi, hai con số sẽ lệch nhau nhiều. Chỉ đếm, không đọc nội dung.

Xác suất của từng bài theo cả hai mô hình được lưu ở `data/interim/topic_boundary/<tháng>.parquet`
(id, before, after), để giai đoạn sau tách được phần tăng do bộ lọc mà không cần trọng số mô hình.
"""

import json

import polars as pl

from narrativecast.config import load_config
from narrativecast.data.topic import Scorer


def run() -> None:
    cfg = load_config()
    params, root = cfg["topic"], cfg["paths"]["interim"]
    info = json.loads((root / "topic_model" / "calibration.json").read_text())
    periods = params["periods"]
    rows, scorer = [], Scorer(cfg)
    out = root / "topic_boundary"
    out.mkdir(exist_ok=True)
    for old, new in zip(periods, periods[1:], strict=False):
        df = pl.read_parquet(root / "candidates" / f"{new}.parquet",
                             columns=["id", "own", "parent_text", "root_title"])  # fmt: skip
        now = pl.read_parquet(root / "topic_scores" / f"{new}.parquet")
        if not now["id"].equals(df["id"]):
            raise ValueError(f"Điểm và ứng viên không cùng bài ở {new}")
        past = scorer.probability(df, old, info[old])
        both = now.select("id", before=pl.Series(past), after="topic_score")
        both.write_parquet(out / f"{new}.parquet")
        actual, before = int(now["kept"].sum()), int((past >= info[old]["limit"]).sum())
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
