"""Đọc mở qua trang Google AI Studio (docs/07_arbiter.md §6.5), cùng prompt và cùng model.

python scripts/s7_web.py pack test|val <số lô>   # gói các lô cuối chưa đọc → data/interim/s7/web_<stage>.json
python scripts/s7_web.py save test|val <tệp>     # tệp: mỗi dòng "tên lô|bài:mệnh đề,mệnh đề;..." (bài trống được bỏ)
Trang trả đủ 40 dòng thì đoạn mã trong trang mới rút gọn; lô thiếu dòng không được ghi.
"""

import json
import sys
from pathlib import Path

import s7_read_open as ro
from s7_arbiter import READERS, folder

step, stage, arg = sys.argv[1:]
out, name = folder(stage), READERS["gemini"][1]
if step == "pack":
    left = [b for b in sorted(out.glob("batch_*.json"), reverse=True)
            if not (out / f"{name}__{b.name}").exists()][: int(arg)]  # fmt: skip
    lots = [json.loads(b.read_text()) for b in left]
    pack = [{"name": b.stem, "n": len(d["posts"]), "m": len(d["claims"]), "prompt": d["prompt"]}
            for b, d in zip(left, lots, strict=True)]  # fmt: skip
    path = Path(f"data/interim/s7/web_{stage}.json")
    path.write_text(json.dumps(pack, ensure_ascii=False))
    print(len(pack), "lô", path.stat().st_size // 1000, "KB")
else:
    new = 0
    for line in Path(arg).read_text().split():
        lot, said = line.split("|")
        body = json.loads((out / f"{lot}.json").read_text())
        full = {k + 1: "-" for k in range(len(body["posts"]))}
        full |= {int(k): v for k, v in (x.split(":") for x in said.split(";") if x)}
        got = ro.parse("\n".join(f"{k}: {v}" for k, v in full.items()), len(body["posts"]), len(body["claims"]))  # noqa: E501
        path = out / f"{name}__{lot}.json"
        if got is None:
            print("sai", lot)
        elif not path.exists():
            rows = [[p, [body["claims"][x] for x in dict.fromkeys(got[k + 1])]]
                    for k, p in enumerate(body["posts"])]  # fmt: skip
            path.write_text(json.dumps({"rows": rows, "via": "aistudio"}))
            new += 1
    print("ghi", new, "lô")
