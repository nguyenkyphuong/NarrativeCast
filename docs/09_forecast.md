# 09 — Mô hình dự báo hướng thảo luận (S6b)

## 1. Hệ thống trả lời câu gì
Mỗi thứ Hai T, với mọi narrative còn sống trong kho, dự báo cho h ∈ {28, 14, 7} ngày tới:
1. **phân phối** số tác giả trong [T, T+h) (từ đó có khoảng dự báo và xác suất vào Top-5);
2. **hướng** của thị phần: xác suất *giảm rõ / chưa rõ / tăng rõ*.

**Nhãn hướng có tính nhiễu đếm.** n là số tác giả 28 ngày trước T, c là số tác giả trong [T, T+h), N và C là tổng của hai cửa sổ trên các narrative còn sống. Nếu thị phần không đổi thì c | n + c ~ Nhị thức(n + c, C/(N + C)). *Tăng rõ* khi P(X ≥ c) ≤ α, *giảm rõ* khi P(X ≤ c) ≤ α, còn lại là *chưa rõ*. α = 0,2 là chính, 0,3 là độ nhạy. Chỉ chấm narrative có n ≥ 3. Thị phần tính trong các narrative đã biết tại T; narrative sinh sau T không được tính (giới hạn phải nêu).
- α được chọn trên train sau khi thử 0,1; 0,2; 0,3: ở 0,1 có 82% ca "chưa rõ".
- Hai cửa sổ có tác giả trùng nhau, nên nhị thức chỉ là quy ước cắt nhãn, không phải kiểm định đúng mức α.
- Đã loại: "tăng so với mức đang đo" (`s6b_pitfalls.md`), vì hồi quy về trung bình tự tạo điểm.

## 2. Mô hình
1. **Mức chung**: tổng tương lai / tổng hiện tại trên 26 origin gần nhất đã chín, co về h/28.
2. **Chia phần**: trung bình hình học của công thức trộn, Poisson tuyến tính (nhiều nửa đời 1–64 tuần), boosting, boosting trên nền công thức trộn, và boosting có thêm S1–S5.
3. **Phân phối**: nhị thức âm, phương sai m + a·m^(2−b); a, b chọn trên dự báo đã chín.
4. **Hướng**: trung bình của (a) xác suất suy từ phân phối và (b) logistic ba lớp học từ (a), log n và đặc trưng.

Mọi thứ học cuốn chiếu: tại T chỉ dùng origin có T' + h ≤ T.

## 3. Đối thủ
- *Tỉ lệ nền* (tần suất ba lớp đã chín); *giữ nguyên*; *trộn* mức gần và mức dài hạn, trọng số chọn trên nhãn đã chín.
- **Trộn có hiệu chỉnh (đối thủ chính)**: công thức trộn đi qua đúng bước 3 và 4 như mô hình, chỉ không có đặc trưng. Đây là hồi quy về trung bình cộng hiệu chỉnh xác suất.

## 4. Tiêu chuẩn, ghi trước khi mở validation (25/12/2026)
Thước đo: RPS cho hướng, CRPS cho số tác giả. KTC bootstrap khối 8 tuần (kèm khối 4).
- **P1 (chính)**: hướng, h = 28, α = 0,2, mô hình so với trộn có hiệu chỉnh. Đạt khi chênh dương ở validation, và dương ở test với KTC khối 4 và 8 trên 0.
- **P2**: CRPS, h = 28, mô hình so với trộn (cùng bước phân phối). Cùng luật.
- **Ablation ngữ nghĩa, lồng nhau**: bỏ thành viên và cột S1–S5, giữ mọi thứ khác. "Giúp ổn định" chỉ khi dương ở cả train, validation, test và ở nhãn thứ hai.
- h = 14 và 7 là phụ. Không đổi cấu hình sau khi mở validation; trượt thì báo trượt.
- Validation và test **đều đã bị xem** cho giả thuyết khác (`07_disclosure.md`), nên kết quả là mô tả. Bằng chứng sạch duy nhất là dự báo đăng ký trước cho các ngày chưa xảy ra.

