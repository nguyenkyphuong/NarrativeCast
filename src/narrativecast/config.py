"""Đọc cấu hình YAML và phân giải đường dẫn theo gốc repo."""

from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CONFIG = ROOT / "configs" / "default.yaml"


def load_config(path: str | Path = DEFAULT_CONFIG) -> dict[str, Any]:
    """Đọc file cấu hình; các mục trong `paths` được đổi thành đường dẫn tuyệt đối."""
    cfg = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    cfg["paths"] = {name: ROOT / value for name, value in cfg["paths"].items()}
    return cfg
