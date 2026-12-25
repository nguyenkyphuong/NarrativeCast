# 07 — Bảng khai giả thuyết và các lần mở test

"Ghi trước" nghĩa là tiêu chuẩn đã commit trước khi có số.

| Mã | Phát biểu | Ghi trước | Dữ liệu | Kết quả | Loại |
|---|---|---|---|---|---|
| H1 | Ngữ nghĩa nâng AP Top-5, h = 28 | Có, tag `s6-lock` | Test, mở đầu | **Không đạt** (−0,002); nhãn thứ hai cũng không đạt | Xác nhận |
| H2 | V3 giảm độ lệch so với T+X | Có, tag `s6-lock` | Test, mở đầu | Đạt 3,2%, nhưng chỉ đếm dài hạn đã được 2,2% | Xác nhận; không quy cho ngữ nghĩa |
| H3, H4 | Ngữ nghĩa trên chủ đề khác | Có thiết kế (`07_design.md`) | – | **Không thực hiện** | – |
| E | Mô phỏng Top-5, trộn N/S với V1–V4 | Có | Train, validation | Trượt validation, không mở test | Dừng |
| H5 | Embedding 4B nhận ra cùng mệnh đề tốt hơn khớp từ | Có | 300 bài neo train | **Đạt**, S@1 0,373 so với 0,203 | Xác nhận |
| H6 | Ngữ nghĩa giúp narrative dưới 28 ngày tuổi | Có, nghĩ ra sau khi biết H1, H2 | Test, xem thêm | Đạt 8,0% với nhãn chính | Thăm dò |
| H6b | H6 với bộ gán thứ hai | Có | Test, xem thêm | **Không xác nhận** (+0,5%, KTC chứa 0) | Kiểm chứng H6 |
| H7 | LLM đọc trực tiếp giúp dự báo | Có | Train, validation | Không đạt, không mở test | Dừng |
| D1 | Học hướng tăng/giảm | Có, nhưng đối thủ quá yếu | Train, validation | Rút lại | Bỏ |
| M1 | V3 hơn trộn cuốn chiếu, chia phần theo tổng thật | Chỉ phần test; số train, validation đã có trước tiêu chuẩn | Test, xem thêm | 13,6% (h = 28); không biết tổng thì +7,0%, KTC chứa 0 | Mô tả |
| H8 | C336 cộng ngữ nghĩa hơn C336 (lồng nhau) | Có, nghĩ ra sau các lần xem test khác | Test, xem thêm | **Không đạt** (−0,3%); nhãn thứ hai +3,3% | Thăm dò |

## Mọi lần chấm trên test (theo thứ tự)

1. S6: H1, H2 và các phép so phụ đã khóa; sau đó đối chứng của H2 và các phép độ nhạy.
2. H1 chấm lại bằng nhãn thứ hai (`s6_second.md`).
3. H6; nhóm 28–84 ngày tuổi (bị bác); cơ chế M1–M4.
4. H6 bằng nhãn thứ hai. Phép này đổi cả nhãn lẫn cách chuẩn mức, nên "không xác nhận" lẫn hai yếu tố.
5. Bảng chính (`s7_main.md`), độ bền theo narrative, phân tích lỗi và ba case.
6. Độ nhạy theo mức tuần (`s7_level.md`), do `leakage-auditor` chỉ ra.
7. H8 (`s7_nested_test.md`).

Mẫu chấm mù bộ gán (450 cặp) cũng lấy từ bài giai đoạn test, chỉ để đo chất lượng nhãn. S6 đã thử 35 bộ đặc trưng trên train. H5 dùng lại 300 bài neo train đã dùng khi giữ mô hình 4B ở S3, nên lợi thế của 4B có thể hơi lạc quan.

## S6b (mô hình hướng, `09_forecast.md`)
- Validation (07–12/2025), vốn đã bị xem trước đó: bản 1 mở một lần sau khi khóa tiêu chuẩn (commit c6b105f); bảng "nói đúng bao nhiêu lần" nghĩ ra sau khi mở; bản 2 chấm lại lần hai, chỉ mô tả.
- Lựa chọn thiết kế làm trên train: 6 mô hình điểm, 3 cách đặt mức, 3 mức α, 2 bộ học hướng; sau validation thêm 9 cách ghép E1/E2, 2 biến thể boosting, 3 biến thể TabPFN.
- Test 2026: bản 2 (chính) và bản 1, chấm một lần sau tag `s6b-lock`; kèm nhãn thứ hai và độ hiệu chỉnh.
- Sau khi mở test (hậu nghiệm): độ bền theo narrative (`s6b_robust.md`) và phụ thuộc bộ gán (`s6b_ruler.md`, **không xác nhận** P1 bằng nhãn cùng thước của bộ hai).
