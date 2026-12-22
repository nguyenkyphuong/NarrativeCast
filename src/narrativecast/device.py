"""Chọn thiết bị tính (cuda → mps → cpu) và ghi lại môi trường của mỗi lần chạy.

Cùng một lệnh phải chạy được trên Colab (cuda), máy Mac (mps) và máy chỉ có CPU.
"""

from __future__ import annotations

import json
import os
import platform
import subprocess
from datetime import UTC, datetime
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

import torch

from narrativecast.config import ROOT

PACKAGES = ("torch", "transformers", "sentence-transformers", "numpy", "polars", "scikit-learn")


def pick_device() -> str:
    """Thiết bị tốt nhất đang có; đặt NARRATIVECAST_DEVICE để ép một thiết bị cụ thể."""
    forced = os.environ.get("NARRATIVECAST_DEVICE")
    if forced:
        return forced
    if torch.cuda.is_available():
        return "cuda"
    return "mps" if torch.backends.mps.is_available() else "cpu"


def half_on_gpu(model):
    """Dùng float16 trên GPU; giữ float32 trên CPU, nơi float16 chậm."""
    return model if next(model.parameters()).device.type == "cpu" else model.half()


def _git_commit() -> str:
    """Trên Colab không có .git, nên scripts/run_colab.sh truyền commit qua biến môi trường."""
    if given := os.environ.get("NARRATIVECAST_GIT"):
        return given
    cmd = ["git", "describe", "--always", "--dirty", "--abbrev=12"]
    done = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, check=False)
    return done.stdout.strip() or "unknown"


def _version(package: str) -> str | None:
    try:
        return version(package)
    except PackageNotFoundError:
        return None


def run_info(seed: int, device: str | None = None) -> dict:
    """Thiết bị, loại GPU, seed, commit và phiên bản thư viện: đủ để biết một kết quả từ đâu ra."""
    device = device or pick_device()
    info = {
        "time_utc": datetime.now(UTC).isoformat(timespec="seconds"),
        "runner": os.environ.get("NARRATIVECAST_RUNNER", "local"),
        "device": device,
        "gpu": None,
        "seed": seed,
        "git": _git_commit(),
        "python": platform.python_version(),
        "platform": platform.platform(),
        "packages": {p: _version(p) for p in PACKAGES},
    }
    if device.startswith("cuda"):
        gpu = torch.cuda.get_device_properties(device)
        info |= {
            "gpu": gpu.name,
            "gpu_memory_gb": round(gpu.total_memory / 2**30, 1),
            "cuda": torch.version.cuda,
        }
    elif device == "mps":
        info["gpu"] = f"Apple {platform.machine()} (MPS)"
    return info


def write_run_info(path: Path, seed: int, device: str | None = None, **extra) -> dict:
    """Ghi `run_info` cạnh kết quả; `extra` là thông tin riêng của bước đó."""
    info = run_info(seed, device) | extra
    path.write_text(json.dumps(info, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return info
