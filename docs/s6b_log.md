# Nhật ký thực nghiệm S6b (ghi theo thứ tự, không xóa)

**Lượt 1, train.** `scripts/explore/s6b_trial.py`. N = mô phỏng Top-5 từ trung bình hình học của mọi λ̂ chỉ dùng số đếm; S = thêm V1–V4 (không chọn biến thể); trộn = trung bình logit với logistic T, trọng số bằng nhau.

| ΔAP so với logistic T | h = 28 | h = 14 |
|---|---|---|
| trộn N | +0,020 (khối 4: 0,008–0,042; khối 8: 0,009–0,041) | +0,022 (0,003–0,038; 0,007–0,035) |
| trộn S | +0,028 (0,006–0,054; 0,012–0,051) | +0,030 (0,007–0,048; 0,009–0,047) |
| trộn S trừ trộn N | +0,008 (−0,011 đến 0,025) | +0,008 (−0,010 đến 0,025) |

Trước lượt này đã thử trên train: mô phỏng từng λ̂ riêng (7 mô hình, 2 horizon) và bản trộn của 4 mô hình, chưa có luật 3 thread và chưa có hệ số tuần.

**Ghi trước khi mở validation** (07–12/2025; S5 đã dùng cho mô hình thời gian, phần ngữ nghĩa chưa từng chấm): công thức giữ nguyên như trên, trừ sàn 4 tác giả ở h = 7 (bản đầu dùng nhầm 5). Phép so chính là trộn N trừ logistic T ở h = 28; phép so ngữ nghĩa là trộn S trừ trộn N. Đoạn này ngắn nên chỉ xem chiều và độ lớn, không đòi có ý nghĩa.

**Trước khi mở validation, sửa một điều:** 2.000 lần mô phỏng còn nhiễu (đổi seed làm AP của S ở h = 14 đi từ 0,255 xuống 0,230), nên tăng lên 20.000. Đã xem AP theo trọng số trộn trên train (0; 0,25; 0,5; 0,75; 1): mọi trọng số dương đều hơn logistic T, nặng về mô phỏng thì cao hơn. Vẫn giữ 0,5.

**Train với 20.000 lần mô phỏng** (seed 0): trộn N trừ logistic T là +0,016 ở h = 28 (khối 4: 0,003–0,038; khối 8: 0,003–0,037) và +0,025 ở h = 14 (0,007–0,040; 0,009–0,039). Đổi sang seed 1, kết luận không đổi.

**Validation, mở một lần** (h = 28: 761 hàng, 45 dương; h = 14: 823, 53; h = 7: 857, 47):

| ΔAP | h = 28 | h = 14 | h = 7 |
|---|---|---|---|
| trộn N trừ logistic T | −0,019 (−0,068 đến 0,021) | +0,002 (−0,038 đến 0,031) | −0,015 (−0,043 đến 0,026) |
| trộn S trừ trộn N | −0,002 (−0,018 đến 0,013) | +0,005 (−0,003 đến 0,011) | +0,008 (−0,017 đến 0,021) |

KTC khối 4. AP ở h = 28: logistic T 0,276; trộn N 0,257; trộn S 0,254; quay về trung bình 0,230.

**Kết luận: lợi ích trên train không lặp lại.** Mô phỏng đứng riêng còn kém logistic T ở h = 7 (−0,054; khối 4: −0,114 đến −0,004). Nhãn chặt nhích lên 0,005–0,007 ở cả ba horizon, nhưng KTC đều chứa 0. Vì thế **không** đem công thức này chấm lại test 2026. Validation từ đây coi như đã dùng.

**Thăm dò: dự báo trọn Top-5, kể cả narrative đang nổi bật** (`s7_whole_list.py`, mã ở tag `truoc-don-dep-s7`; train và validation). Tỉ lệ trúng ở h = 28: giữ nguyên bảng 28 ngày qua 0,74 (train), 0,65 (val); λ̂ số đếm 0,74 và 0,67; λ̂ có V3 0,74 và 0,64. Bài toán này dễ vì bảng xếp hạng ít đổi, và không mô hình nào hơn hẳn cách giữ nguyên. Vì vậy mục tiêu chính vẫn là narrative **chưa** nổi bật; con số trọn Top-5 chỉ dùng kèm và luôn đi cùng baseline "giữ nguyên".

## Ngữ nghĩa giúp khi nào (`scripts/explore/s7_when.py`)

Mức giảm độ lệch Poisson của V3 so với đối chứng đếm cứng 336 ngày (KTC khối 4):

