"""Tải Hacker News về `data/raw/`, băm tác giả ngay khi tải.

Nguồn chính là `open-index/hacker-news` ở một revision cố định, vốn là bản sao của API chính thức.
Phần sau revision đó và các dải id mà kho này bỏ sót được lấy thẳng từ API chính thức của Hacker News.

Các cột score, descendants, kids không bao giờ được tải. `dead` và `deleted` là trạng thái lúc
thu thập nên chỉ ghi vào `data/audit/`, tách khỏi dữ liệu mà pipeline đọc.
"""

from __future__ import annotations

import argparse
import hashlib
import hmac
import io
import json
import os
import secrets
import time
from collections.abc import Iterable
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import polars as pl
import requests

from narrativecast.config import ROOT, load_config

RAW_COLUMNS = ["id", "type", "t", "author", "parent", "title", "text", "url"]
FIREBASE_URL = "https://hacker-news.firebaseio.com/v0/item/{}.json"
USER_AGENT = "narrativecast-student-project"
CONNECTIONS = 96
CHUNK = 20_000


def author_key(path: Path) -> bytes:
    """Đọc khóa băm; tạo mới nếu chưa có. File nằm trong data/ nên không bao giờ được commit."""
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(secrets.token_hex(32))
        path.chmod(0o600)
    return bytes.fromhex(path.read_text().strip())


def hash_authors(names: pl.Series, key: bytes) -> pl.Series:
    """HMAC-SHA256 cắt 64 bit; tên rỗng (bài đã xóa) thành null."""
    table = {
        n: hmac.new(key, n.encode(), hashlib.sha256).hexdigest()[:16]
        for n in names.unique().to_list()
        if n
    }
    return names.replace_strict(table, default=None, return_dtype=pl.String).alias("author")


def months(start: str, end: str) -> list[str]:
    """Các tháng YYYY-MM từ start đến end, gồm cả hai đầu."""
    y, m = map(int, start.split("-"))
    out = []
    while (s := f"{y}-{m:02d}") <= end:
        out.append(s)
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


def fetch_huggingface(month: str, repo: str, revision: str) -> pl.DataFrame:
    """Tải cả file rồi đối chiếu SHA-256 với mã do Hugging Face công bố cho revision đó."""
    path = f"data/{month[:4]}/{month}.parquet"
    url = f"https://huggingface.co/datasets/{repo}/resolve/{revision}/{path}"
    for attempt in range(6):
        try:
            head = requests.head(url, timeout=60, allow_redirects=False)
            expected = head.headers["x-linked-etag"].strip('"')
            body = requests.get(url, timeout=300, headers={"User-Agent": USER_AGENT}).content
            if hashlib.sha256(body).hexdigest() == expected:
                break
        except (requests.RequestException, KeyError):
            pass
        time.sleep(2**attempt)
    else:
        raise RuntimeError(f"Không tải được {path} đúng mã băm")
    return (
        pl.scan_parquet(io.BytesIO(body))
        .filter(pl.col("type").is_in([1, 2]))
        .select(
            pl.col("id").cast(pl.Int64),
            pl.col("type").cast(pl.Int8),
            t=pl.col("time").dt.epoch("s"),
            by=pl.col("by").fill_null(""),
            parent=pl.col("parent").cast(pl.Int64).fill_null(0),
            title=pl.col("title").fill_null(""),
            text=pl.col("text").fill_null(""),
            url=pl.col("url").fill_null(""),
            dead=pl.col("dead").cast(pl.Int8).fill_null(0),
            deleted=pl.col("deleted").cast(pl.Int8).fill_null(0),
        )
        .collect()
    )


def fetch_firebase(ids: Iterable[int]) -> pl.DataFrame:
    """Tải từng mục từ API chính thức (tài liệu API ghi rõ hiện không giới hạn tốc độ)."""
    session = requests.Session()
    session.mount("https://", requests.adapters.HTTPAdapter(pool_maxsize=CONNECTIONS))

    def one(i: int) -> dict | None:
        for attempt in range(6):
            try:
                r = session.get(FIREBASE_URL.format(i), timeout=30)
                r.raise_for_status()
                return r.json()
            except (requests.RequestException, ValueError):
                time.sleep(2**attempt)
        raise RuntimeError(f"Không tải được item {i}")

    with ThreadPoolExecutor(CONNECTIONS) as pool:
        items = list(pool.map(one, ids))
    kind = {"story": 1, "comment": 2}
    rows = [
        {
            "id": x["id"],
            "type": kind[x["type"]],
            "t": x["time"],
            "by": x.get("by", ""),
            "parent": x.get("parent", 0),
            "title": x.get("title", ""),
            "text": x.get("text", ""),
            "url": x.get("url", ""),
            "dead": int(x.get("dead", False)),
            "deleted": int(x.get("deleted", False)),
        }
        for x in items
        if x and x.get("type") in kind and x.get("time")
    ]
    small = {"type": pl.Int8, "dead": pl.Int8, "deleted": pl.Int8}
    return pl.DataFrame(rows, schema_overrides=small)


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while block := f.read(1 << 20):
            h.update(block)
    return h.hexdigest()


