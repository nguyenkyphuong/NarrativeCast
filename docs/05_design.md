# S5 — Nhãn, ứng viên, baseline và khung đánh giá

Viết trước khi code và trước khi tính bất kỳ nhãn nào của validation. Mọi số dưới đây chỉ dùng train (origin 03/04/2023 – 06/2025). Kho S4 giữ nguyên.

## 1. Vấn đề

Luật cũ (top 10, sàn 5 tác giả và 3 thread cho mọi h, ứng viên ≥5 tác giả) cho 3 / 10 / 32 nhãn dương ở h = 3 / 7 / 14. Ba lỗi:
1. **Sàn không co theo h.** 5 tác giả trong 3 ngày khó hơn nhiều so với 5 tác giả trong 14 ngày.
2. **Ứng viên quá hẹp.** Chỉ có khoảng 6–21 narrative đạt ≥5 tác giả; bỏ top 10 đi thì gần như hết.
3. **Hòa hạng xử bằng mức quá khứ.** Số đếm nhỏ nên hòa rất nhiều; luật cũ tự ưu ái narrative vốn lớn, tức là tặng điểm cho baseline "mức hiện tại".

## 2. Định nghĩa mới

A_i(a, b), R_i(a, b): số tác giả và số thread khác nhau khẳng định i trong [a, b), theo kho đóng băng tại T.

**Nổi bật.** i nổi bật trong [a, b) nếu (1) có **ít hơn K = 5** narrative có nhiều tác giả hơn hẳn i, và (2) đạt sàn (tác giả, thread) theo độ dài cửa sổ:

| Cửa sổ | 3 ngày | 7 ngày | 14 ngày | 28 ngày (quá khứ) |
|---|---|---|---|---|
| Sàn | 3 / 2 | 4 / 3 | 5 / 3 | 5 / 3 |

Narrative hòa nhau cùng được tính, nên tập nổi bật có thể hơn 5. Không còn phân xử hòa bằng quá khứ.

**Ứng viên.** C_T = {i trong kho tại T: A_i(T−28, T) ≥ 2 và i không nổi bật trong [T−28, T)}. Mức 2 là mức nhỏ nhất còn đúng chữ "nhiều tác giả độc lập lặp lại". Phần tử 2–4 tác giả gọi là **narrative mới nhú**; từ 5 là **đang hoạt động** (định nghĩa S4 không đổi).

**Nhãn chính** y_i(T, h) = 1 nếu i ∈ C_T và i nổi bật trong [T, T+h).
**Nhãn chặt**: thêm A_i tương lai ≥ 1,5 lần kỳ vọng khi thị phần không đổi, với kỳ vọng = (tổng A_i trên các cửa sổ dài h trong 28 ngày + 0,5) / (tổng tác giả các cửa sổ đó) × tác giả của [T, T+h). Dùng cửa sổ cùng độ dài vì số tác giả khác nhau không cộng được theo thời gian.
**Burst** (chỉ phân tích): xác suất đuôi beta-binomial của A_i tương lai ≤ 0,05.

Kết quả trên train: 51 / 71 / 107 nhãn dương, khoảng 17 ứng viên mỗi origin.

**Phương án đã loại**

| Phương án | Lý do loại |
|---|---|
| Top 10 | Khoảng một nửa số narrative đang hoạt động đã là "nổi bật"; h = 3 chỉ 29 nhãn. Giữ làm độ nhạy |
| Sàn thấp hơn (3/2 ở h = 7, 4/2 ở h = 14) | Nhiều nhãn hơn (117 / 138) nhưng "3 người trong một tuần" khó gọi là nổi bật. Giữ làm độ nhạy |
| Nhãn "tăng ≥1,5–3 lần so với chính nó" | Baseline gần như đoán mò ở h = 7 và 14 (AUC 0,46–0,63): chủ yếu chọn ra nhiễu đếm |
| Đếm bằng khoảng cách, không qua bộ kiểm | Nhiều bài hơn khoảng 10 lần nhưng độ đúng mệnh đề thấp (AUC 0,65). Chỉ dùng làm đặc trưng tầng S |

**Cách chọn, phải khai.** Đã xem số nhãn, mô phỏng null và AP của baseline **thời gian** trên train cho 10 luật chính. **Chưa** chạy đặc trưng ngữ nghĩa nào, nên luật không được chọn để có lợi cho H1.

## 3. Phát hiện buộc phải đổi cổng G4

**Null**: gộp mọi thread trong [T−28, T+h), xáo thời điểm theo cả thread, rồi chạy lại khâu chọn ứng viên và gán nhãn.

