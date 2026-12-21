import random

import numpy as np

from narrativecast.config import ROOT, load_config
from narrativecast.seed import seed_everything


def test_default_config_paths_stay_inside_repo():
    cfg = load_config()
    assert isinstance(cfg["seed"], int)
    assert (ROOT / "pyproject.toml").is_file()
    assert all(p.is_absolute() and p.is_relative_to(ROOT) for p in cfg["paths"].values())


def test_same_seed_reproduces_all_generators():
    def draw(seed: int):
        rng = seed_everything(seed)
        return random.random(), np.random.rand(), rng.random()  # noqa: NPY002

    assert draw(42) == draw(42)
    assert draw(42) != draw(43)
