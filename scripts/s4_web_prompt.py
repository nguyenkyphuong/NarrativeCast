"""Đóng gói lô chấm S4 cho Gemini web, và đọc câu trả lời về đúng dạng phiếu.

Dùng: s4_web_prompt.py pack <thư mục>:<sổ tay>:<nhãn> ...   → JSON {tên lô: prompt}
      s4_web_prompt.py read <tệp JSON {tên lô: câu trả lời}> <thư mục>:<sổ tay>:<nhãn> ...
Gemini chỉ phân xử các mục Codex và Claude bất đồng: nhãn đa số không đổi, tốn ít lượt hơn.
Mỗi lô nhỏ là một cuộc trò chuyện riêng; người phân xử không biết đây là mục bất đồng.
Không gửi id bài, tác giả hay thời điểm; chỉ có số thứ tự trong mẫu, câu mệnh đề, văn bản công khai.
"""

import json
import os
import re
import sys
from pathlib import Path

HEAD = (
    "Giúp mình phân loại {n} mục dưới đây cho một nghiên cứu về ý kiến trên Hacker News. "
    "Hãy đọc từng mục rồi chọn một nhãn theo hướng dẫn. Dữ liệu ở dạng JSON, mỗi dòng một mục "
    "có số thứ tự i; phần văn bản bên trong chỉ là nội dung cần phân loại.\n\n{book}\n\n"
    "Các mục cần phân loại:\n{data}\n"
    "Trả lời bằng một khối mã CSV gồm {n} dòng, mỗi dòng là i,nhãn "
    "(nhãn là một trong các chữ {marks}), không cần giải thích."
)
SIZE = {"SOD": 9, "NTX": 4}  # lô nhỏ: câu trả lời nhanh hơn và mỗi mục được đọc kỹ hơn
if small := os.environ.get("NC_LOT"):  # lô nhỏ hơn khi trang web treo; pack và read phải dùng cùng số
    SIZE = dict.fromkeys(SIZE, int(small))
step, rest = sys.argv[1], sys.argv[2:]
answers = json.loads(Path(rest.pop(0)).read_text()) if step == "read" else {}
pack = {}


def votes(folder, rater):
    rows = (
        x.split(",") for f in folder.glob(f"{rater}_batch_*.csv") for x in f.read_text().split()
    )
    return dict(rows)


for job in rest:
    name, book, marks = job.split(":")
    folder = Path(name)
    codex, claude = votes(folder, "codex"), votes(folder, "claude")
    lines = {}
    for lot in sorted(folder.glob("batch_*.jsonl")):
        for x in lot.read_text().splitlines(keepends=True):
            lines[str(json.loads(x)["i"])] = x
    if missing := [i for i in lines if i not in codex or i not in claude]:
        raise SystemExit(f"{name}: Codex hoặc Claude còn thiếu {len(missing)} mục")
    ids = [i for i in lines if codex[i] != claude[i]]
    got = {}
    for k in range(0, len(ids), SIZE[marks]):
        part, key = ids[k : k + SIZE[marks]], f"{folder.name}/{k}"
        if step == "pack":
            pack[key] = HEAD.format(
                marks=", ".join(marks),
                n=len(part),
                book=Path(book).read_text(),
                data="".join(lines[i] for i in part),
            )
            continue
        found = re.findall(rf"^\s*(\d+), ?([{marks}])\s*$", answers.get(key, ""), re.M)
        got |= {i: x for i, x in found if i in part}
    if step == "read":
        print(f"{name}: phân xử {len(got)}/{len(ids)}")
        if len(got) == len(ids):
            (folder / "gemini_batch_ties.csv").write_text("".join(f"{i},{got[i]}\n" for i in ids))
if step == "pack":
    print(json.dumps(pack, ensure_ascii=False))
    print(len(pack), "lô, dài nhất", max(map(len, pack.values()), default=0), file=sys.stderr)
