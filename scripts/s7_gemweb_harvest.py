"""Gom câu trả lời trang Gemini ("batch_0300.0|1:163;8:64~") từ nhật ký phiên → data/interim/s7/gemweb.txt.

Dấu ~ khép mỗi phần, nên phần bị cắt giữa chừng không khớp và bị bỏ.
"""

import json
import re
from pathlib import Path

logs = Path.home() / ".claude/projects/-Users-phuong-Projects-narrativecast"
log = max(logs.glob("*.jsonl"), key=lambda p: p.stat().st_mtime)
path = Path("data/interim/s7/gemweb.txt")
got = dict(x.split("|") for x in path.read_text().split()) if path.exists() else {}
for line in log.read_text().splitlines():
    if '"tool_result"' not in line or "~" not in line:
        continue
    for b in (json.loads(line).get("message") or {}).get("content") or []:
        if isinstance(b, dict) and b.get("type") == "tool_result":
            for k, v in re.findall(r"(batch_\d{4}\.\d)\|([\d:,;]*)~", json.dumps(b["content"])):
                got.setdefault(k, v)
path.write_text("\n".join(f"{k}|{v}" for k, v in sorted(got.items())) + "\n")
print(len(got), "phần")
