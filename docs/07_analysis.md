# 07 — Phân tích kết quả (S7)

**Câu hỏi: hệ thống đoán hướng thảo luận của một chủ đề tốt tới đâu, và tin được khi nào?**

<!-- TRA-LOI: điền sau khi chấm trọng tài trên test -->

Mọi số trên test là **mô tả**: test 2026 đã bị xem cho các giả thuyết khác trước đó (`07_disclosure.md`).

## 1. Hệ thống so với các đối thủ (`s6b_v2_test.md`)

Mỗi thứ Hai, với mỗi narrative có ít nhất 3 tác giả trong 28 ngày qua, hệ thống cho xác suất thị phần **giảm rõ / chưa rõ / tăng rõ**. Mỗi ô là phần sai số giảm được trên test, theo nhãn của bộ gán chính (KTC 95%, bootstrap khối 8 tuần).

| Đối thủ | h = 28 | h = 14 | h = 7 |
|---|---|---|---|
| Tỉ lệ nền (luôn nói cùng một xác suất) | +16,3% (11,7 đến 21,0) | +11,1% (8,5 đến 14,3) | +9,1% (7,4 đến 10,9) |
| Giữ nguyên thị phần | +19,7% (16,2 đến 23,4) | +13,8% (11,7 đến 16,2) | +7,7% (6,5 đến 8,9) |
| **Trộn có hiệu chỉnh** (đối thủ mạnh, định trước) | **+11,5% (9,6 đến 13,0)** | +5,2% (3,5 đến 6,6) | +2,4% (1,6 đến 3,2) |
| Trộn + đặc trưng thời gian | +5,5% (4,0 đến 7,0) | +2,0% (1,1 đến 3,0) | +1,4% (0,7 đến 1,9) |
| *Ablation:* cùng mô hình, bỏ ngữ nghĩa | +2,9% (2,0 đến 4,0) | +1,0% (0,3 đến 1,8) | +0,4% (0,1 đến 0,7) |

- Dự báo **số người** (CRPS, h = 28): hơn trộn 7,8% (6,4 đến 9,3), hơn giữ nguyên 12,1% (8,1 đến 16,5).
- Lợi ích không dựa vào vài narrative: 75% narrative được lợi so với trộn; bỏ 5 narrative lợi nhất còn +10,1% (`s6b_robust.md`).
- Lợi ích giảm dần khi horizon ngắn lại. Trên train ở h = 7 hệ thống không hơn trộn (−0,3%).

## 2. Hướng đo được có thật không: trọng tài độc lập

<!-- TRONG-TAI: điền sau khi chấm trọng tài trên test -->

## 3. Tin được khi nào (`s7_system.md`, test, h = 28, nhãn bộ gán chính)

| Nhóm | Hàng | So với trộn | So với tỉ lệ nền |
|---|---|---|---|
| Tuổi dưới 28 ngày | 251 | +21,8% (12,3 đến 29,3) | +36,7% (25,1 đến 45,9) |
| Tuổi 28–84 ngày | 268 | +20,9% (17,1 đến 24,8) | +13,1% (7,4 đến 19,1) |
| Tuổi từ 84 ngày | 1.405 | +7,4% (5,8 đến 9,0) | +12,1% (8,6 đến 15,7) |
| 3–4 tác giả gần đây | 461 | +15,7% (11,4 đến 18,8) | +20,2% (16,0 đến 24,8) |
| Từ 20 tác giả | 290 | +5,0% (−0,5 đến 13,0) | +15,0% (−0,8 đến 32,5) |

- **Lợi nhiều nhất với narrative mới và nhỏ.** Một phần là do công thức trộn yếu ở đó, không chỉ do hệ thống giỏi.
- **Nói "giảm" đáng tin hơn nói "tăng".** Khi cho xác suất từ 0,5: "giảm" đúng rõ 78% (122 lần, nó nêu trung bình 63%), "tăng" đúng rõ 53% (45 lần, nêu 57%). Từ 0,6: 93% (55 lần) và 67% (12 lần).
- **Nhưng đối thủ cũng làm được gần như vậy.** Trộn + đặc trưng ở ngưỡng 0,5 đúng 78% khi nói giảm (67 lần) và 65% khi nói tăng (31 lần). Điểm hơn của hệ thống là **dám nói nhiều lần hơn với cùng độ đúng khi giảm**, không phải nói đúng hơn. Cho hai bên nói cùng số lần thì chênh 3–4 điểm, KTC chứa 0 (`s6b_calls_v2.md`).
- Khi nói rõ tăng hay giảm mà sai, phần lớn là "chưa rõ" chứ không ngược hẳn (0–3%).
- **Đầu vào thiếu làm giảm chất lượng từ từ**: với công thức trộn, giữ 75% tác giả thì sai số tăng 5–8%, giữ 50% tăng 18–20%, giữ 25% tăng 48–52% (`s7_review_thin.txt`, train và validation, h = 28).

## 4. Sai ở đâu

