"""Chấm nốt bộ gán thứ hai (phi-4) trên Kaggle rồi chấm lại H1 → reports/tables/s6_second.md

Chạy lại được: phần đã kéo về thì bỏ qua. Dùng: .venv/bin/python scripts/s6_second.py [số giờ chờ]
NC_ELSEWHERE="2 3": các phần đang chấm ở Colab (scripts/s6_colab.sh),
không gửi Kaggle.
"""

import os
import signal
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).parents[1]
D = ROOT / "data/interim/s6/second_opinion"
MODEL = "microsoft/phi-4@187ef0342fff0eb3333be9f00389385e95ef0b61"
PARTS, ROOM, CRASHES = range(4), 2, 3  # tối đa 2 phiên GPU cùng lúc; mỗi phần hỏng tối đa 3 lần

ELSEWHERE = {int(k) for k in os.environ.get("NC_ELSEWHERE", "").split()}


def say(*words) -> None:
    print(time.strftime("%d/%m %H:%M"), *words, flush=True)


def kaggle(k: int, *args: str, limit: int = 120) -> tuple[bool, str]:
    """(thành công, dòng cuối); quá giờ thì giết cả nhóm tiến trình."""
    env = os.environ | {"NC_BITS": "4", "NC_SLUG": f"nc-s6-second-{k}"}
    p = subprocess.Popen(
        ["bash", "scripts/s4_kaggle.sh", *args], cwd=ROOT, env=env, text=True,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, start_new_session=True,
    )  # fmt: skip
    try:
        out = p.communicate(timeout=limit)[0]
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, signal.SIGKILL)
        p.communicate()
        return False, "quá giờ"
    return p.returncode == 0, (out.strip().splitlines() or [""])[-1][:200]


def state(k: int) -> str:
    if (D / f"out_{k}/phi-4.parquet").exists():
        return "xong"
    if k in ELSEWHERE:
        return "ở Colab"
    text = kaggle(k, "status")[1]
    for word, name in {
        "RUNNING": "chạy", "QUEUED": "chạy", "COMPLETE": "kéo", "ERROR": "hỏng",
        "CANCEL": "hỏng", "Cannot access": "chưa gửi",
    }.items():  # fmt: skip
        if word in text:
            return name
    return "không rõ"


def main(hours: float) -> None:
    end, crashes, sent, last = time.time() + hours * 3600, [0] * 4, set(), None
    while time.time() < end:
        now = [state(k) for k in PARTS]
        for k in PARTS:
            if now[k] == "kéo" and kaggle(k, "pull", str(D / f"out_{k}"), limit=600)[0]:
                now[k] = state(k)
        if now != last:
            say(now)
            last = now
        if all(s == "xong" for s in now):
            break
        busy = sum(s in ("chạy", "không rõ") for s in now)
        for k in PARTS:
            # "Cannot access" của phần đã gửi chỉ là lỗi thoáng qua: không gửi đè.
            fresh = now[k] == "chưa gửi" and k not in sent and k >= 2
            again = now[k] == "hỏng" and crashes[k] < CRASHES
            if busy < ROOM and (fresh or again):
                ok, text = kaggle(k, "push", str(D / f"todo_test_{k}.parquet"), MODEL, limit=900)
                ok = ok and "error" not in text.lower()
                say(f"gửi phần {k}:", "được" if ok else "chưa được, sẽ thử lại", text)
                if ok:
                    busy, sent = busy + 1, sent | {k}
                    crashes[k] += again
        if max(crashes) >= CRASHES and "hỏng" in now:
            raise SystemExit("Error: một phần hỏng quá số lần cho phép, xem log trên Kaggle")
        time.sleep(300)
    else:
        raise SystemExit("Error: hết giờ; chạy lại script này")
    parts = [str(D / f"out_{k}/phi-4.parquet") for k in PARTS]
    package = "narrativecast.forecast"
    for args in ([f"{package}.second_opinion", "add", "test", "phi4", *parts],
                 [f"{package}.verdict", "second"]):  # fmt: skip
        subprocess.run([sys.executable, "-m", *args], cwd=ROOT, check=True)
    say("XONG")


if __name__ == "__main__":
    main(float(sys.argv[1]) if len(sys.argv) > 1 else 20)
