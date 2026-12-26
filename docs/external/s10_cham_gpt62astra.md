**ĐIỂM TỔNG: 8,7/10**

1. **Đáp ứng đề bài (2 điểm): 1,9** — Có đủ chuỗi từ bài đăng đến mệnh đề, theo dõi theo tuần, xác suất vào Top-5 và dự báo 7/14/28 ngày. Demo cho đối chiếu dự báo với kết quả sau đó. Phạm vi được xác định rõ: hệ thống dự báo ý đã xuất hiện trong kho, kể cả ý chưa nổi bật. (`DE_TAI.txt`, mục 1–4; báo cáo §3–5, §7.1; `demo/build.py:142–165`.)
2. **Phương pháp và tính mới (2 điểm): 1,8** — Kho giữ danh tính narrative qua các tuần; bài gần tâm cụm còn phải qua hai mô hình kiểm mệnh đề mới được đếm. Đóng góp thuyết phục nhất là thí nghiệm giữ nguyên dự báo và đổi nhóm tác giả dùng để đo mốc ban đầu. Phần dự báo chủ yếu kết hợp các phương pháp đã có. (Báo cáo §5, §7.3; `src/narrativecast/narratives/registry.py:28–47`; `scripts/s7_halves.py:35–62`.)
3. **Đánh giá thực nghiệm, chống rò rỉ, trung thực (2,5 điểm): 2,0** — Đặc trưng chỉ thấy bài trước \(T\); mô hình chỉ học khi \(T'+h\le T\). Có đối thủ hồi quy về trung bình, bootstrap theo khối và công khai giả thuyết thất bại. Sức xác nhận vẫn hạn chế vì test đã mở nhiều lần và nhãn hướng chưa được người kiểm. (`src/narrativecast/forecast/labels.py:53–61`; `src/narrativecast/direction/model.py:58–72,99–114`; báo cáo §6, phần Hạn chế.)
4. **Mã nguồn, kiểm thử, khả năng chạy lại (1,5 điểm): 1,3** — Test sửa nhãn chưa chín, kiểm dự báo cũ bất biến và kiểm cả việc dự báo muộn hơn thực sự thay đổi. Từ Parquet nộp kèm, tôi tính lại được Top-5 và mức giảm RPS 28 ngày. TabPFN gắn cứng `mps`, hai test liên quan bỏ qua trên máy thiếu MPS. Tôi đã đọc mã kiểm thử, chưa chạy bộ test hay huấn luyện lại. (`tests/test_direction.py:34–53,123–157`; `src/narrativecast/direction/model.py:183–189`.)
5. **Báo cáo: rõ ràng, đúng chuẩn ACL, văn phong (2 điểm): 1,7** — PDF sáu trang, hai cột, dùng mẫu ACL, có tài liệu tham khảo, hạn chế và đạo đức. Hình 3 giải thích được vì sao kết luận đổi dấu. Điểm trừ nằm ở cách gọi đối thủ trong mở bài và định nghĩa Top-5 chưa đủ để tái lập chỉ từ bài viết. (`reports/paper/report.tex:2–7,35–37`; báo cáo §7.1, Hình 3.)

**LỖI PHẢI SỬA**

1. **Thiếu một kỳ xác nhận hoàn toàn ở tương lai.** Test 2026 đã được xem cho nhiều giả thuyết. Khi đăng ký đợt 30/11, kho đã chứa 21 trong 26 ngày dùng chấm sơ bộ. Nhóm đã khai rõ. Để xác nhận, cần khóa dự báo trước ngày bắt đầu cửa sổ rồi chấm đủ 28 ngày. (Báo cáo §6, §7.4; `docs/07_disclosure.md:19–35`.)
2. **Độ tin cậy của nhãn hướng còn thấp.** Trọng tài chấm được 379/480 hàng; hai nửa tác giả của trọng tài chỉ đạt κ = 0,03. Nên cho hai người chấm mù độc lập một mẫu phân tầng, tập trung cả vào ca tăng và giảm. (`reports/tables/s7_arbiter_test.md:17–25`; báo cáo, phần Hạn chế.)
3. **Hai phép chấm Top-5 dùng điều kiện khác nhau.** Bảng 1 yêu cầu cả số tác giả và ít nhất ba luồng thảo luận; phép tính 3,60/5 chỉ áp sàn tác giả. Cần ghi điều kiện ngay cạnh từng kết quả, kể cả cách xử lý đồng hạng. (`configs/default.yaml:196–197`; `src/narrativecast/forecast/labels.py:74–85,100–104`; `scripts/s9_top5.py:28–35`.)
4. **“Hơn đối thủ mạnh nhất 11,5%” là sai.** Đây là mức giảm RPS so với đối thủ *chính* đã định trước. So với “Trộn + đặc trưng”, mức giảm là 5,5%. Sửa đúng tên đối thủ ở §1. (`reports/paper/report.tex:37`; Bảng 2.)

**ĐIỂM MẠNH NHẤT**

- Phép chia tác giả giữ nguyên tương lai B và dự báo, chỉ đổi mốc A sang B: lợi thế so với hằng số chuyển từ +10,7% xuống −2,4%. (`reports/tables/s7_halves_test.md:8–10`.)
- Nhóm công bố cả kết quả bất lợi cho giả thuyết trung tâm về ngữ nghĩa, kèm khoảng bất định. (Báo cáo §7.5; `reports/tables/s6_test.md:5–12`.)

**CON SỐ ĐÃ ĐỐI CHIẾU**

- §4: 15.844.178 bài, 432.030 bài đúng chủ đề, 73.978 tác giả — **khớp** `reports/tables/s2_data_quality.md:7–10`.
- Bảng 1: AP logistic thời gian 0,245; thêm xã hội 0,238; thêm ngữ nghĩa 0,236; TabPFN 0,227; hồi quy về trung bình 0,216 — **khớp** `reports/tables/s6_test.md:28–32`.
- Bảng 2: 47 tuần, 1.924 hàng hướng, 5.645 hàng số người; giảm RPS 11,5%, khoảng 95% từ 9,6% đến 13,0% — **khớp** `reports/tables/s6b_v2_test.md:31–40`.
- §7.1: 3,60/5 cho cả hệ thống và giữ nguyên — **khớp** `reports/tables/s9_top5.md:10`. Tôi tính độc lập được 169 lượt trúng trong 47 tuần cho mỗi bên.

**BA CÂU HỎI SẼ HỎI KHI VẤN ĐÁP**

1. Vì sao học đúng thứ tự thời gian vẫn có thể được điểm nhờ sai số của mốc hiện tại (§7.3)?
2. Khi chưa biết tổng số người tương lai, Bảng 3 còn cho phép kết luận điều gì?
3. Hai phương pháp cùng trúng 169 lượt. Làm sao biết phương pháp nào phát hiện tốt hơn các ý *lần đầu* vào Top-5 (§7.1)?