# Luật chấm sơ bộ đợt 30/11/2026 (ghi 26/12/2026, trước khi gán bài mới hay xem số nào)

Không thay hai luật cũ (`2026-12-25_h28_scoring.md`, `2026-12-26_level_scoring.md`). **Kết quả chính thức là lần chấm sau 07:00 ngày 28/12 (giờ Việt Nam); báo cả hai lần, dù khác nhau.**

- **Phạm vi**: chỉ origin 30/11/2026. Bài đăng trong [30/11, 26/12) giờ UTC, tức **26/28 ngày**. Luôn gọi là "sơ bộ, thiếu 2 ngày". Bài mới của hai origin 07/12 và 14/12 có thể được gán cùng lúc để đỡ thuê máy, nhưng **không tính số nào** cho hai origin đó.
- **Dự báo và đối thủ**: đúng các tệp ở hai luật cũ (sha256 bắt đầu `255cac98`). Không khớp lại, không co dự báo về 26 ngày.
- **Mức thảo luận (chính)**: độ lệch Poisson, mỗi mô hình quy về cùng tổng thật của 26 ngày, mọi narrative còn sống có đủ dự báo; kèm nhóm n28 ≥ 3. Hệ thống so với *giữ nguyên* và so với *trộn*. Quy về cùng tổng nên thiếu 2 ngày chỉ ảnh hưởng nếu thị phần đổi trong 2 ngày đó.
- **Hướng**: nhãn theo `09_forecast.md` §1, α = 0,2, n ≥ 3, mốc là tỉ lệ tổng 26 ngày sau / 28 ngày trước. RPS, hệ thống so với *trộn* và *tỉ lệ nền*.
- **Số người (CRPS)**: báo kèm nhưng **không dùng để kết luận**, vì số thật còn thiếu 2 ngày trong khi dự báo tính cho 28 ngày.
- **Hai bộ gán báo cạnh nhau, không chọn.** Bộ hai (MiniLM + phi-4): mức chấm bằng c của bộ hai; hướng thì cả n và c của bộ hai, n lấy từ kho của origin 02/11 như `scripts/s6b_ruler.py`, nên chỉ có narrative đã sống từ lúc đó.
- Một origin, khoảng 40 hàng cho hướng: chỉ báo số, dấu và từng ca. Không kiểm định, không gọi là chứng minh.
- **Đã nằm trong dữ liệu lúc đăng ký**: 21/26 ngày. Dự báo không dùng phần đó, nhưng đây không phải origin sạch nhất.

## Bài mới (21–25/12) được xử lý thế nào
- Tải ngày 26/12 vào `data/registered/`; cùng mã làm sạch, vòng lọc rộng, từ vựng tháng 12 đã khóa, bộ dò mệnh đề, kho đóng băng, hai mô hình kiểm và ngưỡng đã khóa. Phần trước 21/12 lấy nguyên nhãn đã khóa.
- **Khác biệt phải khai**: trọng số bộ lọc chủ đề không được lưu ở S2 nên phải học lại, cùng nhãn, tham số và seed; GPU không cho kết quả trùng từng bit. Đo bằng 4.000 bài 01–20/12 đã có quyết định khóa. Nếu trùng quyết định dưới 95% thì báo thêm bản chỉ dùng 21 ngày đã khóa. Trọng số lần này được giữ để chấm mọi đợt sau.
- Mã chấm được kiểm trước bằng cách dựng lại đúng số đếm và nhãn đã lưu của các origin đã chín.
- Thấy số rồi thì không đổi mô hình, dự báo hay luật này. Sửa lỗi mã thì khai ở `docs/07_disclosure.md`.

## Làm rõ, ghi 26/12/2026 trưa, vẫn trước khi gán bài mới hay xem số nào
Theo bản soát của `leakage-auditor`; không đổi phép chấm nào ở trên.
- Nhóm "n28 ≥ 3" của *mức thảo luận* luôn dùng n của bộ chính, kể cả khi chấm bằng bộ hai (n đó quyết định dự báo có hướng hay không).
- Bảng có thêm cột ngoài các phép so đã định (bỏ ngữ nghĩa; giữ nguyên ở phần hướng). Các cột đó chỉ để tham khảo, **không dùng để kết luận**.
- Bài 21–25/12 giữ nguyên quyết định lọc chủ đề của lần này ở mọi lần chấm sau; bài tải thêm được chấm bằng trọng số đã lưu, không học lại.
- Nhóm "n28 ≥ 3" quy tổng **trong nhóm**, đúng cách của S7 (`s7_arbiter_report.py`, Q4): câu hỏi là chia đúng phần giữa các narrative của nhóm. Sai số phân bổ giữa nhóm và phần còn lại chỉ nằm ở dòng "mọi narrative" (dòng chính).
- Hệ thống được chấm bằng đúng số đã làm tròn trong tệp đăng ký. CRPS báo cho cả hai bộ gán, vẫn không dùng để kết luận.
