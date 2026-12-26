"""Tải bài Hacker News đăng sau kho đã khóa, vào data/registered/ (không đụng data/raw).

python scripts/s8_fetch.py <ngày cuối, không gồm, YYYY-MM-DD>
Chạy lại được: dải đã tải thì bỏ qua. Ngày cuối phải đã qua hết theo giờ UTC.
"""

import json
import sys
import time
from datetime import UTC, date, datetime
from pathlib import Path

import requests

from narrativecast.config import load_config
from narrativecast.data.download import FIREBASE_URL, author_key, fetch_firebase, save

SIZE = 10_000
cfg = load_config()
OUT = Path("data/registered")


def main(day: str) -> None:
    d = date.fromisoformat(day)
    end = int(datetime(d.year, d.month, d.day, tzinfo=UTC).timestamp())
    if time.time() < end:
        raise SystemExit("ngày cuối chưa qua hết")
    top = requests.get(FIREBASE_URL.replace("item/{}", "maxitem"), timeout=30).json()
    key = author_key(Path(cfg["paths"]["author_key"]))
    raw, audit = OUT / "raw", OUT / "audit"
    raw.mkdir(parents=True, exist_ok=True)
    audit.mkdir(parents=True, exist_ok=True)
    a = cfg["data"]["live_ids"][1] + 1
    while a <= top:
        b = min(a + SIZE - 1, top)
        name = f"live-{a}"
        done = raw / f"{name}.json"
        if done.exists() and json.loads(done.read_text())["last"] == a + SIZE - 1:
            a += SIZE
            continue
        df = fetch_firebase(range(a, b + 1))  # dải cuối còn dở thì lần sau tải lại
        row = save(df, name, raw, audit, key, "firebase") | {"last": b}
        done.write_text(json.dumps(row))
        print(name, row["rows"], datetime.fromtimestamp(row["t_max"], UTC), flush=True)
        if df["t"].min() >= end:
            break
        a += SIZE
    print("XONG")


if __name__ == "__main__":
    main(sys.argv[1])
