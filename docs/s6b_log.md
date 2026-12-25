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

**Thăm dò: dự báo trọn Top-5, kể cả narrative đang nổi bật** (`s7_whole_list.py`, train và validation). Tỉ lệ trúng ở h = 28: giữ nguyên bảng 28 ngày qua 0,74 (train), 0,65 (val); λ̂ số đếm 0,74 và 0,67; λ̂ có V3 0,74 và 0,64. Bài toán này dễ vì bảng xếp hạng ít đổi, và không mô hình nào hơn hẳn cách giữ nguyên. Vì vậy mục tiêu chính vẫn là narrative **chưa** nổi bật; con số trọn Top-5 chỉ dùng kèm và luôn đi cùng baseline "giữ nguyên".

## Ngữ nghĩa giúp khi nào (`scripts/explore/s7_when.py`)

Mức giảm độ lệch Poisson của V3 so với đối chứng đếm cứng 336 ngày (KTC khối 4):

| Nhóm | Train h = 28 / 14 / 7 | Validation h = 28 / 14 / 7 |
|---|---|---|
| Dưới 28 ngày tuổi | +0,072 / +0,060 / +0,050 (chỉ h = 7 có KTC trên 0) | +0,099 (0,026–0,177) / +0,068 (0,011–0,133) / +0,075 (0,022–0,134) |
| 28–84 ngày | +0,103 / +0,082 / +0,074 (đều trên 0) | **−0,082** / **−0,055** / 0,000 |
| Từ 182 ngày | +0,034 / −0,010 / +0,002 | −0,016 / +0,009 / +0,004 |

**Giả thuyết ghi ở `07_design.md` §3 (nhóm 28–84 ngày) bị bác bỏ**: đảo dấu trên validation. Nhóm dưới 28 ngày dương ở cả sáu phép đo. Nó được chú ý sau khi xem hai bảng này, nhưng có lý do độc lập từ trước: phản biện của Codex đã nêu đúng nhóm này, và tài liệu nói văn bản có ích nhất khi chưa có lịch sử.

**H6, ghi trước khi mở** (25/12/2026). Trên test 2026, với narrative có mặt trong kho dưới 28 ngày tại T, h = 28: V3 giảm độ lệch Poisson so với C336. Đạt khi KTC 95% trên 0 ở cả khối 4 và 8 tuần. λ̂ là bản niêm phong của S6, không khớp lại gì. h = 14 và 7 là phụ. Các nhóm tuổi khác chỉ để mô tả. **Phải khai**: test 2026 đã mở ở S6 cho H1 và H2 (mọi narrative), nên đây là lần xem thứ hai; riêng cách chia theo tuổi thì chưa từng xem. Mở một lần, không đổi mốc 28 ngày.
