# Luật bổ sung: chấm *mức thảo luận* trên dự báo đã đăng ký 2026-12-25 (ghi 26/12/2026, trước khi origin nào chín)

Không thay `2026-12-25_h28_scoring.md`; phép chấm hướng ở đó vẫn phải báo. Luật này thêm sau khi trọng tài không xác nhận hướng (`docs/07_analysis.md` §2).

- **Câu hỏi**: khi biết tổng số lượt tác giả của kỳ, hệ thống chia đúng phần cho từng narrative hơn đối thủ không?
- **Dự báo**: `mean` trong `2026-12-25_h28.json`; đối thủ *giữ nguyên* và *trộn* lấy cột `m` ở `data/processed/direction/forecast_v2_test.parquet` (sha256 ghi trong luật cũ).
- **Thước đo**: độ lệch Poisson, mỗi origin quy mọi mô hình về cùng tổng thật; mọi narrative còn sống có đủ ba dự báo. Báo kèm nhóm n28 ≥ 3.
- **Chính**: hệ thống so với *giữ nguyên*, và so với *trộn*. "Cùng dấu" khi cả hai dương trên gộp ba origin. Báo riêng origin 14/12, là origin sạch nhất.
- **Chấm bằng** bộ gán chính và bộ gán hai, cạnh nhau, không chọn.
- Ba origin chồng nhau: chỉ báo số, dấu; không kiểm định, không gọi là chứng minh.
