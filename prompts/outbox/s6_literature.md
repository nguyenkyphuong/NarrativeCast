Bối cảnh: đồ án dự báo narrative (câu mệnh đề, ví dụ "AI làm lập trình viên mất kỹ năng") nào trên Hacker News sẽ lọt nhóm nổi bật trong 28 ngày tới. Mỗi tuần T có khoảng 17–35 narrative ứng viên, khoảng 6–8% là nhãn dương; cả tập học chỉ có khoảng 160 nhãn dương. Đã có hồi quy logistic trên đặc trưng số đếm theo thời gian (mức, đà, tuổi, hạng) và "quay về trung bình". Câu hỏi: thêm thông tin NGỮ NGHĨA (embedding của bài, khoảng cách tới tâm narrative, văn bản) có dự báo tốt hơn không. Số đếm đã xác nhận rất thưa (2–5 tác giả), trong khi bài gần nghĩa nhiều gấp 10 lần.

Việc: tìm trên web các công trình **công bố từ 2023 tới nay** (ưu tiên 2025–2026) về:
1. Dự báo topic/narrative/trend mới nổi bằng embedding hoặc đặc trưng hình học ngữ nghĩa (mật độ, trôi, độ mới, láng giềng).
2. Đếm mềm / hiệu chỉnh sai số phân loại / prevalence estimation từ điểm của LLM hay embedding (quantification, prediction-powered inference, design-based supervised learning) để ước lượng cường độ của một chủ đề khi nhãn cứng thưa.
3. Mượn thông tin giữa chủ đề gần nghĩa (kernel, Gaussian process, hierarchical shrinkage, đồ thị) trong dự báo chuỗi đếm thưa, cold-start forecasting bằng embedding văn bản.
4. LLM dự báo xác suất sự kiện tương lai, và vấn đề rò rỉ do dữ liệu huấn luyện (lookahead bias) khi dùng LLM/embedding mới trên dữ liệu cũ.
5. Bằng chứng NGƯỢC LẠI: nơi đặc trưng văn bản không thêm gì so với chuỗi thời gian.

Đầu ra: bảng Markdown, mỗi dòng: tác giả, năm, tên bài, nơi công bố, link arXiv/DOI đã mở được, kết quả chính (số liệu nếu có), dùng được gì cho bài toán trên. 12–20 công trình. Chỉ ghi công trình bạn đã mở trang thật; không chắc thì bỏ. Kết thúc bằng 5 dòng khuyến nghị đặc trưng cụ thể.
Không sửa file nào trong repo.