## 5. Số trên train (đã dùng để chọn thiết kế, không phải bằng chứng)
Nguồn: `reports/tables/s6b_train.md`, khớp lại mọi tuần. Hướng, α = 0,2, KTC khối 8. Lượt thăm dò trước đó khớp lại mỗi 4 tuần nên lệch vài phần mười điểm phần trăm.

| h | Không ngữ nghĩa so với trộn có hiệu chỉnh | Đủ so với trộn có hiệu chỉnh | Đủ so với tỉ lệ nền |
|---|---|---|---|
| 28 | +2,0% (0,9 đến 3,2) | +3,9% (2,3 đến 5,7) | +11,6% (7,7 đến 16,4) |
| 14 | +1,1% (0,0 đến 2,3) | +2,1% (0,6 đến 3,7) | +7,2% (4,3 đến 11,3) |
| 7 | −0,5% (−1,2 đến 0,0) | −0,3% (−1,1 đến 0,3) | +2,8% (−0,2 đến 5,1) |

- Trong 11,6% ở h = 28, riêng công thức trộn đã cho 8,0%. Không trình bày 11,6% như công của mô hình.
- Khi đối thủ chưa được hiệu chỉnh, lợi ích ở h = 28 là 5,5% và ở h = 7 là 6,3%: ở h = 7 phần hơn chỉ là hiệu chỉnh xác suất.
- Đã thử trên train: 6 mô hình điểm (3 horizon), 3 cách đặt mức, 3 mức α, 2 bộ học hướng.

## 6. Bổ sung sau `leakage-auditor`, trước khi mở validation (25/12/2026)
- Không thấy rò rỉ: cắt hoặc xáo mọi bài từ một origin trở đi, dự báo tới origin đó không đổi (đo trên train thật).
- **Phép phụ mới**: đối thủ *trộn + đặc trưng*, tức phân phối của công thức trộn, đầu học hướng được thấy mọi đặc trưng đếm. P1, P2 giữ nguyên.
- Giả dược (xáo S1–S5 trong tuần, một seed) không giúp ở train: −0,2% (−0,7 đến 0,2) ở h = 28, nên lợi ích của ngữ nghĩa trên train không phải do thêm thành viên.
- Validation ở h = 28 chỉ có khoảng 22 origin, chưa tới 3 khối 8 tuần: chỉ đọc dấu và độ lớn, KTC không đáng tin.

Tra cứu phương pháp: `docs/external/s6b_forecast_methods_agy.md` (chưa mở kiểm từng nguồn).

## 7. Kết quả validation (mở một lần, 25/12/2026, mã c6b105f)
Bảng: `reports/tables/s6b_val.md`. Hướng, h = 28: mô hình hơn trộn có hiệu chỉnh +7,3%, hơn trộn + đặc trưng +5,7%, hơn không ngữ nghĩa +2,6%. CRPS số người: +6,3% so với trộn. P1, P2 đạt phần validation (chênh dương). Chỉ 22 tuần.
`reports/tables/s6b_calls.md` (nghĩ ra sau khi mở, mô tả): khi nói "tăng" đúng 36%, đối thủ mạnh nhất 28%; "giảm" 53% so với 47%. **Đoán tăng là chỗ yếu nhất.**

## 8. Hai hướng ngoài khung cũ (luật ghi trước khi thử; chỉ train)
- **E1, tín hiệu sớm**: thread còn đang sống lúc T, tác giả mới, người từng quay lại, bùng nổ theo ngày, bài mở thread mới.
- **E2, đếm bớt sót**: dùng cả bài gần nghĩa chưa được xác nhận làm đầu vào ở nhiều thang thời gian. Nhãn không đổi.
- Mỗi hướng thử cả ở phần chia (thêm thành viên boosting) lẫn ở đầu học hướng. So với bản đã khóa, RPS hướng, α = 0,2.
- **Nhận** khi ở h = 28 giảm dương với KTC khối 8 trên 0, và ở h = 14 không âm. Không đạt thì bỏ. Mọi biến thể đã thử đều ghi lại.
- Validation đã dùng: bản nhận được chỉ được chấm lại ở đó như phép mô tả lần hai.