| Nhóm | Train h = 28 / 14 / 7 | Validation h = 28 / 14 / 7 |
|---|---|---|
| Dưới 28 ngày tuổi | +0,072 / +0,060 / +0,050 (chỉ h = 7 có KTC trên 0) | +0,099 (0,026–0,177) / +0,068 (0,011–0,133) / +0,075 (0,022–0,134) |
| 28–84 ngày | +0,103 / +0,082 / +0,074 (đều trên 0) | **−0,082** / **−0,055** / 0,000 |
| Từ 182 ngày | +0,034 / −0,010 / +0,002 | −0,016 / +0,009 / +0,004 |

**Giả thuyết ghi ở `07_design.md` §3 (nhóm 28–84 ngày) bị bác bỏ**: đảo dấu trên validation. Nhóm dưới 28 ngày dương ở cả sáu phép đo. Nó được chú ý sau khi xem hai bảng này, nhưng có lý do độc lập từ trước: phản biện của Codex đã nêu đúng nhóm này, và tài liệu nói văn bản có ích nhất khi chưa có lịch sử.

**H6, ghi trước khi mở** (25/12/2026). Trên test 2026, với narrative có mặt trong kho dưới 28 ngày tại T, h = 28: V3 giảm độ lệch Poisson so với C336. Đạt khi KTC 95% trên 0 ở cả khối 4 và 8 tuần. λ̂ là bản niêm phong của S6, không khớp lại gì. h = 14 và 7 là phụ. Các nhóm tuổi khác chỉ để mô tả. **Phải khai**: test 2026 đã mở ở S6 cho H1 và H2 (mọi narrative), nên đây là lần xem thứ hai; riêng cách chia theo tuổi thì chưa từng xem. Mở một lần, không đổi mốc 28 ngày.

**Kết quả H6 trên test (mở một lần, sau commit b534e1e; bảng `reports/tables/s7_h6.txt`): ĐẠT.**

| h | V3 giảm thêm so với C336, narrative dưới 28 ngày | KTC khối 4 | KTC khối 8 |
|---|---|---|---|
| **28 (chính)** | **8,0%** (323 hàng, 88 narrative) | 4,3 đến 11,4 | 4,9 đến 11,0 |
| 14 | 6,4% | 1,1 đến 11,2 | 2,6 đến 10,4 |
| 7 | 5,4% | 1,4 đến 8,8 | 1,3 đến 8,9 |

Dương ở cả 9 phép đo (ba giai đoạn × ba horizon). Narrative từ 182 ngày: −0,2%, −1,9%, −1,7%.

**Giới hạn, thăm dò sau khi mở (`s7_h6_robust.py`):**
1. Bootstrap theo **narrative** thay vì theo tuần: KTC ở h = 28 là −1,2 đến 15,7, tức chứa 0. Kết quả tổng quát sang tuần khác thì vững, sang narrative khác thì chưa chắc. 53% số narrative được lợi; bỏ 5 narrative được lợi nhất còn 1,2%, bỏ 5 thiệt nhất thành 13,5%, bỏ cả hai nhóm 7,8%.
2. **Không giúp chọn Top-5**: ở h = 28 chỉ 2 trong 271 ứng viên dưới 28 ngày tuổi trở nên nổi bật. Đây là lợi ích ở dự báo số tác giả.
3. So với T+X (không có đối chứng 336 ngày) thì lợi ích ở h = 14 và 7 chỉ là 2,6% và 0,9%; một phần chênh lệch với C336 là do C336 kém đi ở nhóm này.
4. Cơ chế **giả định, chưa kiểm**: đặc trưng chiếu ngược (S3) tìm lại các bài cũ gần nghĩa có từ trước khi narrative vào kho, nên dựng được lịch sử mà phép đếm không có. Cần bỏ riêng S3, và một đối chứng chiếu ngược bằng khớp từ.

## Cơ chế của H6 (ghi trước khi chạy, 25/12/2026)

Đối chứng C336 đếm bằng kho của từng thời điểm cũ, nên narrative mới sinh có lịch sử bằng 0 ở đó. Bốn mô hình cùng bộ học với V3, đều thêm vào T+X + đếm cứng 336 ngày: **M1** chiếu ngược bằng embedding (S3); **M2** chiếu ngược bằng khớp từ (TF-IDF, tâm là các bài đã xác nhận trong 28 ngày cộng câu mệnh đề, ngưỡng đặt để tỉ lệ bài gần được gán bằng tỉ lệ của embedding); **M3** các họ ngữ nghĩa còn lại, bỏ S3; **M4** như M1 nhưng xáo giá trị giữa các narrative cùng tuần (giả dược).

Cách đọc: M1 hơn C336 mà M3, M4 thì không → lợi ích đến từ dựng lại lịch sử. M1 hơn M2 → cần hiểu nghĩa, khớp từ không đủ. M2 ngang M1 → lợi ích là của lịch sử, chưa thể quy cho hiểu nghĩa. Đo cả ba giai đoạn; trên test đây là thăm dò vì đã biết H6.

