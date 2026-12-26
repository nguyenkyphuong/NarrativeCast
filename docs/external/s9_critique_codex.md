**Điểm tôi chấm: 8,0/10.** Điểm trừ lớn nhất là người nghe có thể rời buổi bảo vệ với hai cách hiểu sai: hệ thống đoán đúng 3,60/5 narrative **mới nổi**, và ba đợt cuối năm là kiểm chứng hoàn toàn trên tương lai. Cả hai đều vượt quá bằng chứng hiện có.

### Nghiêm trọng

1. **Hai bài toán Top‑5 bị nhập làm một.** [QA.md, câu 8](reports/QA.md:35) viết “AP xét cả danh sách, còn Top-5 giống với việc người dùng mở trang ra và đọc năm dòng đầu.” Câu này khiến người đọc tưởng chỉ khác thước đo. H1 lọc ra các ý **chưa nổi bật** và yêu cầu xuất hiện ở ít nhất ba thread. Con số 3,60/5 tính trên kho đang hoạt động, kể cả các ý vốn dẫn đầu. Xác suất `top5` đã đăng ký cũng bỏ điều kiện ba thread. **Sửa:** “Ở 28 ngày, khi chỉ xét các ý chưa nổi bật, mô hình có ngữ nghĩa đạt precision@5 là 0,21. Khi chọn năm ý trong toàn bộ kho, hệ thống và cách chép lại cùng đúng trung bình 3,60/5.” Đây nên là kết quả đầu tiên khi trả lời đề gốc. [Bảng H1](reports/tables/s6_test.md) · [Bảng Top‑5 toàn kho](reports/tables/s9_top5.md) · [Quy ước xác suất](docs/09_forecast.md:86)

2. **Gọi dự báo hồi cứu một phần là “bằng chứng sạch”.** [slides.tex, dòng 194](reports/slides/slides.tex:194) viết “Bằng chứng sạch là ba đợt dự báo đã công khai trước, chấm chính thức ngày 28/12, 04/01 và 11/01.” Ngày công khai là **25/12**, sau cả ba ngày dự báo danh nghĩa. Riêng đợt 30/11, có 21/26 ngày chấm sơ bộ đã nằm trong kho lúc đăng ký. Mã băm xác nhận bản dự báo đã khóa từ ngày công khai. **Sửa cả slide và lời nói:** “Ngày 25/12, em công khai 361 dự báo khi cả ba kỳ còn dang dở. Đợt 14/12 có phần tương lai sau ngày công khai dài nhất.” [Báo cáo, dòng 147](reports/paper/report.tex:147) · [Số liệu đăng ký](docs/07_analysis.md:160)

3. **Con số −3,7% của trọng tài thiếu điều kiện quyết định cách diễn giải.** [QA.md, câu 11](reports/QA.md:47) viết “Trọng tài cho −3,7% so với một dự báo hằng số, khoảng tin cậy từ −10,5 đến 3,4.” Đó là kết quả **sau khi hiệu chỉnh xác suất theo tần suất nhãn trọng tài ở các kỳ khác**. Người đọc tóm tắt sẽ hiểu đây là điểm của xác suất đã phát ra tại ngày dự báo. **Sửa:** “Chấm nguyên xác suất đã lưu, hệ thống kém hằng số 11,3% về RPS (KTC 95% từ −19,5 đến −3,5%). Sau hiệu chỉnh tần suất lớp để so hai cách gán nhãn, mức chênh còn −3,7% (−10,5 đến 3,4%).” [Luật Q2](docs/07_arbiter.md:19) · [Hai hàng kết quả](reports/tables/s7_arbiter_test.md)

### Vừa

4. **Ví dụ giải thích sai chính công thức đặt nhãn.** [report.tex, dòng 78](reports/paper/report.tex:78) viết “Cách cắt này để dành chỗ cho nhiễu đếm: từ 5 lên 7 người chưa đủ để gọi là tăng.” Nhãn còn phụ thuộc tổng hai kỳ. Với \(n=5,c=7\), nếu \(C=N\) thì kết quả là “chưa rõ”, nhưng nếu \(C=N/3\) thì cùng hai số đếm ấy đạt ngưỡng “tăng rõ”. **Sửa:** “Nếu tổng hai kỳ bằng nhau, từ 5 lên 7 người vẫn được xếp ‘chưa rõ’. Nếu tổng thảo luận giảm mạnh, 7 người có thể đã là một mức tăng thị phần rõ rệt.”

