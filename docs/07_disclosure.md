# 07 — Bảng khai giả thuyết và các lần mở test

"Ghi trước" nghĩa là tiêu chuẩn đã commit trước khi có số.

| Mã | Phát biểu | Ghi trước | Dữ liệu | Kết quả | Loại |
|---|---|---|---|---|---|
| H1 | Ngữ nghĩa nâng AP Top-5, h = 28 | Có, tag `s6-lock` | Test, lần 1 | **Không đạt** (−0,002); nhãn thứ hai cũng không đạt | Xác nhận |
| H2 | V3 giảm độ lệch so với T+X | Có, tag `s6-lock` | Test, lần 1 | Đạt 3,2%, nhưng chỉ đếm dài hạn đã được 2,2% | Xác nhận; không quy cho ngữ nghĩa |
| H3, H4 | Mô phỏng Top-5 và tín hiệu mới trên chủ đề khác | Có thiết kế | Train, validation | Trượt validation, không mở test | Dừng |
| H5 | Embedding 4B nhận ra cùng mệnh đề tốt hơn khớp từ | Có | 300 bài neo train | **Đạt**, S@1 0,373 so với 0,203 | Xác nhận |
| H6 | Ngữ nghĩa giúp narrative dưới 28 ngày tuổi | Có, nghĩ ra sau khi biết H1, H2 | Test, lần 2 | Đạt 8,0% với nhãn chính | Thăm dò |
| H6b | H6 với bộ gán thứ hai | Có | Test, lần 3 | **Không xác nhận** (+0,5%, KTC chứa 0) | Kiểm chứng H6 |
| H7 | LLM đọc trực tiếp giúp dự báo | Có | Train, validation | Không đạt, không mở test | Dừng |
| D1 | Học hướng tăng/giảm | Có, nhưng đối thủ quá yếu | Train, validation | Rút lại | Bỏ |
| M1 | V3 hơn trộn cuốn chiếu | Có, nghĩ ra sau khi biết H1, H2, H6 | Test, lần 4 | Đạt, 13,6% (h = 28) | Mô tả |

Ngoài ra: cơ chế của H6 (M1–M4 trong `s6b_log.md`) và phép thử độ bền có tính trên test, là thăm dò. S6 đã thử 35 bộ đặc trưng trên train. Mẫu chấm mù bộ gán (450 cặp) lấy từ bài thuộc giai đoạn test, chỉ để đo chất lượng nhãn.
