"""Bảng học của mô hình dự báo hướng: một hàng cho mỗi (origin T, narrative còn sống).

Đặc trưng chỉ dùng bài đăng trước T. Lịch sử tuần của narrative được đếm bằng kho của chính tuần
đó, nên không có gì từ tương lai lọt vào.
"""

from __future__ import annotations

import numpy as np
import polars as pl

from narrativecast.forecast import intensity, labels
from narrativecast.narratives.space import DAY

KEY = ["T", "narrative"]
HALF = (1, 2, 4, 8, 16, 32, 64)  # nửa đời của trung bình trượt mũ, tính bằng tuần


def weekly(views: labels.Views, T: int) -> tuple[np.ndarray, np.ndarray, int]:
    """(mã narrative, số tác giả trong 7 ngày trước T, tổng tác giả của chủ đề trong tuần đó)."""
    v = views.past(T)
    week = v.cut(v.t >= T - 7 * DAY)
    return v.ids, labels.distinct(week.k, week.author, len(v.ids)), len(np.unique(week.author))


def smooth(views: labels.Views) -> pl.DataFrame:
    """Tỉ lệ tác giả của narrative theo nhiều thang thời gian, nhân với số tác giả mỗi tuần
    của chủ đề (trung bình mũ, nửa đời 4 tuần).

    Trung bình mũ chia cho tổng trọng số kể từ origin đầu tiên narrative có mặt trong kho.
    """
    top, low, crowd_top, out = {}, {}, np.zeros(len(HALF)), []
    decay = 0.5 ** (1 / np.array(HALF))
    for T in views.times:
        ids, count, crowd = weekly(views, T)
        now = dict(zip(ids.tolist(), count.tolist(), strict=True))
        for i in set(top) | set(now):  # narrative rời kho vẫn phai dần, phòng khi quay lại
            top[i] = decay * top.get(i, 0) + now.get(i, 0)
            low[i] = decay * low.get(i, 0) + crowd
        crowd_top = decay * crowd_top + crowd
        scale = crowd_top[2] / (1 - decay[2] ** (views.times.index(T) + 1)) * (1 - decay[2])
        rate = np.stack([top[i] / np.maximum(low[i], 1) for i in ids.tolist()]) * scale
        columns = {f"ema{w}": rate[:, j] for j, w in enumerate(HALF)}
        out.append(pl.DataFrame({"T": T, "narrative": ids} | columns))
    return pl.concat(out)


def build(views: labels.Views, rule: dict) -> pl.DataFrame:
    x = pl.concat([intensity.everyone(views, T, rule) for T in views.times])
    return x.join(smooth(views), on=KEY, how="inner").sort(KEY)


def target(views: labels.Views, h: int, limit: int) -> pl.DataFrame:
    times = labels.origins_with_labels(views.times, h, limit)
    return pl.concat([intensity.outcomes(views, T, h) for T in times])
