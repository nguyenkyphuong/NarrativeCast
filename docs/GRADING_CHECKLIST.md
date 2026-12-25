# Checklist "điểm 10" (tự chấm trước khi nộp)
Claude có thể bổ sung tiêu chí sau S1 cho phù hợp với phương pháp đã chọn.

## Bài toán & tài liệu
- [x] Mọi điểm đề bỏ ngỏ (CLAUDE.md §2) được định nghĩa hình thức, có lý do và nguồn
- [x] Tổng quan tài liệu chủ yếu từ 2023 trở đi, mọi trích dẫn kiểm tra được
- [x] Lựa chọn phương pháp và baseline có căn cứ từ tài liệu

## Dữ liệu
- [ ] Nguồn, điều khoản, thời gian, kích thước, khám phá dữ liệu có hình
- [ ] Đủ số thời điểm để đánh giá theo thời gian một cách tin cậy; người dùng được ẩn danh

## Phương pháp & thí nghiệm
- [ ] Pipeline đủ các bước như đề, có sơ đồ
- [x] Có test tự động chứng minh không rò rỉ tương lai
- [x] Nhiều baseline từ đơn giản tới mạnh, so sánh công bằng
- [ ] Nhiều horizon, có độ bất định / kiểm định thống kê
- [ ] Ablation ngữ nghĩa so với chỉ thời gian
- [ ] Chất lượng và độ ổn định narrative, phân tích lỗi, case study thật

## Sản phẩm
- [ ] Chạy lại được từ clone sạch bằng một lệnh
- [ ] Demo có Top‑K, xác suất, horizon, "dự đoán so với thực tế"
- [ ] Báo cáo PDF dạng bài báo, có hạn chế và đạo đức dữ liệu
- [ ] Slide, QA vấn đáp, README có ảnh demo
- [ ] Mọi con số trong báo cáo khớp bảng kết quả

## Bổ sung sau S1
- [ ] Phạm vi chủ đề hẹp, giữ nguyên xuyên suốt
- [ ] Qua đủ 5 cổng chất lượng G1–G5
- [ ] Công bố MDE và khóa giả thuyết trước khi mở test
- [ ] H1 được chấm lại bằng nhãn từ bộ gán độc lập
- [ ] Bài dùng làm luận cứ chính đã đọc toàn văn
