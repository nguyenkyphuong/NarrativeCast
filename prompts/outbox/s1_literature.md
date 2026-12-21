Bối cảnh: đồ án môn Khai thác dữ liệu truyền thông xã hội, "NarrativeCast: Predicting Emerging Narratives in Social Media Using Temporal Semantic Representations". Đầu vào: chuỗi bài đăng (text, timestamp, metadata) chia theo khoảng thời gian liên tiếp. Tại thời điểm T, chỉ dùng dữ liệu đến T, hệ thống phát hiện các narrative (cụm ngữ nghĩa) hiện có, theo dõi chúng qua thời gian, và dự đoán narrative nào sẽ nổi bật trong 3/7/14 ngày tới, kèm xác suất và Top-K. Sau horizon phải kiểm chứng được đúng/sai.

Tìm các công trình sát nhất. Ưu tiên công bố 2023 đến nay (12/2026); bài cũ hơn chỉ khi là nền tảng không thể thiếu, ghi rõ vì sao. Cần đủ 6 nhóm:
1. Dự đoán narrative/topic/trend sẽ nổi lên hoặc bùng phát (emerging topic prediction, weak signal, burst/popularity forecasting ở mức topic, không phải mức một bài đăng).
2. Phát hiện narrative bằng embedding/clustering/LLM, và định nghĩa "narrative" trên mạng xã hội (khác topic thế nào).
3. Theo dõi cụm/topic qua thời gian: online/dynamic topic model, ghép cụm giữa các cửa sổ, đánh giá độ ổn định.
4. Mô hình dự báo dùng được với ít dữ liệu: gradient boosting, time-series foundation model (Chronos, TimesFM, Moirai...), LLM forecasting; bằng chứng khi nào chúng thua baseline đơn giản.
5. Đánh giá: rolling-origin, rò rỉ tương lai (kể cả rò rỉ qua embedding model/LLM có mốc huấn luyện sau dữ liệu), chỉ số cho sự kiện hiếm và Top-K, hiệu chuẩn xác suất, kiểm định có phụ thuộc theo thời gian/cụm.
6. Dataset mạng xã hội công khai, tải được miễn phí hiện nay, có text đầy đủ (không chỉ ID), dài ít nhất 6 tháng liên tục, đủ dày theo ngày: Reddit (Pushshift/Arctic Shift), Bluesky, Hacker News, Telegram, Mastodon... Ghi link, thời gian, kích thước, giấy phép/điều khoản, rủi ro.

Mỗi công trình: tiêu đề, tác giả, năm, venue, link arXiv/DOI đã mở được, 2 câu tóm tắt, phương pháp, dataset, chỉ số, kết quả chính, điểm áp dụng được. Không chắc có thật thì không đưa vào. Phân biệt rõ điều đọc được trong bài với suy luận của bạn.
Cuối cùng: baseline thường dùng, khoảng trống nghiên cứu, công trình nào gần đề tài đến mức phải so sánh trực tiếp. Xuất Markdown tiếng Việt, kèm BibTeX.