def content_hash(df: pl.DataFrame) -> str:
    """Mã băm nội dung, không phụ thuộc khóa băm tác giả hay phiên bản ghi Parquet."""
    h = hashlib.sha256()
    for row in df.sort("id").select("id", "type", "t", "parent", "title", "text").iter_rows():
        h.update(repr(row).encode())
    return h.hexdigest()


def save(df: pl.DataFrame, name: str, raw: Path, audit: Path, key: bytes, source: str) -> dict:
    """Ghi dữ liệu đã băm tác giả và phần kiểm toán riêng; trả về dòng manifest."""
    df = df.with_columns(pl.col("by").fill_null("")).unique("id").sort("id")
    df = df.with_columns(hash_authors(df["by"], key))
    status = df.select("id", "dead", "deleted")
    out = raw / f"{name}.parquet"
    tmp = out.with_suffix(".tmp")
    df.select(RAW_COLUMNS).write_parquet(tmp, compression="zstd")
    status.write_parquet(audit / f"{name}.parquet")
    os.replace(tmp, out)
    return {
        "name": name,
        "source": source,
        "rows": len(df),
        "t_min": df["t"].min(),
        "t_max": df["t"].max(),
        "content_sha256": content_hash(df),
        "file_sha256": _sha256(out),
    }


def run(only: list[str] | None = None, workers: int = 5) -> None:
    cfg = load_config()
    d = cfg["data"]
    raw, audit = Path(cfg["paths"]["raw"]), Path(cfg["paths"]["audit"])
    raw.mkdir(parents=True, exist_ok=True)
    audit.mkdir(parents=True, exist_ok=True)
    key = author_key(Path(cfg["paths"]["author_key"]))
    end = d["end_epoch"]
    rows_dir = raw / "manifest"
    rows_dir.mkdir(exist_ok=True)

    def finish(name: str, df: pl.DataFrame, src: str) -> None:
        row = save(df.filter(pl.col("t") < end), name, raw, audit, key, src)
        (rows_dir / f"{name}.json").write_text(json.dumps(row))
        print(name, src, row["rows"], flush=True)

    def month_job(month: str) -> None:
        finish(month, fetch_huggingface(month, d["hf_repo"], d["hf_revision"]), "huggingface")

    def range_job(name: str, a: int, b: int) -> None:
        finish(name, fetch_firebase(range(a, b + 1)), "firebase")

    def todo(name: str) -> bool:
        return (only is None or name in only) and not (rows_dir / f"{name}.json").exists()

    with ThreadPoolExecutor(workers) as pool:
        names = [m for m in months(d["first_month"], d["hf_last_month"]) if todo(m)]
        list(pool.map(month_job, names))

    # Các dải id chạy tuần tự: mỗi dải đã dùng hết số kết nối cho phép.
    ranges = [(f"gap-{a}", a, b) for a, b in d["gaps"]]
    a, last = d["live_ids"]
    ranges += [(f"live-{i}", i, min(i + CHUNK - 1, last)) for i in range(a, last + 1, CHUNK)]
    for name, a, b in ranges:
        if todo(name):
            range_job(name, a, b)

    rows = [json.loads(p.read_text()) for p in sorted(rows_dir.glob("*.json"))]
    manifest = {"hf_repo": d["hf_repo"], "hf_revision": d["hf_revision"], "files": rows}
    (ROOT / d["manifest"]).write_text(json.dumps(manifest, indent=1) + "\n")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("names", nargs="*", help="chỉ tải các tháng hoặc dải này")
    ap.add_argument("--workers", type=int, default=5)
    a = ap.parse_args()
    run(a.names or None, a.workers)
