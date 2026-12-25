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
