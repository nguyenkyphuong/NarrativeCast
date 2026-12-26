"""Dựng lại reports/tables/s6b_second.md với số đếm có dấu.

`s6b_after.py second` (đang khóa) đưa số đếm UInt32 vào `model.direction`; 0 − 1 tràn thành số rất lớn
nên narrative có 0 người bị ghi "tăng rõ" thay vì "giảm rõ". Ở đây chỉ đổi kiểu số rồi gọi lại mã cũ.
"""

import sys

import numpy as np

sys.path.insert(0, "scripts")
import s6b_after

raw = s6b_after.model.direction
s6b_after.model.direction = lambda c, n, *rest: raw(
    np.asarray(c).astype(float), np.asarray(n).astype(float), *rest
)
s6b_after.second()
