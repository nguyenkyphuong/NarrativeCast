"""Trang chấm tay tiếng Việt: 100 mục rút từ mẫu nghiệm thu lần 2, để người thật kiểm các mô hình.

Dùng: uv run python scripts/s4_hand_page.py  → data/interim/s4/cham_tay.html (mở bằng trình duyệt)
Không hiện nhãn của mô hình. Nút "Tải kết quả" lưu cham_tay.csv ngay trên máy; không gửi đi đâu.
"""

# ruff: noqa: E501
import json
from pathlib import Path

import numpy as np

from narrativecast.config import load_config
from narrativecast.narratives.space import folder

cfg = load_config()
source = folder(cfg) / "accept2_match"
rows = [
    json.loads(x) for f in sorted(source.glob("batch_*.jsonl")) for x in f.read_text().splitlines()
]
pick = np.random.default_rng(cfg["seed"]).choice(len(rows), 100, replace=False)
data = json.dumps([rows[k] for k in pick], ensure_ascii=False).replace("<", "\\u003c")
page = """<!doctype html><html lang="vi"><meta charset="utf-8"><title>Chấm tay narrative</title>
<meta name="viewport" content="width=device-width"><style>
body{font:17px/1.55 system-ui;max-width:760px;margin:24px auto;padding:0 16px;color:#111}
#claim{font-size:20px;font-weight:600;margin:4px 0 16px}#post{white-space:pre-wrap;border-top:1px
solid #ccc;padding-top:12px}button{font:inherit;padding:8px 14px;margin:0 6px 8px 0}
.on{background:#184f95;color:#fff}small{color:#555}</style>
<p id="n"></p><small>Mệnh đề</small><div id="claim"></div>
<div id="b"></div><small id="title"></small><div id="post"></div><script>
const D=__DATA__,K='s4_cham_tay',A=JSON.parse(localStorage.getItem(K)||'{}');let k=0;
const M={S:'1 · Bài khẳng định mệnh đề',O:'2 · Khẳng định điều ngược lại',D:'3 · Không khẳng định'};
const $=i=>document.getElementById(i);
function show(){const r=D[k];$('n').textContent=`Mục ${k+1}/${D.length}, đã chấm ${Object.keys(A).length}`;
$('claim').textContent=r.claim;$('title').textContent='Thread: '+(r.title||'');$('post').textContent=r.post;
$('b').replaceChildren(...Object.entries(M).map(([v,t])=>btn(t,()=>{A[r.i]=v;
localStorage.setItem(K,JSON.stringify(A));go(1)},A[r.i]===v)),btn('← Trước',()=>go(-1)),
btn('Sau →',()=>go(1)),btn('Tải kết quả',save));scrollTo(0,0)}
function btn(t,f,on){const b=document.createElement('button');b.textContent=t;b.onclick=f;
if(on)b.className='on';return b}
function go(d){k=Math.min(D.length-1,Math.max(0,k+d));show()}
function save(){const a=document.createElement('a');a.href=URL.createObjectURL(new Blob(
[Object.entries(A).map(x=>x.join(',')).join('\\n')+'\\n']));a.download='cham_tay.csv';a.click()}
onkeydown=e=>{const v={1:'S',2:'O',3:'D'}[e.key];if(v){A[D[k].i]=v;
localStorage.setItem(K,JSON.stringify(A));go(1)}if(e.key==='ArrowLeft')go(-1);if(e.key==='ArrowRight')go(1)};
show()</script></html>"""
out = Path(folder(cfg)) / "cham_tay.html"
out.write_text(page.replace("__DATA__", data))
print(out)
