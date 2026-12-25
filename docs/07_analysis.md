# 07 — Phân tích kết quả (S7)

**Câu hỏi: máy đọc nghĩa giỏi hơn có giúp đoán thảo luận sẽ đi đâu giỏi hơn không, so với chỉ đếm theo thời gian?**

**Trả lời: đọc giỏi hơn thì có; đoán giỏi hơn nhờ ngữ nghĩa thì chưa thấy ổn định.** Lợi ích rõ ở train, nhỏ ở validation, và không thấy ở test với nhãn chính.

## 1. Bằng chứng chính

| Việc | Kết quả | Nguồn |
|---|---|---|
| Đọc: tìm đúng bài cùng mệnh đề (S@1) | BM25 0,203; embedding 4B 0,373; LLM 0,623 | `s7_ladder.md` |
| Chia phần đúng, biết tổng tuần; h = 28, test, V3 so với trộn | +13,6% (9,8 đến 16,6); nhãn thứ hai +8,9% | `s7_main.md` |
| Dự báo số tác giả, không biết tổng; như trên | +7,0% (−0,7 đến 14,8), chưa chắc; h = 14 +5,1%, h = 7 +3,2% (KTC trên 0) | `s7_level.md` |
| Như trên, V3 so với giữ nguyên | +22,9% (10,7 đến 32,9) | `s7_level.md` |
| Phần thêm của ngữ nghĩa, lồng nhau (C336+S so với C336), chia phần, h = 28 | train +6,6%; validation +0,9%; test −0,3%; nhãn thứ hai +3,3% | `s7_nested*.md` |
| Top-5 (H1, xác nhận) | ΔAP −0,002: không đạt | `s6_test.md` |
| Đầu vào mất 25% tác giả | sai số công thức nửa–nửa tăng 5–8% | `s7_review_thin.txt` |

Trạng thái xác nhận/thăm dò của từng dòng: `07_disclosure.md`. Dòng dự báo trên test là **mô tả**.

## 2. Mô hình tốt ở đâu, sai ở đâu (`s7_errors.md`, test, h = 28, chia phần theo tổng thật)

- **Lợi nhiều nhất ở narrative còn mới**: dưới 28 ngày tuổi giảm lỗi 31%, 28–84 ngày 29%, từ 84 ngày chỉ 7%. Narrative cũ chiếm 78% tổng lỗi vì đông hàng.
- **Không giúp khi 28 ngày qua không có ai** (−1,4%): hồi sinh từ im lặng gần như không đoán được bằng dữ liệu này.
- **5,9% số hàng nằm ngoài khoảng 95% nhưng chiếm 36% tổng lỗi**; bùng lên (249) gấp ba tụt xuống (83).
- Khi bùng lên, nhãn thứ hai lệch cùng chiều ở 59% số hàng (mức nền 38%); khi tụt xuống, 84% (mức nền 54%). Vậy một phần là biến động thật, nhưng khoảng 4 trên 10 cú bùng **không được bộ gán kia xác nhận**, có thể là lỗi gán.

## 3. Ba case (máy chọn theo luật ở `08_direction.md` §9)

| | Đúng hướng | Báo động giả | Bỏ sót |
|---|---|---|---|
| Ngày dự báo | 04/05/2026 | 23/03/2026 | 12/01/2026 |
| Narrative | Mã AI viết thường cần người soát lại | LLM tốt cho vài việc, không phải mọi việc | AI đổi vai trò lập trình viên nhưng không thay được chuyên môn |
| 28 ngày trước | 9 người | 22 người | 26 người |
| V3 / trộn dự báo | 10,3 / 6,3 | 40,1 / 27,7 | 16,2 / 21,5 |
| Thật (nhãn thứ hai) | 27 (115) | 13 (5) | 46 (37) |

- **Đúng hướng**: V3 đoán đi lên còn công thức trộn đoán đi xuống, nhưng **vẫn thấp hơn thật gần ba lần**. Người tham gia rải đều bốn tuần (7, 7, 6, 7), ở nhiều thread về viết mã bằng tay và "vibe coding".
- **Báo động giả**: bốn tuần trước tăng dần 3, 5, 7, 7 nên mô hình đoán tăng tiếp; tuần sau còn 2. Trước đó ý kiến này xuất hiện rải rác, không có thread lớn làm nền.
- **Bỏ sót**: đang ở mức 9–10 người mỗi tuần, tuần cuối lên 18, cùng lúc có thread "We Mourn Our Craft" (07/02/2026). Bài đăng gần bốn tuần sau ngày dự báo, dữ liệu trước T không thể chứa nó. Riêng thread này chỉ 5 người, nên nó không giải thích hết.
- Case cũng lộ giới hạn của bộ gán: mệnh đề "LLM tốt cho vài việc" quá chung, và hai bộ gán đếm chênh nhau rất xa ở case đầu (27 và 115).

## 4. Giới hạn phải nói trước khi bị hỏi

1. Nhãn do máy tạo và bỏ sót nhiều; precision 0,76, giữ khoảng 49% cặp đúng (đủ 450 cặp, `s7_audit.md`).
2. Với nhãn thứ hai, V3 chỉ hơn "giữ nguyên" 3,1% và theo narrative KTC chứa 0.
3. Test đã được xem nhiều lần.
4. Một nền tảng, một chủ đề, tiếng Anh.
