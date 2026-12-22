"""Cố định seed cho các nguồn ngẫu nhiên dùng chung."""

import random

import numpy as np
import torch


def seed_everything(seed: int) -> np.random.Generator:
    """Đặt seed cho `random`, NumPy và torch (mọi thiết bị), trả về Generator để truyền tường minh.

    Cùng loại thiết bị thì lặp lại được; giữa cuda, mps và cpu vẫn có sai khác nhỏ do làm tròn.
    PYTHONHASHSEED phải đặt trước khi Python khởi động, xem Makefile.
    """
    random.seed(seed)
    np.random.seed(seed)  # noqa: NPY002 - một số thư viện vẫn dùng RNG toàn cục
    torch.manual_seed(seed)
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False
    return np.random.default_rng(seed)
