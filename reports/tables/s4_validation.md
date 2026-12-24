# S4 — Chất lượng gán trên validation (chấm đúng một lần, sau khi khóa e3fb53d)

Năm mốc 07/07, 04/08, 08/09, 06/10, 10/11/2025. Codex và Claude chấm mù; mục bất đồng tính là không đạt, nên đây là cận dưới. Chỉ để báo cáo, không quay lại sửa phương pháp.

| Chỉ số | Mẫu | Kết quả | KTC 95% (theo narrative) | Từng bên chấm |
|---|---|---|---|---|
| đúng mệnh đề | 250 | 0.800 | 0.746–0.873 | codex 0.88, claude 0.84 |
| trái lập trường | 250 | 0.000 | 0.000–0.000 | codex 0.00, claude 0.00 |
| κ codex–claude (match) | 250 | 0.46 | | |
| match theo part | | future: 0.82 (125); past: 0.78 (125) | | |
| narrative thật | 100 | 0.800 | 0.680–0.907 | codex 0.92, claude 0.80 |
| chỉ là topic | 100 | 0.080 | 0.018–0.159 | codex 0.08, claude 0.20 |
| lẫn | 100 | 0.000 | 0.000–0.000 | codex 0.00, claude 0.00 |
| κ codex–claude (registry) | 100 | 0.52 | | |
| registry theo T | | 1751846400: 0.78 (23); 1754265600: 0.74 (23); 1757289600: 0.85 (20); 1759708800: 0.83 (18); 1762732800: 0.81 (16) | | |

So với nghiệm thu trên train (0,905 và 0,875), độ đúng thấp hơn và nằm sát mức 0,80. Phần chênh có thể do mẫu nghiệm thu dùng lại nhiều câu mệnh đề đã gặp lúc chỉnh (385/400 mục), hoặc do nội dung cuối 2025 khác đi; chưa tách được.
