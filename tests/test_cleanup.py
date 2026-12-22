"""cleanup.sh chạy trong một repo giả, với lệnh `colab` giả: chỉ được đụng đúng thứ được phép."""

import os
import shutil
import subprocess
import time

import pytest

from narrativecast.config import ROOT

SESSIONS = """\
[narrativecast-embed-1] gpu-a | Hardware: T4 | Shape: Standard | Variant: GPU
[narrativecast-live-2] gpu-b | Hardware: T4 | Shape: Standard | Variant: GPU
[my-notebook] gpu-c | Hardware: T4 | Shape: Standard | Variant: GPU
[?] gpu-d | Hardware: T4 | Shape: Standard | Variant: GPU
"""
DOOMED = [
    "src/__pycache__/a.pyc",
    "data/interim/old.tmp",
    "data/interim/done/checkpoints/0.npy",
    "data/tmp/colab/narrativecast-embed-1/up.tgz",
    "logs/old.log",
]
KEPT = [
    "data/raw/a.parquet",
    "data/processed/topic.parquet",
    "data/interim/done/embeddings.npy",
    "data/interim/open/checkpoints/0.npy",
    "data/interim/fresh.tmp",
    "data/tmp/colab/narrativecast-live-2/up.tgz",
    "logs/new.log",
    "reports/draft.md",
    "docs/__pycache__/tracked.txt",
    ".venv/__pycache__/b.pyc",
]


@pytest.fixture
def repo(tmp_path):
    root = tmp_path / "repo"
    for name in DOOMED + KEPT:
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text("x")
    (root / "data/interim/done/checkpoints.verified").touch()
    (root / "data/tmp/colab/narrativecast-live-2/pid").write_text(str(os.getpid()))
    for name in ("logs/old.log", "data/interim/old.tmp"):
        old = time.time() - 9 * 86400
        os.utime(root / name, (old, old))
    (root / "scripts").mkdir()
    shutil.copy(ROOT / "scripts/cleanup.sh", root / "scripts")
    shutil.copy(ROOT / ".gitignore", root)
    subprocess.run(["git", "init", "-q"], cwd=root, check=True)
    tracked = ["add", "-f", "docs/__pycache__/tracked.txt"]
    subprocess.run(["git", *tracked], cwd=root, check=True)
    fake = tmp_path / "bin/colab"
    fake.parent.mkdir()
    (tmp_path / "sessions").write_text(SESSIONS)
    fake.write_text(
        f'#!/bin/sh\n[ "$1" = sessions ] && cat "{tmp_path}/sessions"\n'
        f'[ "$1" = stop ] && echo "$3" >> "{tmp_path}/stopped"\nexit 0\n'
    )
    fake.chmod(0o755)
    return root


def cleanup(root, *args):
    env = os.environ | {"PATH": f"{root.parent / 'bin'}:{os.environ['PATH']}"}
    cmd = ["bash", "scripts/cleanup.sh", *args]
    return subprocess.run(cmd, cwd=root, env=env, capture_output=True, text=True, check=True).stdout


def test_default_only_lists(repo):
    out = cleanup(repo)
    assert "sẽ tắt  narrativecast-embed-1" in out and "data/interim/done/checkpoints" in out
    assert all((repo / name).exists() for name in DOOMED + KEPT)
    assert not (repo.parent / "stopped").exists()


def test_apply_removes_only_what_is_allowed(repo):
    cleanup(repo, "--apply")
    assert [n for n in DOOMED if (repo / n).exists()] == []
    assert [n for n in KEPT if not (repo / n).exists()] == []
    assert (repo.parent / "stopped").read_text().split() == ["narrativecast-embed-1"]