1. **Mọi luật đều trượt điều kiện "≥3 lần null".** Tỉ số thật nằm trong 0,8–1,2.
2. **Điều kiện đó đặt sai.** Cấy tăng thật gấp 6 lần cho 10% narrative chỉ đưa tỉ số lên 1,1–2,5. Số chỗ trong top K bị chặn nên tỉ số không thể cao. Con số 3 được đặt từ mô phỏng S1 giả định các bài độc lập.
3. **Nhưng cũng không có bằng chứng ngược lại.** Kiểm định chi bình phương theo thread giữa 28 ngày trước và 14 ngày sau: z trung bình ≈ 0. Phép này yếu: tăng gấp 3 ở 10% narrative chỉ cho z ≈ 1,1.

**Hệ quả cho lời khẳng định của đồ án.** Với số đếm hiện có, *thời điểm* một narrative lọt top 5 không phân biệt được với nhiễu do thread. Phần dự báo được là **cường độ nền** (narrative nào đang ở gần ngưỡng). Đồ án được nói "dự báo narrative nào sẽ lọt nhóm nổi bật", **không** được nói "phát hiện sớm đà tăng" trừ khi có bằng chứng thêm. Ngữ nghĩa có thể giúp bằng cách ước lượng cường độ nền tốt hơn (mượn thông tin từ bài gần nghĩa); S6 kiểm điều này.

**G4 sửa** (đặt trước khi tính nhãn validation; G4 cũ vẫn báo là **trượt**):
- (a) train có ≥50 nhãn dương ở mỗi h;
- (b) baseline tầng T hơn tỉ lệ nền ở h = 7 trên validation, KTC 95% của chênh AP (khối 4 tuần) nằm hẳn trên 0;
- (c) đối chứng âm: xáo nhãn trong từng origin của tập học thì lợi thế biến mất.

Nếu (b) trượt thì ghi là trượt, không đổi luật theo validation.

## 4. Đánh giá

- Cuốn chiếu: tại T' chỉ học origin T có T + h ≤ T'. Bỏ origin có T + h vượt mốc cuối của tập.
- Train chấm từ origin thứ 40; validation 07–12/2025, nhãn phải chín trước 01/01/2026.
- Chỉ số chính AP gộp, h = 7. Phụ: AUROC, P@5, Brier skill. Bootstrap ghép cặp theo khối 4 tuần (độ nhạy 2 và 6).
- Siêu tham số chọn trên train cuốn chiếu; validation chỉ chấm.
- MDE mô phỏng từ chênh AP ghép cặp trên train, quy về 50 origin của test. Lượng bài của test khác train nên MDE là ước lượng.

## 5. Đặc trưng

- **T**: mức 28 ngày; mức từng tuần (4); đà; gia tốc; độ biến động; tuổi; hạng; khoảng cách tới hạng K; số ngày từ bài cuối.
- **X**: thread; bài trên mỗi tác giả; tỉ lệ thread lớn nhất; tỉ lệ tác giả mới; tổng hoạt động của chủ đề.

## 6. Baseline

Tỉ lệ nền; mức 28 ngày; mức cùng độ dài h; đà; EWMA; co về trung bình (Poisson–Gamma); BERTrend phỏng theo; logistic T; boosting T; logistic và boosting T+X; TabPFN tầng T; Chronos-2 zero-shot. Mọi điểm được hiệu chuẩn bằng cùng một quy trình trên dự đoán ngoài mẫu trong quá khứ.

## 7. Tự phản biện

| Phản biện | Trả lời |
|---|---|
| Sửa cổng sau khi trượt là dời khung thành | Đúng là sửa sau khi thấy số train. Vì vậy giữ dòng "trượt" trong báo cáo, chứng minh ngưỡng cũ không đạt được bằng phép cấy, và thu hẹp lời khẳng định |
| Bài toán chỉ còn là "đoán narrative hạng 6 lên hạng 5"? | Một phần. Vì vậy baseline "mức hiện tại" là đối thủ chính, không phải tỉ lệ nền; nhãn chặt tách ca chỉ nhích hạng |
| 3–5 tác giả mà gọi là nổi bật? | Đây là số tác giả **đã xác nhận**; chỉ 8–9% bài được gán. Luôn báo kèm hạng và báo độ nhạy của sàn |
| 71 nhãn dương quá ít cho nhiều đặc trưng | Phạt mạnh, ít đặc trưng, báo MDE; validation được nối vào tập học khi chấm test |
| Test dày hơn train nhiều lần, sàn cố định sẽ lỏng | Khi đó điều kiện hạng quyết định, và hạng không phụ thuộc quy mô. Báo tỉ lệ nền theo tháng |
| Hòa hạng làm tập nổi bật phình ra | Sàn chặn đuôi hòa ở mức thấp; báo cỡ trung bình của tập nổi bật |