- **Số người**: khoảng 95% chứa 98,2% số hàng, tức hơi rộng. 1,6% số hàng vượt lên trên khoảng chiếm 8% tổng sai số; 0,2% rơi xuống dưới chiếm 3%. Sai số chủ yếu là **nhiều sai lệch nhỏ**, không phải vài cú bùng nổ.
- **Bùng nổ thật hay lỗi gán?** (phân tích trên mô hình V3 cũ, `s7_errors.md`) Trong 114 hàng bùng lên, nhãn thứ hai lệch cùng chiều ở 75%. Mức nền là 38% trên mọi hàng; so với nhóm cùng cỡ thì 43% (`leakage-auditor` tính). Vậy phần lớn có bộ gán kia cùng thấy, khoảng một phần tư thì không.
- **Hồi sinh từ im lặng không đoán được**: khi 28 ngày qua không có tác giả nào, V3 không hơn trộn (−1,4%, KTC −6,4 đến 3,3).

## 5. Ba case (máy chọn theo luật ghi trước, `07_arbiter.md` §7)

| | Đúng | Báo động giả | Bỏ sót |
|---|---|---|---|
| Chọn từ | 59 hàng | 92 hàng | 52 hàng |
| Ngày dự báo | 27/04/2026 | 02/03/2026 | 02/02/2026 |
| Narrative | AI tăng năng suất cho việc không cần sáng tạo | Mã AI sinh ra không đáng tin, hay lỗi | Mã AI sinh ra làm tăng gánh nặng bảo trì |
| P(giảm / chưa rõ / tăng) | 3 / 26 / **72%** | 10 / 42 / **48%** | 28 / 67 / **5%** |
| Số người: trước → dự báo → thật | 29 → 49,4 → 52 | 64 → 78,1 → 51 | 5 → 3,7 → 10 |
| Theo tuần, 4 trước \| 4 sau | 6, 10, 6, 8 \| 4, 15, 18, 16 | 23, 12, 17, 15 \| 18, 16, 16, 9 | 3, 0, 2, 1 \| 2, 4, 0, 4 |

- **Đúng**: bốn tuần trước không có xu hướng rõ, tuần đầu sau ngày dự báo còn giảm, rồi mới tăng gấp đôi. Đoán bằng cách kéo dài đường tuần gần nhất sẽ sai.
- **Báo động giả**: narrative lớn, đang ở mức cao; hệ thống đoán lên thêm nhưng nó hạ dần.
- **Bỏ sót**: từ 5 lên 10 người. Với số đếm nhỏ như vậy, chênh vài người đã đổi nhãn, nên một phần "bỏ sót" chỉ là may rủi khi đếm.

## 6. Ngữ nghĩa giúp gì (ablation)

| Việc | Kết quả | Nguồn |
|---|---|---|
| Đọc: tìm đúng bài cùng mệnh đề (S@1) | BM25 0,203; embedding 4B 0,373; LLM 0,623 | `s7_ladder.md` |
| Đoán hướng, h = 28: đủ so với bỏ ngữ nghĩa | train +2,5%; validation +2,9%; test +2,9%; nhãn thứ hai +0,9% (KTC chạm 0) | `s6b_v2_*.md`, `s6b_second.md` |
| Đếm người (V3 cũ), phần thêm của ngữ nghĩa | train +6,6%; validation +0,9%; test −0,3% (H8, không đạt) | `s7_nested*.md` |
| Xếp hạng Top-5 (H1, xác nhận) | ΔAP −0,002: không đạt | `s6_test.md` |

**Ngữ nghĩa cần thiết để *biết* người ta đang nói gì; để *đoán* họ sắp nói gì thì nó thêm rất ít so với đếm theo thời gian.** Chưa loại được lợi thế sân nhà: đặc trưng ngữ nghĩa và nhãn chính cùng qua embedding Qwen.

## 7. Giới hạn

1. Nhãn do máy tạo: precision 0,76, giữ khoảng 49% cặp đúng (450 cặp, `s7_audit.md`). Nhãn hướng rất nhiễu vì số người mỗi narrative nhỏ (mục 2).
2. Test không sạch. Bằng chứng sạch duy nhất sẽ là dự báo đăng ký trước, chín từ 28/12/2026 (`09_forecast.md` §11).
3. Một nền tảng (Hacker News), một chủ đề, tiếng Anh; chỉ narrative đã có trong kho, chưa dự báo narrative chưa xuất hiện.
4. TabPFN có ở cả hệ thống lẫn đối thủ, nên không phải lợi thế riêng.
5. Nội dung các bài trích dẫn mới được kiểm mã và tên, chưa đọc toàn văn (việc của S9).

## 8. Soát phần làm lấn của S6

`leakage-auditor` soát đủ danh sách: không có rò rỉ. Hai lỗi đã sửa: đếm "bất ngờ" bằng Poisson nên dư (249 cú bùng thành 114), và `second_counts` thiếu lọc cửa sổ tương lai. Lợi ích của V3 so với giữ nguyên khi không biết tổng tuần sửa từ 22,9% thành 18,1%. `s7_main.md` nay chỉ là bảng phụ.
