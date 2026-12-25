# S4 — Người chấm so với mô hình (100 mục)

Một người (tác giả đồ án) chấm trên bản dịch máy kèm bản gốc, không thấy nhãn của mô hình. Mẫu rút
ngẫu nhiên từ 400 mục nghiệm thu lần 2 (chỉ train). Phiếu gốc giữ nguyên, không sửa sau khi so.

| Bên chấm | Bài khớp đúng mệnh đề | KTC 95% (theo narrative) |
|---|---|---|
| Người | 0.94 | 0.89–1.00 |
| Đa số mô hình | 0.95 | 0.90–0.98 |
| Codex | 0.96 | 0.92–1.00 |
| Claude | 0.94 | 0.89–0.99 |

| Cặp | Trùng nhau | κ |
|---|---|---|
| human–majority | 0.93 | 0.33 |
| human–codex | 0.94 | 0.37 |
| human–claude | 0.94 | 0.47 |
| codex–claude | 0.94 | 0.37 |

Bảng chéo người / đa số mô hình: S/S: 91; D/S: 4; S/D: 3; D/D: 2

| Mục lệch | Người | Codex | Claude | Đa số | Mệnh đề |
|---|---|---|---|---|---|
| 15 | S | D | S | D | AI helps write code but makes errors |
| 95 | D | S | S | S | AI-generated code is unreliable and often fails to compile or solve the problem |
| 131 | D | S | D | S | AI-generated code is unreliable and often fails to compile or solve the problem |
| 152 | D | S | S | S | AI enhances productivity for non-creative tasks |
| 198 | D | S | S | S | Programming jobs will shrink as AI handles basic tasks |
| 272 | S | S | D | D | LLMs are good for some tasks but not all |
| 297 | S | S | D | D | AI code suggestions need careful checking |