**Kết quả** (`reports/tables/s7_mechanism.txt`, `s7_mechanism_check.py`; narrative dưới 28 ngày, gộp ba giai đoạn; KTC khối 4):

| So với C336 | h = 28 | h = 14 | h = 7 |
|---|---|---|---|
| M1 chiếu ngược bằng embedding | +6,3% (0,5 đến 11,4) | +5,9% (2,1 đến 9,6) | +4,7% (2,0 đến 7,5) |
| M2 chiếu ngược bằng khớp từ | −0,1% | −0,7% | −0,2% |
| M3 ngữ nghĩa khác, bỏ S3 | +4,7% (−0,4 đến 9,6) | +2,1% (−1,1 đến 5,2) | +1,7% (−0,4 đến 3,8) |
| M4 giả dược (xáo S3) | +0,1% | −0,1% | 0,0% |
| **M1 so với M2** | **+6,5% (0,9 đến 11,7)** | **+6,5% (2,6 đến 10,4)** | **+4,9% (1,7 đến 8,5)** |

Ở khối 8, h = 28 gộp thì cận dưới của M1 so với C336 và so với M2 chạm nhẹ dưới 0 (−0,2 và −0,1%). Riêng test, h = 28: M1 +8,1% (4,2 đến 12,1), hơn M2 7,5% (3,4 đến 11,6).

- **Theo cách đọc ghi trước: lợi ích đến từ dựng lại lịch sử, và cần embedding; khớp từ không đủ.** Giả dược bằng 0.
- Khớp từ không phải đối thủ hình nộm: ở narrative già (≥364 ngày), nơi có lịch sử đếm thật để đối chiếu, tương quan Spearman là 0,34; embedding 0,71. Với số tác giả tương lai của narrative mới sinh (h = 28): 0,31 và 0,55.
- Bootstrap theo narrative, gộp ba giai đoạn (374–379 narrative): V3 so với C336 là 7,6% (0,6 đến 14,1), 6,4% (1,3 đến 11,0), 5,4% (2,1 đến 8,6), đều trên 0; riêng test ở h = 28 vẫn chứa 0. Gộp thì có train và validation, tức phần dữ liệu đã gợi ra H6.
- **Còn một lối giải thích phải loại**: tâm narrative và nhãn đều qua cùng một không gian embedding (bài phải gần tâm rồi LLM mới xác nhận), nên embedding có lợi thế sân nhà so với TF-IDF. Kiểm bằng nhãn của bộ gán thứ hai (MiniLM + phi-4) khi Kaggle xong.

## Kiểm H6 bằng bộ gán thứ hai (ghi trước khi có nhãn, 25/12/2026)

Mục đích: loại lối giải thích "lợi thế sân nhà" (nhãn và đặc trưng cùng đi qua embedding Qwen). Dự báo giữ nguyên bản đã niêm phong; chỉ số tác giả trong [T, T+h) được đếm lại bằng MiniLM + phi-4 (`06_design.md` §12).

- Hai bộ gán có mức gán khác nhau, nên mỗi mô hình được nhân **một** hệ số chung (tổng số tác giả thật chia tổng dự báo, tính trên nhóm đang chấm) trước khi tính độ lệch Poisson; luật như nhau cho mọi mô hình. Phụ: Spearman trung bình trong tuần.
- **Phép chính**: narrative dưới 28 ngày, h = 28, V3 so với C336. Phụ: M1 so với C336, M1 so với M2; h = 14, 7.
- **Cách đọc**: giảm dương và KTC khối 4, 8 trên 0 → lợi ích không phải do sân nhà. Dương nhưng KTC chứa 0 → cùng chiều, chưa loại được. Không dương → phải ghi H6 chỉ đúng với nhãn đo bằng Qwen.
- Bộ gán thứ hai yếu (chỉ trúng 18% ở khâu chọn câu) nên kéo hiệu ứng về 0; không đạt không tự nó chứng minh là sân nhà. Đây vẫn là dữ liệu test đã xem ở H6.

**Kết quả** (`reports/tables/s7_h6_second.txt`): **H6 không được xác nhận bằng nhãn thứ hai.** Narrative dưới 28 ngày, giảm độ lệch (KTC khối 4):

| | h = 28 | h = 14 | h = 7 |
|---|---|---|---|
| V3 so với C336 (chính) | +0,5% (−4,0 đến 5,1) | −4,3% (−10,5 đến 2,0) | −0,2% (−5,6 đến 5,2) |
| M1 so với C336 | +2,0% (−3,2 đến 6,5) | −0,2% | +1,2% |
| M1 so với M2 | +2,3% (−3,0 đến 6,7) | +0,3% | +0,7% |

