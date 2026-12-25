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

## 8. Sửa trước khi code (25/12/2026, chỉ dùng train; **thay** phần tương ứng ở trên)

Nguồn: người dùng cho tự chọn horizon; phản biện của GPT-6.2 (`docs/external/s5_critique_codex.md`).

1. **Horizon: 14 ngày là chính, 7 và 28 là phụ, bỏ 3.** Trên train, K = 5:

| h | Nhãn dương | AP nền | AP mức 28 ngày | AP logistic T | AUC mức / logistic | Origin test độc lập (gần đúng) |
|---|---|---|---|---|---|---|
| 3 | 51 | 0,030 | 0,153 | 0,157 | 0,78 / 0,77 | – |
| 7 | 71 | 0,041 | 0,190 | 0,210 | 0,77 / 0,77 | 50 |
| **14** | 107 | 0,060 | 0,171 | 0,202 | 0,70 / 0,73 | 25 |
| 28 | 156 | 0,081 | 0,127 | 0,166 | 0,59 / 0,70 | 12 |

   h = 14 được chọn vì: nhiều nhãn dương hơn h = 7 một nửa; dùng cùng sàn (5 / 3) với cửa sổ quá khứ; đếm trọn bằng kho đóng băng tại T; còn khoảng 25 giai đoạn không chồng nhau trong test. Không chọn theo AP cao nhất (đó là h = 7). h = 3 bị bỏ vì sàn 3 người và ít nhãn nhất.
   - h = 28 có hai cửa sổ dài bằng nhau, là nơi "mức hiện tại" yếu nhất và mô hình có đất nhất. Điểm chấm sẵn chỉ tới T+14, nên bài trong [T+14, T+28) được đếm bằng kho T+14, chỉ nhận narrative đã có ở T. Hai kho cách nhau một tuần gán giống nhau 92% số bài. Vì thước đo bị nối, h = 28 chỉ là kết quả phụ.
2. **Nhãn dương dù hạng đứng yên.** Cửa sổ quá khứ dài hơn cửa sổ tương lai nên một narrative có thể trượt sàn ở quá khứ rồi đạt sàn mà hạng không đổi. Báo tách ba loại: *vượt hạng*, *chỉ qua sàn*, và tỉ lệ đạt nhãn chặt.
3. **Kỳ vọng của nhãn chặt**: (ΣA_i + 0,5) / (ΣN + 1) × N tương lai, N là số tác giả khác nhau của từng cửa sổ.
4. **Null thứ hai**: giữ C_T, rút lại thread tương lai từ 28 ngày quá khứ. Null này coi thị phần quá khứ là đúng tuyệt đối nên đánh giá thấp nhiễu; báo cạnh null hoán vị.
5. **G4(c)** đổi thành: so chênh AP quan sát với phân bố khi xáo nhãn trong từng origin (200 lần), cần p < 0,05. Phép này giữ nguyên khác biệt giữa các tuần, nên kiểm đúng khả năng xếp hạng **trong** tuần.
6. **G4(a), (b)** áp dụng ở horizon chính mới (14). **H1** cũng chuyển sang h = 14.
7. **MDE**: rút khối 4 tuần từ dự đoán ngoài mẫu trên train đến đủ số origin của test, cấy cải thiện, kiểm sai lầm loại I ở hiệu ứng 0. Độ nhạy khối 2 và 8.
8. "Phần dự báo được là cường độ nền" là **giả thuyết phù hợp với số liệu**, chưa phải kết luận.
9. **Tỉ số "nhãn / null" không phải thước đo tốt.** Ở cửa sổ cách nhau 26–39 tuần, tỉ số vẫn 0,7–1,1.

## 9. Horizon chính là 28 ngày (25/12/2026, chốt trước khi tính nhãn validation; **thay** §8.1 và §8.6)

Người dùng nhận xét: hướng thảo luận mới không hình thành trong vài ngày mà cỡ một tháng, và thường cần một tác động từ ngoài (ví dụ một mô hình mạnh ra mắt). Kiểm trên train:

| h | Nhãn dương | Tương quan (số ca nổi lên mỗi origin, mức tăng lượng bài của cả chủ đề) | Thread lớn nhất chiếm bao nhiêu bài của ca dương |
|---|---|---|---|
| 7 | 71 | 0,32 (p < 0,001) | 0,37 |
| 14 | 107 | 0,36 (p < 0,001) | 0,32 |
| **28** | 156 | −0,06 (p = 0,51) | 0,29 |

