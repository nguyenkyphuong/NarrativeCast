"""Chạy trên Kaggle: học lại bộ lọc chủ đề S2 rồi chấm todo.parquet; giữ trọng số kỳ cuối.

scripts/s8_topic.sh điền @MD5@ và @PKGS@. Bản tháng 12 không lưu trọng số, nên phải học lại cả
chuỗi kỳ (kỳ sau tiếp nối kỳ trước) với cùng nhãn, tham số và seed.
"""

import hashlib
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT, OUT = Path("/tmp/nc"), Path("/kaggle/working")
bundle = next(Path("/kaggle/input").rglob("topic_@MD5@.bin"))
assert hashlib.md5(bundle.read_bytes()).hexdigest() == "@MD5@"
ROOT.mkdir(parents=True)
subprocess.run(["tar", "xf", str(bundle), "-C", str(ROOT)], check=True)
subprocess.run(f"{sys.executable} -m pip install -q @PKGS@", shell=True, check=True)
(OUT / "bundle.txt").write_text("@MD5@")

SCORE = """
import sys, polars as pl
from narrativecast.config import load_config
from narrativecast.data import topic as tp
cfg = load_config()
df = pl.read_parquet("todo.parquet")
s, month = tp.Scorer(cfg), cfg["topic"]["periods"][-1]
for n in sys.argv[2].split(","):
    df = df.with_columns(pl.Series(n, s.raw(df, month, n)))
df.select("id", *sys.argv[2].split(",")).write_parquet(sys.argv[1])
"""


def go(gpu: int, *cmd: str) -> subprocess.Popen:
    env = os.environ | {"PYTHONPATH": "src", "CUDA_VISIBLE_DEVICES": str(gpu)}
    env |= {"PYTORCH_CUDA_ALLOC_CONF": "expandable_segments:True"}
    return subprocess.Popen([sys.executable, "-u", "-W", "ignore", *cmd], cwd=ROOT, env=env)


def both(*jobs: subprocess.Popen) -> None:
    if any([j.wait() for j in jobs]):
        raise SystemExit("một bước hỏng, xem log phía trên")


def keep(names: str) -> None:
    """Đưa trọng số kỳ cuối ra ngoài ngay khi có, để chấm các đợt sau không phải học lại."""
    for n in names.split(","):
        shutil.copytree(ROOT / f"data/interim/topic_model/2026-01/{n}", OUT / f"model/{n}")


print(time.strftime("%H:%M"), "BƯỚC học", flush=True)
train = ["-m", "narrativecast.data.topic", "train"]
both(go(0, *train, "deberta"), go(1, *train, "mpnet,roberta,tfidf"))
both(go(0, "-m", "narrativecast.data.topic", "calibrate"))
keep("deberta,mpnet,roberta,tfidf")
shutil.copy(ROOT / "data/interim/topic_model/calibration.json", OUT)
for f in (ROOT / "data/interim/topic_model").rglob("fingerprint.txt"):
    print("DẤU", f.parent.parent.name, f.parent.name, f.read_text(), flush=True)
print(time.strftime("%H:%M"), "BƯỚC chấm", flush=True)
both(
    go(0, "-c", SCORE, "a.parquet", "deberta"),
    go(1, "-c", SCORE, "b.parquet", "mpnet,roberta,tfidf"),
)
join = "import polars as pl; pl.read_parquet('a.parquet').join(pl.read_parquet('b.parquet'), on='id').write_parquet('/kaggle/working/raw.parquet')"
subprocess.run([sys.executable, "-c", join], cwd=ROOT, check=True)
print("XONG", flush=True)
