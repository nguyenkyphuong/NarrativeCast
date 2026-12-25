"""Lấy câu trả lời AI Studio từ nhật ký phiên Claude Code → s7_web.py save. Dùng: s7_web_harvest.py test|val

Chỉ nhận chuỗi "batch_XXXX|..." kết thúc bằng khoảng trắng, dấu nháy hay hết chuỗi (chuỗi bị cắt thì bỏ).
"""

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

logs = Path.home() / ".claude/projects/-Users-phuong-Projects-narrativecast"
log = max(logs.glob("*.jsonl"), key=lambda p: p.stat().st_mtime)
got = {}
for line in log.read_text().splitlines():
    if "batch_" not in line or '"tool_result"' not in line:
        continue
    d = json.loads(line)
    for b in (d.get("message") or {}).get("content") or []:
        if isinstance(b, dict) and b.get("type") == "tool_result":
            text = b["content"] if isinstance(b["content"], str) else "\n".join(
                x.get("text", "") for x in b["content"] if isinstance(x, dict))  # fmt: skip
            for lot, said in re.findall(r"(batch_\d{4})\|((?:\d+:[\d,]+;?)*)(?=\s|$|\"|\[java)", text):
                got.setdefault(lot, said)
with tempfile.NamedTemporaryFile("w", suffix=".txt") as f:
    f.write("\n".join(f"{k}|{v}" for k, v in got.items()))
    f.flush()
    subprocess.run([sys.executable, "scripts/s7_web.py", "save", sys.argv[1], f.name], check=True)