1. Ở h = 7 và 14, sàn cố định làm tuần đông bài sinh nhiều nhãn hơn: nhãn đo lẫn độ sôi động của chủ đề. Ở 28 ngày điều đó biến mất.
2. Hai cửa sổ 28 ngày dài bằng nhau, cùng sàn: "bốn tuần qua chưa nổi bật, bốn tuần tới nổi bật". Đây là phát biểu tự nhiên nhất và chữa hẳn lỗi ở §8.2.
3. Trôi thị phần giữa hai cửa sổ 28 ngày chỉ rõ khi đếm bằng khoảng cách (z = 1,4 ở 4 tuần, 2,1 ở 8 tuần); với bài đã xác nhận thì yếu (z ≈ 0,5). Vậy số liệu **phù hợp** với thang một tháng, chưa chứng minh.
4. MDE thử ở h = 28 ngang h = 14 (khoảng 0,06 AP).

**Cái giá**: phần [T+14, T+28) đếm bằng kho T+14 (§8.1); origin kề nhau chồng nhãn 3/4, test chỉ có khoảng 12 giai đoạn độc lập, nên khối bootstrap chính vẫn là 4 tuần và phải báo thêm khối 8.
G4 và H1 áp dụng ở h = 28. h = 14 và 7 là phụ.

**Tác động từ ngoài.** Không dự báo được cú sốc chưa xảy ra. Hệ thống chỉ có thể nhận ra cú sốc **đã** bắt đầu trước T. S6 thử đặc trưng "chủ đề vừa tăng đột ngột" và "từ mới xuất hiện"; S7 tách lỗi do sự kiện ngoài.

## 10. Kiểm chứng horizon (ghi luật trước khi chạy, 25/12/2026)

§9 mới là giả thuyết: người dùng yêu cầu thực nghiệm, không chốt theo cảm nhận. Chỉ dùng train; so h = 3, 7, 14, 21, 28, 42 trên **cùng các origin**. Mã: `scripts/s5_horizon.py`.

- **A. Thay đổi có thật không** (chính): chia ngẫu nhiên thread thành hai nửa, đo độ lệch thị phần (tương lai so với 28 ngày trước) của từng narrative ở mỗi nửa, lấy tương quan. Nhiễu thread cho 0. Đếm cặp (tác giả, thread) để số đếm cộng được; bỏ narrative sinh trong 28 ngày trước T, vì lúc sinh chúng được chọn do đông bất thường.
- **B. Nhãn có lẫn độ sôi động của chủ đề không**: tương quan số ca dương với mức tăng lượng bài.
- **C. Có gì để học ngoài mức hiện tại không**: AP logistic T trừ AP mức 28 ngày, KTC khối 4 tuần.
- **D. Đủ mẫu**: số nhãn dương và số giai đoạn test không chồng nhau.

**Luật chọn**: trong các h có D ≥ 100 nhãn dương và ≥ 10 giai đoạn test, lấy h có A cao nhất; nếu KTC của A chồng nhau thì lấy h có |B| nhỏ nhất. Nếu A không khác 0 ở mọi h thì ghi rõ rằng không h nào được chứng minh là đúng thang thời gian.

## 11. Kết quả lượt đầu và sửa thước đo (25/12/2026)

Lượt đầu (`reports/tables/s5_horizon_stitched.md`) cho A tăng theo h và luật §10 chọn 28. **Kết quả này không dùng được**, vì hai đối chứng thêm sau đó:
- Dùng đúng một kho, A không tăng theo khoảng cách giữa hai cửa sổ (0,049 → 0,052).
- Giữ nguyên h = 14 và bài, chỉ đếm tương lai bằng kho T+14 thay vì kho T: A nhảy từ −0,006 lên 0,071 (đã xác nhận) và từ 0,062 lên 0,180 (gần nghĩa). Tâm kho dịch chuyển tạo "thay đổi" giống nhau ở cả hai nửa.

Vậy cách nối kho ở §8.1 làm bẩn cả phép đo lẫn nhãn h = 28. **Sửa**: chấm bù 7.603 cặp (bài trong [T+14, T+28), narrative gần nhất theo kho T) bằng đúng hai mô hình, lời nhắc và ngưỡng đã khóa ở S4. Điểm bù ở `data/interim/s5`, không đụng tệp nào trong `s4_lock.json`. Mọi h từ nay được đếm trọn bằng kho đóng băng tại T.