- Theo cách đọc ghi trước: h = 28 dương nhưng KTC chứa 0, nên **chưa loại được lợi thế sân nhà**; mức 0,5% thực tế là không thấy lợi ích, và h = 14, 7 không dương.
- Hai bộ gán khác nhau nhiều: gán 4,7% và 7,1% số bài; khi cả hai cùng gán thì chỉ 51,5% cùng narrative. Vì vậy kết quả này không chứng minh H6 sai, nhưng cũng không còn cơ sở nói H6 đúng độc lập với cách đo.
- Cách viết trong báo cáo: lợi ích ở narrative mới sinh **chỉ thấy khi nhãn đo bằng bộ gán chính (Qwen)**.

## Bộ gán nào đúng? (ghi trước khi chấm, 25/12/2026)

Hai bộ gán bất đồng nhiều, nên phải biết nhãn nào đo đúng narrative. Đơn vị là cặp (bài, câu mệnh đề) trong [T, T+28) của các origin test, chia ba tầng: **cả hai** cùng gán, **chỉ bộ chính**, **chỉ bộ thứ hai**; mỗi tầng chia narrative dưới 28 ngày tuổi và còn lại. Rút 75 cặp mỗi ô (450 cặp), mỗi bài một lần, xáo lẫn, người chấm không biết nguồn. Codex và Claude chấm theo luật S/O/D của S4 (không bên nào thuộc họ Qwen hay phi); chỉ cả hai cùng cho S mới tính là đúng.

- **Đo**: precision từng bộ (gộp tầng theo số cặp thật); độ phủ tương đối (phần cặp đúng của hợp hai bộ mà mỗi bộ giữ được). KTC bootstrap theo narrative.
- **Cách đọc**: precision bộ chính cao hơn, KTC của chênh lệch trên 0, ở cả hai nhóm tuổi → nhãn chính đáng tin hơn, và việc H6 không lặp lại có thể do bộ thứ hai nhiễu (không chứng minh H6). Ở nhóm mới sinh không hơn → H6 bị bỏ khỏi kết luận. Precision bộ chính dưới 0,6 ở bất kỳ nhóm nào → phải xem lại cách gán trước khi viết báo cáo.
- Có đọc bài thuộc giai đoạn test để kiểm nhãn; không dùng kết quả này để chọn mô hình dự báo.

**Kết quả chính thức** (đủ 450 cặp hai phiếu, κ giữa hai người chấm 0,48; thay số tạm trên 300 cặp). Cả hai bên cho S: precision bộ chính 0,76 (0,68 đến 0,86), bộ thứ hai 0,62 (0,52 đến 0,72). Mới sinh: 0,84 và 0,66, chênh 0,18 (0,07 đến 0,30). Còn lại: 0,76 và 0,62, chênh 0,14 (0,01 đến 0,28). **Theo tiêu chuẩn trên: đạt ở cả hai nhóm tuổi, nhãn chính đáng tin hơn**; H6 không lặp lại có thể do bộ thứ hai nhiễu, nhưng điều này không chứng minh H6. Precision bộ chính trên 0,6 ở mọi nhóm. Ở số tạm, nhóm còn lại chưa đạt (KTC chứa 0); nay đạt sát nút. Gần như không có cặp trái lập trường. **Điểm yếu**: bộ chính chỉ giữ được khoảng 49% cặp đúng của hợp hai bộ (bộ thứ hai 60%), và 37% ở narrative mới sinh (73%); tức nó đúng hơn nhưng bỏ sót nhiều hơn. Phép này chấm từng cặp bài–câu, không chấm hướng tăng/giảm.

## Hỏi lại đúng ý tưởng gốc: thảo luận đi về hướng nào? (thăm dò, train và validation, 25/12/2026)

Người dùng nhắc `DE_TAI.txt` chỉ là ý tưởng; câu hỏi thật là trong một chủ đề, thảo luận sẽ đi hướng nào. `scripts/explore/s7_direction.py` (mã ở tag `truoc-don-dep-s7`) đo hướng thị phần của narrative có ≥3 tác giả, dùng λ̂ có sẵn (nhãn bộ chính).
- h = 28: đúng hướng 0,65–0,69, AUC 0,68–0,72. **Luôn đoán "giảm" đã đúng 0,63 (train), 0,60 (validation)**; so với mức trung bình dài hạn (AUC 0,69 và 0,68), mô hình học hơn 0,03–0,04 AUC, chưa kiểm định.
- V3 so với C336: AUC 0,72 và 0,68 trên train, 0,71 và 0,72 trên validation: ngữ nghĩa chưa cho lợi ích nhất quán.
- Bức tranh chung (khoảng cách phân bố): V3 tốt hơn "giữ nguyên" 7,8% trên train, 5,3% trên validation (KTC chứa 0).
