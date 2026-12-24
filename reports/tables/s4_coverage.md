# S4 — Độ phủ ứng viên (13 mốc train)

Tại mỗi T, tìm độc lập tối đa 10 cụm đông tác giả nhất trong [T, T+14), rồi xem mỗi cụm đang ở đâu trong kho tại T. Gán hình học (bán kính 0,55); luật nổi bật hiện nay (top 10, ≥5 tác giả, ≥3 thread). Tương lai chỉ dùng để chấm.

| Origin | Cụm | ứng viên C_T | đang nổi bật | mầm | hoàn toàn mới | bị bỏ sót |
|---|---|---|---|---|---|---|
| 2023-07-03 | 8 | 0 | 5 | 3 | 0 | 0 |
| 2023-09-04 | 5 | 0 | 1 | 4 | 0 | 0 |
| 2023-10-02 | 9 | 0 | 3 | 5 | 1 | 0 |
| 2024-02-05 | 7 | 1 | 3 | 3 | 0 | 0 |
| 2024-04-01 | 8 | 0 | 5 | 2 | 0 | 1 |
| 2024-06-03 | 6 | 0 | 2 | 4 | 0 | 0 |
| 2024-08-05 | 6 | 0 | 4 | 2 | 0 | 0 |
| 2024-10-07 | 9 | 1 | 5 | 3 | 0 | 0 |
| 2024-12-02 | 10 | 0 | 2 | 8 | 0 | 0 |
| 2025-01-06 | 10 | 0 | 6 | 4 | 0 | 0 |
| 2025-03-31 | 10 | 1 | 6 | 3 | 0 | 0 |
| 2025-05-05 | 10 | 0 | 6 | 4 | 0 | 0 |
| 2025-06-02 | 10 | 3 | 2 | 5 | 0 | 0 |
| tổng | 108 | 6 | 50 | 50 | 1 | 1 |

**Đọc bảng.** Kho đã có tâm cho 106/108 cụm; 1 cụm hoàn toàn mới, 1 bị bỏ sót. ("Đã có" nghĩa là có tâm trong bán kính cosine 0,55, chưa chắc cùng mệnh đề.) Vậy giới hạn chính nằm ở **định nghĩa ứng viên** hơn là khâu phát hiện: chỉ 6 cụm thuộc C_T, 50 cụm đang nổi bật (cố ý loại), 50 cụm mới là mầm (<5 tác giả đã được xác nhận trong 28 ngày). Đo bằng hình học nên một cụm có thể chứa bài mà bộ kiểm không xác nhận. Số nhãn theo từng luật: `s4_candidates.md`.