Chạy lại §10 với **đúng luật chọn cũ**, h ∈ {3, 7, 14, 21, 28}; bỏ 42 vì chưa đủ điểm và chỉ có 8 giai đoạn test. Horizon chính chỉ được chốt sau lượt này.
Phải khai: bảng việc gồm cả giai đoạn test (thuê GPU một lần, như ngoại lệ ở `04_design.md` §9.19); chỉ xem tổng số cặp.

## 12. Chốt horizon: 28 ngày là chính (25/12/2026, trước khi tính nhãn validation)

Kho đóng băng tại T cho mọi h; điểm bù khớp điểm khóa trên 2 × 100 cặp đối chứng (tương quan 1,0000; lệch lớn nhất 0,12 log-odds với 14B, 0,09 với 32B). Bảng: `reports/tables/s5_horizon.md`.

Áp luật §10:
- **D** loại h = 3 (48 nhãn dương) và h = 7 (67). Còn 14 (105 nhãn; 25 giai đoạn test), 21 (119; 16), 28 (159; 12).
- **A** (gần nghĩa) cao nhất ở 28: 0,079, nhưng KTC chồng với 14 (0,062) và 21 (0,073).
- Nên dùng **B**: 28 có |B| nhỏ nhất (−0,06; h = 14 là 0,38, KTC không chứa 0). → **h = 28 là chính; 14 và 7 là phụ.**

Phải khai:
1. Trên **bài đã xác nhận, A không khác 0 ở bất kỳ h nào**. Không horizon nào được chứng minh là "đúng thang thời gian" của narrative. A cũng tăng theo cỡ cửa sổ đơn giản vì đếm được nhiều hơn; đối chứng một kho không cho thấy A tăng theo khoảng cách.
2. Luật §10 không nói rõ dùng cột A nào khi hai cột bất đồng. Ở đây hai cột cho cùng kết quả (28 cao nhất, KTC chồng nhau).
3. C ủng hộ lựa chọn này: logistic hơn mức hiện tại 0,098 AP (KTC 0,041–0,154), lớn nhất trong các h. C không nằm trong luật chọn.
4. Test ở h = 28 chỉ có khoảng 12 giai đoạn không chồng nhau.

## 13. Sửa sau `leakage-auditor` và giao thức khóa (25/12/2026, trước khi tính nhãn validation)

**Đính chính §10 và §12: chọn h = 28 không phải đăng ký trước.** Khi viết luật §10, số nhãn dương và cột B của h = 7, 14, 28 đã được thấy (§8, §9). Vì vậy ngưỡng "≥100 nhãn dương" và luật phá hòa theo |B| đặt ra khi đã đoán được h nào có lợi; git cũng không tách được thứ tự vì cả hai nằm chung một commit. §12 chỉ là **kiểm tra lại bằng thước đo đã sửa**, trên train. Điều còn đúng: h được chốt trước khi tính nhãn validation và trước mọi đặc trưng ngữ nghĩa. h = 7 và 14 luôn được báo cạnh h = 28.

**Giao thức khóa** (tag `s5-lock`; không đổi theo validation hay test):

| Mục | Giá trị |
|---|---|
| Horizon | 28 chính; 14 và 7 phụ |
| Nổi bật | dưới 5 narrative có nhiều tác giả hơn hẳn; sàn 4/3, 5/3, 5/3 (tác giả/thread) ở 7, 14, 28 ngày |
| Ứng viên | ≥2 tác giả trong 28 ngày, chưa nổi bật trong 28 ngày đó |
| Mô hình xét G4 | logistic tầng T, C = 1,0 (chọn trên train) |
| **H1** | AP(T+X+S) > AP(T+X) ở h = 28, trên test, **bộ học logistic**; lưới 4 mức phạt, chọn trên train. Boosting là kết quả phụ |
| Vì sao logistic | AP cuốn chiếu trên train ở h = 28: 0,229 so với 0,223 (TX), 0,241 so với 0,211 (T) |
| So sánh phải báo kèm | với "quay về trung bình" và "mức 28 ngày" |