5. **Quy nguyên nhân mạnh hơn phép thử cho phép.** [QA.md, câu 5](reports/QA.md:23) viết “Vậy phần lớn điểm về hướng đúng là đến từ hồi quy về trung bình của sai số đếm.” Phép chia tác giả cho thấy kết quả nhạy với cách đo mốc. Nó chưa tách được bao nhiêu điểm do nhiễu đếm, bao nhiêu do hai nhóm tác giả có diễn biến khác nhau. **Sửa:** “Giữ nguyên dự báo và đích tương lai ở nhóm B, chỉ đổi nhóm đếm mốc từ A sang B thì lợi thế trước hằng số đi từ +10,7% xuống −2,4%. Kết quả phù hợp với giả thuyết nhiễu đếm, nhưng em chưa định lượng được phần do nhiễu gây ra.” [Bảng chia tác giả](reports/tables/s7_halves_test.md)

6. **Từ một phép tìm bài suy ra ngữ nghĩa là điều kiện bắt buộc.** [QA.md, câu 14](reports/QA.md:59) viết “Không có biểu diễn ngữ nghĩa thì không có narrative để theo dõi, vì cùng một ý được viết bằng rất nhiều cách.” BM25 vẫn tìm đúng bài cùng mệnh đề trong 20,3% trường hợp. Hơn nữa, 300 bài dùng để so sánh đã được dùng khi chọn mô hình 4B. **Sửa:** “Trên 300 bài đã dùng ở bước chọn mô hình, embedding tìm đúng bài cùng mệnh đề ở 37,3% trường hợp, so với 20,3% của BM25. Ở bước dự báo ý mới nổi, thêm ngữ nghĩa cho chênh lệch AP −0,002, với khoảng tin cậy chứa 0.” [Bảng truy hồi](reports/tables/s7_ladder.md) · [Khai báo dùng lại mẫu](docs/07_disclosure.md:30)

### Nhỏ

7. **Lời nói dựng kịch tính ở chỗ cần giải thích con số.** [loi_noi.md, trang 8](reports/slides/loi_noi.md:19) viết “Nếu chấm theo cách đếm của chính hệ thống thì kết quả rất đẹp. Về hướng, nó hơn đối thủ mạnh là công thức trộn 11,5%. Lúc này em đã tưởng là xong.” “Hơn 11,5%” dễ bị nghe thành tăng độ chính xác 11,5 điểm. **Sửa:** “Ở kỳ 28 ngày, sai số RPS giảm 11,5% so với công thức trộn khi em dùng nhãn của bộ gán chính. Em giữ bản dự báo đó và đổi cách chấm để xem kết quả có lặp lại không.”

### Ba câu hội đồng có thể hỏi mà QA chưa trả lời

- **“Một tác giả khẳng định hai mệnh đề thì mẫu số \(C\) tính người đó mấy lần?”** Hai lần, mỗi narrative một lần. \(c_i/C\) là phần của tổng số lượt **tác giả–narrative** trong kho đã biết tại ngày dự báo. Gọi nó là “tỉ lệ người dùng Hacker News” sẽ sai.
- **“Demo cho xác suất tăng 72%. Tôi có thể dùng 72% làm xác suất lọt Top‑5 không?”** Không. Một ý ít người nhắc có thể tăng rõ mà vẫn đứng ngoài Top‑5. Ca 27/04 cho thấy hai bộ đo còn có thể chấm khác nhau về chính biến cố “tăng”. [Ca 27/04](reports/tables/s7_system.md:61)
- **“Dải 80% trên demo thực tế chứa bao nhiêu quan sát?”** Ở 28 ngày, dải chứa 93% số đếm theo bộ chính trên toàn kho, và 88% ở nhóm được dự báo có ít nhất ba người. Nên gọi đây là **khoảng dự báo danh nghĩa 80%**. [Bảng độ phủ](reports/tables/s6b_calibration_test.md)

### Ba việc nâng điểm nhiều nhất, không cần chạy lại

1. Đưa **hai hàng Top‑5** lên đầu phần kết quả và slide bảo vệ. Ghi cạnh từng hàng tập ứng viên, điều kiện trúng và đối thủ. Hội đồng sẽ thấy ngay hệ thống trả lời được đến đâu câu “ý nào *sắp* nổi bật?”.
2. Thay cụm “bằng chứng sạch” bằng **một trục ngày** có ngày dự báo danh nghĩa, ngày khóa 25/12 và ngày kết thúc từng kỳ. Người xem tự thấy phần nào đã xảy ra khi khóa.
3. Dùng lại **ca 27/04** để trình bày đầu ra đúng dạng đề yêu cầu. Đặt cạnh tên narrative và horizon ba giá trị lấy từ bản dự báo đã lưu: số người dự báo, xác suất tăng và xác suất Top‑5. Sau đó mới bật kết quả thực tế theo từng biến cố.