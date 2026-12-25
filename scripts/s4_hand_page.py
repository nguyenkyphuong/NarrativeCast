"""Trang chấm tay tiếng Việt: 100 mục rút từ mẫu nghiệm thu lần 2, để người thật kiểm các mô hình.

Dùng: uv run python scripts/s4_hand_page.py  → data/interim/s4/cham_tay.html (mở bằng trình duyệt)
Bản dịch lấy từ cham_tay_vi.json (GPT-6.2 Astra dịch, không thấy nhãn nào); luôn kèm bản gốc.
Không hiện nhãn của mô hình. Nút "Tải kết quả" lưu cham_tay.csv ngay trên máy; không gửi đi đâu.
"""

# ruff: noqa: E501
import json

import numpy as np

from narrativecast.config import load_config
from narrativecast.narratives.space import folder

cfg = load_config()
source = folder(cfg) / "accept2_match"
rows = [
    json.loads(x) for f in sorted(source.glob("batch_*.jsonl")) for x in f.read_text().splitlines()
]
pick = np.random.default_rng(cfg["seed"]).choice(len(rows), 100, replace=False)
vi = json.loads((folder(cfg) / "cham_tay_vi.json").read_text())
items = [
    rows[k] | {"vi": vi["posts"][str(rows[k]["i"])], "claim_vi": vi["claims"][rows[k]["claim"]]}
    for k in pick
]
data = json.dumps(items, ensure_ascii=False).replace("<", "\\u003c")
page = """<!doctype html><html lang="vi"><meta charset="utf-8"><title>Chấm tay narrative</title>
<meta name="viewport" content="width=device-width"><style>
body{font:17px/1.6 system-ui;max-width:760px;margin:24px auto;padding:0 16px;color:#111;background:#fff}
#claim{font-size:21px;font-weight:600;margin:2px 0}#post,#goc{white-space:pre-wrap}
#post{border-top:1px solid #ccc;margin-top:12px;padding-top:12px}
button{font:inherit;padding:8px 14px;margin:0 6px 8px 0;cursor:pointer}
.on{background:#184f95;color:#fff}small,.en{color:#555}.en{font-size:15px;margin-bottom:14px}
details{border:1px solid #ccc;border-radius:6px;padding:8px 14px;margin:14px 0}summary{cursor:pointer;font-weight:600}
table{border-collapse:collapse;width:100%;font-size:15px}td,th{border-top:1px solid #ddd;padding:6px 8px;text-align:left;vertical-align:top}</style>
<details id="hd" open><summary>Hướng dẫn chấm (bấm để mở hoặc đóng)</summary>
<p>Mỗi mục có một <b>mệnh đề</b> và một <b>bài viết</b> trên Hacker News. Câu hỏi duy nhất: <b>người viết bài có khẳng định mệnh đề đó không?</b> Không hỏi bạn có đồng ý với họ hay không.</p>
<table><tr><th>Phím</th><th>Chọn khi</th></tr>
<tr><td><b>1</b> · Khẳng định</td><td>Người viết nói đúng ý đó, hoặc rõ ràng ủng hộ. Không cần trùng từ ngữ hay ví dụ; bài có thể nói thêm chuyện khác.</td></tr>
<tr><td><b>2</b> · Ngược lại</td><td>Người viết nói điều trái hẳn, hoặc rõ ràng phản đối mệnh đề.</td></tr>
<tr><td><b>3</b> · Không khẳng định</td><td>Còn lại: cùng chủ đề nhưng nói ý khác, chỉ hỏi, hoặc chỉ nhắc tới mà không tỏ thái độ.</td></tr></table>
<p><b>Ví dụ</b> với mệnh đề "AI giúp tôi viết code nhanh hơn" (ví dụ tự đặt, không nằm trong 100 mục):</p>
<table><tr><td>"Việc trước mất cả buổi, giờ có Copilot tôi làm trong nửa tiếng."</td><td><b>1</b></td></tr>
<tr><td>"Tôi mất thời gian sửa code AI còn lâu hơn tự viết."</td><td><b>2</b></td></tr>
<tr><td>"Copilot giá bao nhiêu một tháng vậy?"</td><td><b>3</b></td></tr>
<tr><td>"Code AI viết hay có lỗ hổng bảo mật."</td><td><b>3</b>: nói về chất lượng, không nói về tốc độ</td></tr></table>
<p><b>Khi phân vân</b></p><ul>
<li>Giữa 1 và 3: chỉ chọn 1 nếu người viết đọc mệnh đề sẽ nói "đúng, đó là điều tôi vừa nói".</li>
<li>Vừa khen vừa chê: chọn theo ý chính của bài.</li>
<li>Mệnh đề có hai ý chính: chọn 1 khi bài khẳng định cả hai; chọn 2 khi bài bác bỏ rõ một ý; chọn 3 khi bài chỉ nói một ý và không nhắc ý kia.</li>
<li>Câu trích lời người khác không tính là lời người viết. Để ý câu mỉa mai.</li>
<li>Tiêu đề thread chỉ để hiểu ngữ cảnh, không phải thứ cần chấm.</li>
<li>Bản dịch do máy làm. Câu nào khó hiểu thì mở "Bản gốc tiếng Anh" ở cuối bài.</li></ul>
<p>Phím <b>1 2 3</b> để chấm và sang mục sau, <b>← →</b> để lùi hoặc tiến. Bài làm tự lưu trong trình duyệt này, nghỉ giữa chừng được. Chấm theo ý mình, đừng hỏi AI, vì mục đích là so người với AI. Xong bấm <b>Tải kết quả</b> rồi báo Claude.</p></details>
<p id="n"></p><small>Mệnh đề</small><div id="claim"></div><div class="en" id="claim_en"></div>
<div id="b"></div><small id="title"></small><div id="post"></div>
<details><summary>Bản gốc tiếng Anh</summary><div class="en" id="title_en"></div><div id="goc"></div></details><script>
const D=__DATA__,K='s4_cham_tay',A=JSON.parse(localStorage.getItem(K)||'{}');let k=0;
const M={S:'1 · Khẳng định',O:'2 · Ngược lại',D:'3 · Không khẳng định'};
const $=i=>document.getElementById(i),put=(i,t)=>$(i).textContent=t;
function show(){const r=D[k];put('n',`Mục ${k+1}/${D.length}, đã chấm ${Object.keys(A).length}`);
put('claim',r.claim_vi);put('claim_en',r.claim);put('title','Thread: '+(r.vi.title||'(không có tiêu đề)'));
put('post',r.vi.post);put('title_en',r.title||'');put('goc',r.post);
$('b').replaceChildren(...Object.entries(M).map(([v,t])=>btn(t,()=>mark(v),A[r.i]===v)),
btn('← Trước',()=>go(-1)),btn('Sau →',()=>go(1)),btn('Tải kết quả',save))}
function mark(v){A[D[k].i]=v;localStorage.setItem(K,JSON.stringify(A));$('hd').open=false;go(1)}
function btn(t,f,on){const b=document.createElement('button');b.textContent=t;b.onclick=f;
if(on)b.className='on';return b}
function go(d){k=Math.min(D.length-1,Math.max(0,k+d));show();$('n').scrollIntoView()}
function save(){const a=document.createElement('a');a.href=URL.createObjectURL(new Blob(
[Object.entries(A).map(x=>x.join(',')).join('\\n')+'\\n']));a.download='cham_tay.csv';a.click()}
onkeydown=e=>{const v={1:'S',2:'O',3:'D'}[e.key];if(v)mark(v);
if(e.key==='ArrowLeft')go(-1);if(e.key==='ArrowRight')go(1)};
k=Math.max(0,D.findIndex(r=>!A[r.i]));if(Object.keys(A).length)$('hd').open=false;show()</script></html>"""
out = folder(cfg) / "cham_tay.html"
out.write_text(page.replace("__DATA__", data))
print(out)