**G4 trên validation** (22 origin ở h = 28, chỉ khoảng 5–6 giai đoạn rời nhau):
- (a) ≥50 nhãn dương train ở mỗi h.
- (b) logistic T hơn tỉ lệ nền, KTC 95% nằm hẳn trên 0 ở **cả khối 4 và khối 8 tuần**. Với ít khối như vậy, KTC bootstrap thường hẹp hơn thực tế; phải ghi kèm. Hơn tỉ lệ nền là mức tối thiểu, nên kết quả chính cần đọc là chênh so với "mức 28 ngày" và "quay về trung bình".
- (c) xáo nhãn trong từng origin, p < 0,05. Phép xáo nay **giữ chuỗi nhiều tuần của mỗi narrative**, vì xáo độc lập từng tuần cho p quá nhỏ khi nhãn chồng 3/4 (test `test_shuffle_p_is_calibrated...`).
- Trượt thì ghi trượt, không sửa luật.

**Khai thêm**
- Khi chấm validation, origin train có nhãn vắt qua 01/07/2025 (4 origin ở h = 28) vẫn được học **sau khi nhãn chín** (T + h ≤ T'). Chúng chỉ bị loại khi chọn thiết kế và siêu tham số trên train.
- Độ nhạy khối là 2 và 8 (thay "2 và 6" ở §4).
- MDE hiện đo TX so với T, vì tầng S chưa có. S6 tính lại cho cặp của H1 trên train trước khi mở test.
- Poisson–Gamma cộng tác giả theo tuần nên đếm trùng người; đó là một baseline gần đúng. Ở h = 28, "Mức h ngày gần nhất" trùng "Mức 28 ngày".
- Điểm bù có mã băm ở `configs/s5_lock.json`; mã từ chối tệp khác bản khóa.
- Số nhãn dương ở h = 28 cùng cỡ khi đổi sàn (chưa chấm mô hình nào ở sàn khác): sàn 4/2 cho 176 nhãn dương, 6/4 cho 147, luật chính 159.

## 14. Kết quả validation (chấm một lần sau tag `s5-lock`, 25/12/2026)

Bảng: `reports/tables/s5_baselines_val.md`. Mã trong `src/` và cấu hình không đổi từ lúc khóa.

- **G4 sửa: đạt.** (a) 71 / 107 / 159 nhãn dương train. (b) h = 28: logistic T có AP 0,276, nền 0,059; chênh 0,217, KTC 0,132–0,333 (khối 4) và 0,149–0,320 (khối 8). (c) p = 0,001.
- **G4 bản đầu vẫn trượt** (thật/null khoảng 1, cần 3).
- So với đối thủ thật ở h = 28: logistic T hơn "quay về trung bình" 0,046 (KTC 0,018–0,091); hơn "mức 28 ngày" 0,029 nhưng KTC **chứa 0** (−0,017 đến 0,072). Trên train thì ngược lại: hơn rõ mức 28 ngày, chưa rõ với quay về trung bình. Vậy **chưa công thức đơn giản nào bị vượt chắc chắn trên cả hai tập**; hai phép so này là phụ, chưa hiệu chỉnh đa so sánh.
- Ở h = 14, công thức "quay về trung bình" (0,236) ngang logistic T (0,231).
- Tầng X gần như không thêm gì (+0,004; KTC −0,020 đến 0,035).
- TabPFN cao nhất (0,293) nhưng chưa phân biệt được với logistic T (KTC −0,068 đến 0,110). H1 vẫn dùng logistic như đã khóa.
- Chỉ 45 nhãn dương và khoảng 5–6 giai đoạn rời nhau, nên KTC có thể hẹp hơn thực tế.

## 15. Tiêu chí đạt của H1 (chốt 25/12/2026: sau validation, trước khi có đặc trưng tầng S nào và trước khi mở test)

H1 **đạt** khi chênh AP ghép cặp (T+X+S trừ T+X, logistic, h = 28, gộp mọi origin test) có KTC 95% hai phía nằm hẳn trên 0 ở **cả khối 4 và khối 8 tuần** (2.000 lần rút, seed trong cấu hình). Chỉ đạt một khối thì ghi là **không đạt**, báo cả hai KTC và MDE. Các phép so khác (h = 7, 14; boosting; với công thức đơn giản) là phụ, hiệu chỉnh Holm. Dùng đúng tiêu chuẩn khắt khe của G4(b) để không phải chọn khối sau khi thấy test.
