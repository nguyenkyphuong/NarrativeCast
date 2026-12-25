"""Đọc mở qua trang Gemini, chế độ Neon + Trung bình, chia mỗi lô thành phần 10 bài (docs/07_arbiter.md §6.10).

python scripts/s7_gemweb.py check   # so với chính Gemini qua Antigravity trên lô đã đọc
python scripts/s7_gemweb.py save    # ghi lô đủ phần và chưa ai đọc, vào tệp của người đọc Gemini
Đọc data/interim/s7/gemweb.txt: mỗi dòng "batch_0054.0|4:99;6:134" (số bài trong phần, bài trống được bỏ).
"""

import json
import sys
from collections import defaultdict
from pathlib import Path

import s7_read_open as ro
from s7_arbiter import READERS, folder

SIZE = 10
out, name = folder("test"), READERS["gemini"][1]
parts = defaultdict(dict)
for line in Path("data/interim/s7/gemweb.txt").read_text().split():
    key, said = line.split("|")
    lot, k = key.split(".")
    parts[lot][int(k)] = {int(a): b for a, b in (x.split(":") for x in said.split(";") if x)}
both, ours, theirs, posts, new = 0, 0, 0, 0, 0
for lot, got in sorted(parts.items()):
    body = json.loads((out / f"{lot}.json").read_text())
    n, m = len(body["posts"]), len(body["claims"])
    full = {k * SIZE + a: b for k, p in got.items() for a, b in p.items()}
    lines = "\n".join(f"{i + 1}: {full.get(i + 1, '-')}" for i in range(n))
    ids = ro.parse(lines, n, m)
    if ids is None:
        print("sai", lot)
        continue
    rows = [[p, [body["claims"][x] for x in dict.fromkeys(ids[i + 1])]] for i, p in enumerate(body["posts"])]
    path = out / f"{name}__{lot}.json"
    if sys.argv[1] == "check" and path.exists():
        old = {p: set(x) for p, x in json.loads(path.read_text())["rows"]}
        for i, (p, x) in enumerate(rows):
            if i // SIZE in got:
                posts, both = posts + 1, both + len(set(x) & old[p])
                ours, theirs = ours + len(set(x)), theirs + len(old[p])
    elif sys.argv[1] == "save" and len(got) == -(-n // SIZE) and not list(out.glob(f"*__{lot}.json")):
        path.write_text(json.dumps({"rows": rows, "via": "gemini-web"}))
        new += 1
if sys.argv[1] == "check":
    print(f"{posts} bài; cặp web {ours}, Antigravity {theirs}, chung {both}; F1 {2 * both / max(ours + theirs, 1):.2f}")
else:
    print("ghi", new, "lô")
