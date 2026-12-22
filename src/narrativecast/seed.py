"""Cố định seed cho các nguồn ngẫu nhiên dùng chung."""

import random

import numpy as np


def seed_everything(seed: int) -> np.random.Generator:
    """Đặt seed cho `random` và NumPy, trả về Generator để truyền tường minh.

    Thư viện khác (torch, ...) sẽ được bổ sung ở đây khi dự án bắt đầu dùng.
    PYTHONHASHSEED phải đặt trước khi Python khởi động, xem Makefile.
    """
    random.seed(seed)
    np.random.seed(seed)  # noqa: NPY002 - một số thư viện vẫn dùng RNG toàn cục
    return np.random.default_rng(seed)
