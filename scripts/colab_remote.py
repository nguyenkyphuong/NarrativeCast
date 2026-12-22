"""Phần chạy trong kernel Colab, do scripts/run_colab.sh gửi qua `colab exec -f`. Không chạy tay.

Việc cần làm nằm ở biến môi trường NC_ACTION. Dòng bắt đầu bằng @@ là để script trên máy đọc.
"""

import hashlib
import os
import subprocess
import sys
import tarfile
import time
from pathlib import Path

WORK = Path("/content/narrativecast")
IO = Path("/content/nc_io")
LOG, EXIT, MARK = IO / "job.log", IO / "job.exit", IO / "synced_at"
CHUNK = 32 * 2**20


def prepare():
    IO.mkdir(exist_ok=True)
    WORK.mkdir(exist_ok=True)


def unpack():
    data = b"".join(p.read_bytes() for p in sorted(IO.glob("up.part-*")))
    if hashlib.sha256(data).hexdigest() != os.environ["NC_SHA"]:
        sys.exit("Gói upload sai mã băm")
    archive = IO / "up.tgz"
    archive.write_bytes(data)
    with tarfile.open(archive) as tar:
        tar.extractall(WORK, filter="data")
    for p in [archive, *IO.glob("up.part-*")]:
        p.unlink()
    MARK.write_text(str(time.time()))  # chỉ file sinh ra sau lúc này mới được tải về


def start():
    # Chạy tách khỏi kernel: mất kết nối giữa chừng không làm dừng việc.
    job = WORK / os.environ["NC_JOB"]
    cmd = f"bash {job} > {LOG} 2>&1; echo $? > {EXIT}.tmp; mv {EXIT}.tmp {EXIT}"
    subprocess.Popen(["bash", "-c", cmd], cwd=WORK, start_new_session=True)


def poll():
    state = f"exit:{EXIT.read_text().strip()}" if EXIT.exists() else "running"
    offset = int(os.environ["NC_OFFSET"])
    data = b""
    if LOG.exists():
        with LOG.open("rb") as f:
            f.seek(offset)
            data = f.read()
    print(data[-200_000:].decode("utf-8", "replace"))
    print(f"@@OFFSET {offset + len(data)}")
    print(f"@@STATE {state}")


def pack():
    since, now = float(MARK.read_text()), time.time()
    files = []
    for out in os.environ["NC_OUTPUTS"].split("\n"):
        root = WORK / out
        found = [root] if root.is_file() else root.rglob("*")
        files += [p for p in found if p.is_file() and p.suffix != ".tmp"]
    # Lùi 2 giây để không sót file ghi đúng lúc đồng bộ lần trước; tải thừa thì vô hại.
    files = [p for p in files if p.stat().st_mtime > since - 2]
    for p in IO.glob("down.*"):
        p.unlink()
    archive = IO / "down.tgz"
    with tarfile.open(archive, "w:gz", compresslevel=1) as tar:
        for p in files:
            tar.add(p, arcname=p.relative_to(WORK))
    digest, n = hashlib.sha256(), 0
    with archive.open("rb") as f:
        while block := f.read(CHUNK):
            digest.update(block)
            (IO / f"down.part-{n:04d}").write_bytes(block)
            n += 1
    archive.unlink()
    (IO / "synced_next").write_text(str(now))
    print(f"@@PACK {len(files)} {n} {digest.hexdigest()}")


def ack():
    (IO / "synced_next").replace(MARK)
    for p in IO.glob("down.*"):
        p.unlink()


{"prepare": prepare, "unpack": unpack, "start": start, "poll": poll, "pack": pack, "ack": ack}[
    os.environ["NC_ACTION"]
]()
