# Nghiệm thu lần 2 (năm mốc dự phòng, rút một lần sau khóa 46f6ff8)

Codex và Claude chấm mù toàn bộ; Gemini Neon (mức Cao) chấm mù 26 mục hai bên bất đồng. Trước khi có phiếu Gemini, tính mọi mục bất đồng là sai, đã đạt cổng: 0,905 và 0,875. 24 mục bài–mệnh đề và 2 mục kho được phân xử trên Gemini web, lô 3 mục, vì AI Studio hết lượt và lô 9 mục bị treo; nhãn cuối là đa số ba bên.

| Chỉ số | Mẫu | Kết quả | KTC 95% (theo narrative) | Từng bên chấm |
|---|---|---|---|---|
| đúng mệnh đề | 400 | 0.940 | 0.917–0.961 | codex 0.94, claude 0.93 |
| trái lập trường | 400 | 0.000 | 0.000–0.000 | codex 0.00, claude 0.00 |
| gemini phân xử (match) | 24 | | | |
| κ codex–claude (match) | 400 | 0.51 | | |
| match theo part | | future: 0.93 (200); past: 0.95 (200) | | |
| narrative thật | 40 | 0.925 | 0.800–1.000 | codex 0.93, claude 0.88 |
| chỉ là topic | 40 | 0.075 | 0.000–0.200 | codex 0.07, claude 0.12 |
| lẫn | 40 | 0.000 | 0.000–0.000 | codex 0.00, claude 0.00 |
| gemini phân xử (registry) | 2 | | | |
| κ codex–claude (registry) | 40 | 0.72 | | |
| registry theo T | | 1693785600: 1.00 (5); 1711929600: 0.86 (7); 1722816000: 1.00 (5); 1733097600: 0.67 (3); 1746403200: 0.95 (20) | | |

## G3 trên cùng năm mốc

| Origin | ARI hai seed | Cùng gán | ARI kể cả chưa khớp | ARI hai tuần | Cùng gán | Gán |
|---|---|---|---|---|---|---|
| 2023-09-04 | 0.66 | 0.30 | 0.39 | 0.99 | 0.97 | 0.09 |
| 2024-04-01 | 0.89 | 0.36 | 0.47 | 0.98 | 0.93 | 0.08 |
| 2024-08-05 | 0.87 | 0.31 | 0.40 | 1.00 | 1.00 | 0.08 |
| 2024-12-02 | 0.83 | 0.32 | 0.43 | 1.00 | 0.97 | 0.05 |
| 2025-05-05 | 0.74 | 0.30 | 0.40 | 0.98 | 0.93 | 0.08 |
| trung bình | 0.80 | 0.32 | 0.42 | 0.99 | 0.96 | 0.08 |

ARI hai seed và hai tuần (cột 2, 5) là chỉ số của cổng, tính trên bài cả hai bên cùng gán. Cột 'Cùng gán' là tỉ lệ bài đó trên số bài ít nhất một bên gán; phải luôn báo kèm.

Lưu ý: 385/400 mục dùng câu mệnh đề đã xuất hiện trong các mẫu chỉnh (35/400 bài từng được gán nhãn; bỏ chúng đi vẫn 0,907). Phép thử độc lập hơn: `s4_validation.md`.
