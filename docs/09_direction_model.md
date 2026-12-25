# 09 — Mô hình đoán hướng: lên, giữ, xuống (S6b)

> **Bản nháp gợi ý của session trước, không ràng buộc.** Session 6b tự thiết kế: được đổi nhãn, đối thủ, mô hình, thước đo hoặc viết lại từ đầu, miễn là chốt tiêu chuẩn và commit trước khi chạy.

Viết 25/12/2026, **trước khi khớp mô hình nào**; mới chỉ xem tỉ lệ lớp trên train. Không dùng dữ liệu 2026. Không dùng đặc trưng ngữ nghĩa ở bước dự báo.

## 1. Bài toán
Tại T, với mỗi narrative có ít nhất 3 tác giả trong 28 ngày qua, đưa ra P(lên), P(giữ), P(xuống) cho h = 7, 14, 28 ngày. h = 28 là chính.

**Nhãn.** r = số tác giả trung bình của các cửa sổ dài h ngày trong 28 ngày qua; y = số tác giả trong [T, T+h). "Hướng" là phần của narrative trong thảo luận của chủ đề, nên mức giữ nguyên là e = r·Σy/Σr (tổng trên mọi narrative của kho tại T).

z = 2(√(y+3/8) − √(e+3/8)) / √(1 + h/28); **lên** khi z > 1, **xuống** khi z < −1, còn lại **giữ**.

- Căn bậc hai làm phương sai của số đếm Poisson gần như không đổi (Anscombe 1948, bài gốc), mẫu số tính cả nhiễu của mức hiện tại. "Giữ" nghĩa là *thay đổi không vượt quá may rủi khi đếm* (khoảng một độ lệch chuẩn), nên 20 → 22 không bị gọi là lên.
- Kiểm chứng được: hết horizon, đếm lại là biết đúng sai.
- Tỉ lệ trên train ở h = 28: lên 12%, giữ 59%, xuống 29%; h = 14: 10/63/27; h = 7: 9/72/19.
- Đã loại: tăng hay giảm hai lớp (D1: narrative nhỏ đổi chiều chỉ vì nhiễu); số tuyệt đối (cả chủ đề lên xuống theo mùa), giữ làm phép độ nhạy.

## 2. Đối thủ
- **Tỉ lệ nền**: tần suất ba lớp trong các nhãn đã chín.
- **Về trung bình**: logistic ba lớp trên log r và log số tác giả dài hạn (336 ngày, quy về 28 ngày). Đây là đối thủ phải vượt, vì phần lớn khả năng đoán hướng có thể chỉ là hồi quy về trung bình.
- **Luôn đoán lớp đông nhất**: chỉ cho tỉ lệ đúng.

## 3. Bốn mô hình, không thêm
- **A, từ số người**: λ̂ của C336 (boosting Poisson, đã có) và phân bố nhị thức âm với độ phân tán ước lượng trên nhãn đã chín; tính xác suất rơi vào ba vùng. Σy chưa biết thay bằng Σλ̂.
- **B, logistic ba lớp** trên đặc trưng thời gian, xã hội và số đếm dài hạn. Mức phạt chọn trên nhãn đã chín, bốn mức.
- **C, boosting ba lớp** trên cùng đặc trưng; độ sâu 2, 100 vòng, học 0,05, lá tối thiểu 40.
- **D, trung bình cộng** của A, B, C.

Học cuốn chiếu: tại T chỉ dùng hàng có T' + h ≤ T. Chấm train từ origin thứ 39 như S5; validation là 07–12/2025.

## 4. Thước đo và luật
- Chính: **RPS** (ranked probability score) vì ba lớp có thứ tự: đoán lên mà xuống bị phạt nặng hơn đoán lên mà giữ. Phụ: log loss, tỉ lệ đúng, bảng nhầm lẫn, hiệu chuẩn.
- **Chọn** một mô hình có RPS thấp nhất ở h = 28 trên train. Validation chỉ để xác nhận, không chọn lại.
- **Lời đoán chắc**: gọi "lên" hoặc "xuống" khi xác suất lớp đó ≥ 0,6. Cùng số lời đoán, so với đối thủ về trung bình (lấy các lời đoán hướng mạnh nhất của nó).

Đạt khi, ở h = 28:
1. *Đoán được hướng*: RPS thấp hơn tỉ lệ nền, KTC 95% khối 4 và 8 tuần trên 0, ở cả train và validation.
2. *Hơn hồi quy về trung bình*: RPS thấp hơn đối thủ này ở cả hai giai đoạn và KTC trên 0 ở train.
3. *Tin được*: lời đoán chắc đúng ≥ 60% ở cả hai giai đoạn, phủ ≥ 10% số hàng, và sai ngược chiều ≤ 10%.
4. *Xác suất thật*: sai số hiệu chuẩn (ECE, 5 nhóm, trung bình ba lớp) ≤ 0,05 trên train và ≤ 0,08 trên validation.

Báo cả bốn, kể cả khi trượt. Validation đã được dùng nhiều lần cho câu hỏi khác, nên là xác nhận yếu.
