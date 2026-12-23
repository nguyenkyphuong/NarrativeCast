"""Chạy trên Kaggle: chia bộ lọc chủ đề cho hai GPU. scripts/s2_kaggle.sh điền @MD5@ và @PKGS@."""

import hashlib
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(os.environ.get("NC_WORK", "/tmp/nc"))  # ngoài /kaggle/working, vốn chỉ có 20 GB
OUT = Path(os.environ.get("NC_OUT", "/kaggle/working"))
INPUT = Path(os.environ.get("NC_INPUT", "/kaggle/input"))
TAR = (
    "ls -d data/interim/topic_* reports/tables 2>/dev/null | tar czf {} --exclude='*.safetensors' "
    "--exclude='*.joblib' --exclude='tokenizer*' -T -"
)


def pack() -> None:
    """Gói sau mỗi giai đoạn, để không mất phần đã xong nếu phiên bị ngắt."""
    subprocess.run(TAR.format(OUT / "part.tgz"), shell=True, check=True, cwd=ROOT)
    (OUT / "part.tgz").replace(OUT / "out.tgz")


def stage(*steps: str) -> None:
    """Chạy các bước song song, bước thứ i trên GPU i; một bước hỏng thì dừng tất cả."""
    print(time.strftime("%H:%M"), "BƯỚC", " | ".join(steps), flush=True)
    jobs = []
    for gpu, step in enumerate(steps):
        env = os.environ | {"PYTHONPATH": "src", "CUDA_VISIBLE_DEVICES": str(gpu)}
        env |= {"PYTORCH_CUDA_ALLOC_CONF": "expandable_segments:True"}
        cmd = [sys.executable, "-u", "-W", "ignore", "-m", f"narrativecast.data.{step.split()[0]}"]
        jobs.append(subprocess.Popen([*cmd, *step.split()[1:]], cwd=ROOT, env=env))
    while any(j.poll() is None for j in jobs) and not any(j.poll() for j in jobs):
        time.sleep(5)
    bad = any(j.poll() for j in jobs)
    for j in jobs:
        if j.poll() is None:
            j.kill()
    pack()
    if bad:
        raise SystemExit("một bước hỏng, xem phần log phía trên")


bundle = next(INPUT.rglob("job_@MD5@.bin"))
if hashlib.md5(bundle.read_bytes()).hexdigest() != "@MD5@":
    raise SystemExit("dataset chưa phải bản mới nhất")
ROOT.mkdir(parents=True)
subprocess.run(["tar", "xf", str(bundle), "-C", str(ROOT)], check=True)
(ROOT / "reports/tables").mkdir(parents=True, exist_ok=True)
if "NC_WORK" not in os.environ:
    count = "import torch; print(torch.cuda.device_count())"
    found = subprocess.run([sys.executable, "-c", count], capture_output=True, text=True).stdout
    print("GPU:", found.strip(), flush=True)
    if found.strip() != "2":
        raise SystemExit("Kaggle không cấp đủ hai GPU (tài khoản chưa xác minh số điện thoại?)")
    subprocess.run(f"{sys.executable} -m pip install -q @PKGS@", shell=True, check=True)
stage("topic train deberta", "topic train mpnet,roberta,tfidf")
stage("topic calibrate")
stage("topic score 0/2", "topic score 1/2")
stage("boundary", "topic_eval sample 5")
stage("topic_check score")
shutil.rmtree(ROOT)
print("XONG", flush=True)
