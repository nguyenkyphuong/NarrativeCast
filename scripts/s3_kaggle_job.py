"""Chạy trên Kaggle: nhúng phần văn bản còn thiếu bằng hai GPU. scripts/s3_kaggle.sh điền @...@.

Mỗi bộ (mô hình/đơn vị) được chia đôi theo tháng, mỗi GPU một nửa, nên không có hai tiến trình nào
cùng ghi một tháng. Kết quả được gói lại sau từng bộ.
"""

import hashlib
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(os.environ.get("NC_WORK", "/tmp/nc"))
OUT = Path(os.environ.get("NC_OUT", "/kaggle/working"))
INPUT = Path(os.environ.get("NC_INPUT", "/kaggle/input"))
LOCAL = "NC_WORK" in os.environ  # chạy thử tại máy: không cài gói, không đòi hai GPU

bundle = next(INPUT.rglob("embed_@MD5@.bin"))
if hashlib.md5(bundle.read_bytes()).hexdigest() != "@MD5@":
    raise SystemExit("dataset chưa phải bản mới nhất")
ROOT.mkdir(parents=True)
subprocess.run(["tar", "xf", str(bundle), "-C", str(ROOT)], check=True)
if not LOCAL:
    count = "import torch; print(torch.cuda.device_count())"
    found = subprocess.run([sys.executable, "-c", count], capture_output=True, text=True).stdout
    print("GPU:", found.strip(), flush=True)
    if found.strip() != "2":
        raise SystemExit("Kaggle không cấp đủ hai GPU")
    subprocess.run(f"{sys.executable} -m pip install -q @PKGS@", shell=True, check=True)
(ROOT / "emb").mkdir(exist_ok=True)
(ROOT / "emb/bundle.txt").write_text("@MD5@")  # để máy nhà biết gói này thuộc lượt gửi nào
for job in "@JOBS@".split():
    model, kind = job.split("/")
    print(time.strftime("%H:%M"), "BƯỚC", job, flush=True)
    runs = []
    for gpu in (0, 1):
        env = os.environ | {"PYTHONPATH": "src", "CUDA_VISIBLE_DEVICES": str(gpu)}
        cmd = [sys.executable, "-u", "-W", "ignore", "-m", "narrativecast.embed.encode"]
        cmd += [
            "--units",
            f"units/{gpu}/{model}",
            "--out",
            "emb",
            "--models",
            model,
            "--kinds",
            kind,
        ]
        runs.append(subprocess.Popen(cmd, cwd=ROOT, env=env))
    codes = [r.wait() for r in runs]
    # Gói cả khi hỏng: tháng đã nhúng xong vẫn dùng lại được.
    tar = ["tar", "cf", str(OUT / "part.tar"), "-C", str(ROOT / "emb"), "."]
    if (ROOT / "emb").exists():
        subprocess.run(tar, check=True)
        (OUT / "part.tar").replace(OUT / "emb.tar")
    if any(codes):
        raise SystemExit(f"{job} hỏng, xem phần log phía trên")
print("XONG", flush=True)
