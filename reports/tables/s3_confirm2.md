# S3 — Vòng xác nhận trên bài neo mới, tập sau khi nới bộ lọc

Sinh bởi `python -m narrativecast.embed.confirm report`. 300 bài neo mới (04/2023–06/2025), 1126 cặp. S và O chỉ được tính khi cả Codex và Claude cùng gán; mọi cặp khác được 0 điểm.

Bài đứng đầu của mỗi phương án (khác tác giả, khác thread) được gán: cùng mệnh đề (S), trái lập trường (O). KTC 95% bootstrap ghép cặp theo bài neo.

| Phương án | S@1 | O@1 | S@1 − O@1 (KTC 95%) | Dòng đầu hơn (KTC 95%) |
|---|---|---|---|---|
| qwen4b_stance/comment | 0,370 | 0,003 | 0,367 (0,310–0,423) | 0,000 (0,000 đến 0,000) |
| qwen4b_stance/passage | 0,327 | 0,003 | 0,323 (0,270–0,377) | 0,043 (-0,007 đến 0,093) |
| qwen_stance/comment | 0,290 | 0,030 | 0,260 (0,203–0,317) | 0,107 (0,043 đến 0,170) |
| qwen_stance/passage | 0,283 | 0,027 | 0,257 (0,200–0,313) | 0,110 (0,043 đến 0,177) |
| minilm/comment | 0,207 | 0,023 | 0,183 (0,133–0,233) | 0,183 (0,123 đến 0,243) |
