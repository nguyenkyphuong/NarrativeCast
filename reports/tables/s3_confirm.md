# S3 — Vòng xác nhận trên bài neo mới

Sinh bởi `python -m narrativecast.embed.confirm report`. 300 bài neo mới (04/2023–06/2025), 1554 cặp. S và O chỉ được tính khi cả Codex và Claude cùng gán; mọi cặp khác được 0 điểm.

Bài đứng đầu của mỗi phương án (khác tác giả, khác thread) được gán: cùng mệnh đề (S), trái lập trường (O). KTC 95% bootstrap ghép cặp theo bài neo.

| Phương án | S@1 | O@1 | S@1 − O@1 (KTC 95%) | Dòng đầu hơn (KTC 95%) |
|---|---|---|---|---|
| qwen4b_stance/comment | 0,453 | 0,003 | 0,450 (0,393–0,507) | 0,000 (0,000 đến 0,000) |
| qwen_stance/passage | 0,360 | 0,027 | 0,333 (0,273–0,393) | 0,117 (0,050 đến 0,187) |
| qwen_stance/comment | 0,350 | 0,043 | 0,307 (0,243–0,370) | 0,143 (0,073 đến 0,213) |
| qwen_stance/opinion | 0,317 | 0,017 | 0,300 (0,243–0,357) | 0,150 (0,083 đến 0,217) |
| minilm/opinion | 0,267 | 0,033 | 0,233 (0,177–0,290) | 0,217 (0,143 đến 0,290) |
| stance/sentence | 0,250 | 0,020 | 0,230 (0,180–0,283) | 0,220 (0,153 đến 0,287) |
