# S3 — Vòng xác nhận trên bài neo mới

Sinh bởi `python -m narrativecast.embed.confirm report`. 300 bài neo mới (04/2023–06/2025), 1291 cặp. S và O chỉ được tính khi cả Codex và Claude cùng gán; mọi cặp khác được 0 điểm.

Bài đứng đầu của mỗi phương án (khác tác giả, khác thread) được gán: cùng mệnh đề (S), trái lập trường (O). KTC 95% bootstrap ghép cặp theo bài neo.

| Phương án | S@1 | O@1 | S@1 − O@1 (KTC 95%) | Dòng đầu hơn (KTC 95%) |
|---|---|---|---|---|
| qwen_stance/passage | 0,360 | 0,027 | 0,333 (0,273–0,393) | 0,000 (0,000 đến 0,000) |
| qwen_stance/comment | 0,350 | 0,043 | 0,307 (0,243–0,370) | 0,027 (-0,027 đến 0,080) |
| qwen_stance/opinion | 0,317 | 0,017 | 0,300 (0,243–0,357) | 0,033 (-0,037 đến 0,107) |
| minilm/opinion | 0,267 | 0,033 | 0,233 (0,177–0,290) | 0,100 (0,037 đến 0,167) |
| stance/sentence | 0,250 | 0,020 | 0,230 (0,180–0,283) | 0,103 (0,030 đến 0,173) |
