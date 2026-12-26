**ĐIỂM TỔNG: 8,9/10**

1. **Đáp ứng đề bài (2 điểm): 2,0** — Hệ thống đi từ bài đăng có thời gian đến mệnh đề, số tác giả, xác suất vào Top-5 và dự báo 7/14/28 ngày. Nhóm còn đánh giá riêng việc tìm ý *chưa nổi bật* sắp vào Top-5, đúng trọng tâm đề. Tôi tính lại từ demo được 169 lượt trúng trong 47 tuần, tức 3,60/5, ngang cách chép lại tháng trước. Đề, dòng 83–88 và báo cáo §3, §7.1. :codex-file-citation{path="DE_TAI.txt" purpose="source"} :codex-file-citation{path="demo/index.html" purpose="source"}
2. **Phương pháp và tính mới (2 điểm): 1,8** — Đóng góp đáng kể nhất là thí nghiệm giữ nguyên dự báo và nhóm tác giả tương lai, chỉ đổi nhóm dùng để đếm mốc ban đầu. Thiết kế này tách được một nguồn lợi thế mà so sánh mô hình thông thường dễ bỏ qua. Bằng chứng về ngữ nghĩa ở khâu dự báo yếu hơn ở khâu tìm mệnh đề (§5, §7.3, §7.5).
3. **Đánh giá thực nghiệm, chống rò rỉ, trung thực (2,5 điểm): 2,0** — Tôi kiểm mã chọn hàng học theo \(T'+h\le T\), khớp cả bộ chuẩn hóa trên các hàng đó, và đối chiếu cách tính RPS/CRPS. Nhóm công bố kết quả âm, các lần mở test và việc đổi trọng tài. Những giới hạn này làm giảm sức xác nhận của kết quả cuối (§6–7). :codex-file-citation{path="src/narrativecast/direction/model.py" purpose="source"} dòng 58–72, 98–115. :codex-file-citation{path="src/narrativecast/direction/run.py" purpose="source"} dòng 39–46, 95–118.
4. **Mã nguồn, kiểm thử, khả năng chạy lại (1,5 điểm): 1,3** — Test thay nhãn chưa chín rồi kiểm cả hai phía: dự báo cũ phải giữ nguyên, dự báo về sau phải đổi. Test kho cũng xóa hoặc thay bài tương lai rồi so lại trạng thái. Tôi đã đọc test, chưa chạy toàn bộ hay huấn luyện lại. :codex-file-citation{path="tests/test_direction.py" purpose="source"} dòng 34–53. :codex-file-citation{path="tests/test_narratives.py" purpose="source"} dòng 87–94, 379–386.
5. **Báo cáo: rõ ràng, đúng chuẩn ACL, văn phong (2 điểm): 1,8** — Sáu trang, bố cục ACL hai cột, hình bảng có chú thích, phần hạn chế và đạo đức cụ thể. Hình 3 giải thích được vì sao kết luận đổi dấu. Phương trình (1) và cách đặt tiêu đề Bảng 3 còn thiếu chính xác. :codex-file-citation{path="reports/paper/report.pdf" purpose="source"}

**LỖI PHẢI SỬA**

1. **Chưa có phép xác nhận hoàn toàn tiền nghiệm cho hệ thống cuối.** Test 2026 đã được xem nhiều lần. Khi đăng ký đợt 30/11, kho đã chứa 21/26 ngày được chấm sơ bộ. Cần khóa mô hình, đối thủ và tiêu chí trước ngày phát dự báo rồi chấm đủ 28 ngày (§6, §7.4).
2. **Con số trọng tài ở tóm tắt dùng thông tin đến sau ngày dự báo.** Mã hiệu chỉnh lấy mọi mốc khác \(T\), còn hằng số dùng tần suất của toàn bộ nhãn chấm. Nên đưa kết quả chỉ hiệu chỉnh bằng quá khứ lên tóm tắt và bổ sung đối thủ hằng số cũng học từ quá khứ. :codex-file-citation{path="scripts/s7_arbiter_report.py" purpose="source"} dòng 39–46, 72–79.
3. **Độ tin cậy của nhãn hướng còn thấp.** Chưa có người kiểm hướng. Trên cùng bài, hai trọng tài Gemini và Opus chỉ đạt κ = 0,29. Cần hai người chấm mù một mẫu phân tầng theo hướng và số tác giả, báo độ đồng thuận trước phân xử. :codex-file-citation{path="reports/tables/s7_arbiter_test.md" purpose="source"} dòng 17–25 và mục Hạn chế.
4. **Sửa hai chỗ diễn giải.** Ở §3, ghi rõ nhị thức là quy ước đặt nhãn vì tác giả có thể xuất hiện ở cả hai cửa sổ. Ở Bảng 3, tách hàng “người viết khác” dùng 47 tuần khỏi tiêu đề “12 thời điểm”. :codex-file-citation{path="docs/09_forecast.md" purpose="source"} dòng 8–10.
5. **Bản đóng gói thiếu lịch sử Git mà bước chạy test dự báo yêu cầu.** Tôi kiểm tra thư mục nộp không phải kho Git, trong khi mã bắt buộc đọc tag `s6b-lock`. Nên kèm Git bundle chứa tag để người chấm xác minh và chạy lại đúng phiên bản. :codex-file-citation{path="scripts/package.sh" purpose="source"} dòng 5–8 và `direction/run.py` dòng 147–158.

**ĐIỂM MẠNH NHẤT**

- Phép chia tác giả cho kết quả đặc biệt rõ: giữ tương lai ở nhóm B, đổi mốc A sang B làm lợi thế trước hằng số chuyển từ +10,7% xuống −2,4% (§7.3).
- Nhóm báo cả trường hợp mô hình thua đối thủ đơn giản và phân tích riêng báo động giả, bỏ sót (§7.1, §7.6).

**CON SỐ ĐÃ ĐỐI CHIẾU**

- §4 — 15.844.178 bài có nội dung, 432.030 bài đúng chủ đề, 73.978 tác giả: **khớp cả ba**. :codex-file-citation{path="reports/tables/s2_data_quality.md" purpose="source"} dòng 7–10.
- §7.1, Bảng 1 — 75/2.017 ca dương, tỉ lệ 0,037. AP logistic thời gian 0,245, thêm xã hội 0,238, thêm ngữ nghĩa 0,236, hồi quy về trung bình 0,216: **đều khớp**. :codex-file-citation{path="reports/tables/s6_test.md" purpose="source"} dòng 24–32.
- Bảng 2, 28 ngày — 1.924 hàng hướng, 5.645 hàng số người. So với trộn, RPS giảm 11,5%, CRPS giảm 7,8%: **đều khớp**. :codex-file-citation{path="reports/tables/s6b_v2_test.md" purpose="source"} dòng 34–40.
- §7.3 — trọng tài cho +1,4% so với trộn, −3,7% so với hằng số, còn −6,6% khi chỉ hiệu chỉnh bằng quá khứ: **đều khớp**. :codex-file-citation{path="reports/tables/s10_shift_past.md" purpose="source"} dòng 15–20.

**BA CÂU HỎI SẼ HỎI KHI VẤN ĐÁP**

1. Vì sao AP đạt 0,245 mà hệ thống vẫn chỉ hòa cách chép lại ở 3,60/5 (§7.1)?
2. Vì sao phải giữ cùng nhóm tác giả tương lai khi đổi nhóm đếm mốc ban đầu (§7.3)?
3. Nếu dự báo sai tổng số người nhưng chia đúng thị phần, Bảng 2 và Bảng 3 phạt sai số ấy khác nhau thế nào (§3, §7.4)?