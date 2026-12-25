# Việc đầu tiên của S7: soát phần S6 đã làm lấn

S6 làm vội phần này trong một buổi và phải tự sửa nhiều lần. **Coi mọi thứ dưới đây là chưa đáng tin cho tới khi soát xong.** Không tick mục S7 nào trong PLAN, không đưa số nào vào báo cáo trước đó. Người soát phải có context sạch (`leakage-auditor` và một mô hình khác họ), không phải session đã viết ra nó.

## A. Chưa ai soát độc lập (làm sau lần `leakage-auditor` gần nhất)
- [ ] `scripts/s7_level.py`: hệ số mức `matured` lấy 8 origin gần nhất, con số 8 do tôi tự đặt, chưa thử số khác. Kiểm trên train và validation.
- [ ] `scripts/s7_nested.py` (H8): C336 khớp lại có trùng λ̂ niêm phong không; giả dược có thật sự xáo trong từng tuần không; phép nối và thứ tự hàng giữa các mô hình có khớp không.
- [ ] `scripts/s7_errors.py`: ngưỡng 1,25 và 0,8, khoảng 95% Poisson (hẹp hơn thực tế vì số đếm phân tán hơn Poisson) nên "bất ngờ" có thể bị đếm dư.
- [ ] `second_counts` trong `scripts/s7_main.py` chưa có test tự động; `blend` và `matured` đã có (`tests/test_main_table.py`).

## B. Chỗ đã biết là sai hoặc dễ đọc nhầm
- [ ] `08_direction.md` §6 và phần kết quả của §8 **đã bị §7 và §10 thay**. Dòng DECISIONS ghi "kết quả dự báo chính 13,6%" cũng đã bị dòng sau sửa. Dọn lại để người đọc không trích nhầm.
- [ ] 13,6% là chia phần khi biết tổng tuần. Dự báo thật: +7,0%, KTC chứa 0. Quyết định thước đo nào vào bảng chính của báo cáo và nêu lý do.
- [ ] Phần 2 của `07_analysis.md` (lợi 31% ở narrative mới…) cũng tính theo tổng thật, chưa có bản không biết tổng và chưa có KTC.
- [ ] "V3 so với C336" không lồng nhau; chỉ dùng cặp C336+S so với C336 khi nói về ngữ nghĩa.
- [ ] Case "đúng hướng" đoán 10 trong khi thật là 27: chỉ đúng chiều. Hai bộ nhãn đếm 27 và 115 ở case này, cần xem vì sao.
- [ ] Công thức trộn gần như luôn chọn mức làm trơn 0,1, là mép lưới.

## C. Bảng khai và nguồn
- [ ] Đối chiếu `07_disclosure.md` với git log: đủ mọi lần chấm test chưa, cột "ghi trước" đúng chưa.
- [ ] Các bài trong `08_direction.md` và `docs/external/s7_bottleneck_critique_agy.md` mới đọc tóm tắt hoặc chưa mở toàn văn.
- [ ] Mọi số trong `07_analysis.md` khớp `reports/tables/`.

## Luật khi soát
- Sửa lỗi tính toán thì được, và phải khai. **Không đổi tiêu chuẩn, không thêm biến thể để cứu H8 hay ngữ nghĩa.** Kiểm mã trên train và validation trước; phải chạy lại test thì ghi thêm vào bảng khai.
- Phần nào không cứu được thì bỏ, làm lại từ đầu, không vá cho giữ công.
