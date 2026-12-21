Đóng vai giảng viên phản biện khó tính môn Khai thác dữ liệu truyền thông xã hội. Phản biện thiết kế sau của đồ án "NarrativeCast: dự đoán narrative sắp nổi bật từ biểu diễn ngữ nghĩa theo thời gian". Đầu ra bắt buộc của đề: narrative dự đoán, xác suất, horizon 3/7/14 ngày, Top-K, kiểm chứng được đúng/sai.

THIẾT KẾ
- Phạm vi hẹp: tranh luận về AI viết code (trợ lý/agent lập trình) trên Hacker News, 01/2023–21/08/2026, story + comment có timestamp. Lọc bằng danh sách từ khóa tổng quát cố định, không chứa tên ra đời sau. Khoảng 80 văn bản/ngày (2024) tới 300/ngày (2026).
- Không dùng score, số bình luận tổng, cờ dead vì đó là ảnh chụp sau này, không có mốc thời gian.
- Mỗi thứ Hai (origin T): lấy 28 ngày trước T, embedding, gom cụm; ghép cụm với tuần trước bằng Hungarian trên cosine tâm cụm. Mỗi cụm là một narrative ứng viên, được LLM đặt tên thành một câu khẳng định và chấm "narrative hay chỉ là topic".
- Đóng băng tâm cụm tại T, gán văn bản tương lai vào tâm gần nhất để đo nhãn. Thị phần q_i = tỉ lệ văn bản thuộc narrative i trong (T, T+h].
- Ứng viên: narrative đang có dữ liệu nhưng CHƯA nằm trong Top-K theo thị phần 7 ngày gần nhất.
- Nhãn y=1 nếu q_i >= tau_T (thị phần thứ K trong 28 ngày trước T), q_i >= 1,5 lần thị phần 28 ngày của chính nó, đủ số văn bản tối thiểu và kiểm định nhị thức một phía p<0,05.
- Narrative chưa xuất hiện: không gán tên; báo riêng tỉ lệ văn bản không khớp cụm nào và độ phủ (bao nhiêu narrative nổi bật tương lai nằm ngoài tập ứng viên).
- Chia thời gian: train đến 30/06/2025, validation 07–12/2025, test khóa 01/01–21/08/2026. Embedding model phải phát hành trước 01/01/2026.
- Baseline: tỉ lệ nền, mức hiện tại, momentum, Poisson-Gamma, tín hiệu kiểu BERTrend, logistic và LightGBM chỉ thời gian, TabPFN, Chronos-2 zero-shot đổi phân vị thành xác suất vượt ngưỡng.
- Mô hình chính: cùng bộ học, thêm đặc trưng ngữ nghĩa (trôi tâm cụm, độ gắn kết, độ mới, đà của láng giềng ngữ nghĩa, tâm cụm rút gọn chiều), hiệu chuẩn bằng dự đoán ngoài mẫu trong quá khứ.
- Chỉ số chính: Average Precision ở h=7; phụ: Precision@5, Brier skill, biểu đồ tin cậy. Kiểm định: block bootstrap theo tuần, hiệu chỉnh Holm. Giả thuyết chính H1: thời gian + ngữ nghĩa > chỉ thời gian.
- Phép thử trước 07/2025 (k-means K=40/80, MiniLM, chưa có kiểm định nhị thức): tỉ lệ dương 4–9%; h=7 logistic chỉ thời gian AP 0,155 so với nền 0,056; thêm 3 đặc trưng ngữ nghĩa thô: 0,157 (không cải thiện).

YÊU CẦU
1. Các lỗi nghiêm trọng nhất, xếp hạng. Với mỗi lỗi: vì sao, cách sửa cụ thể, cách kiểm tra tự động.
2. Soi kỹ: rò rỉ còn sót; nhãn có phải chỉ là hồi quy về trung bình hoặc nhiễu Poisson không; gán vào tâm đóng băng có thiên lệch không; các dòng cùng tuần phụ thuộc nhau; cỡ mẫu test có đủ lực thống kê không (nêu cách ước lượng).
3. Nhãn hay baseline nào cần thêm hoặc bỏ. Đặc trưng ngữ nghĩa nào có cơ sở nhất để thắng mô hình chỉ thời gian.
4. 10 câu hỏi vấn đáp khó nhất kèm ý trả lời ngắn.
Chỉ dẫn nguồn bạn chắc là có thật, kèm link; ưu tiên từ 2023. Trả lời bằng Markdown tiếng Việt, tối đa 1500 từ.
