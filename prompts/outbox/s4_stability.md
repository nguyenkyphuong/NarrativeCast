Bạn là chuyên gia phương pháp (topic tracking, claim matching, dự báo). Trả lời bằng tiếng Việt, tối đa 900 từ, không đọc hay sửa tệp nào.

# Hệ thống
Dữ liệu: bình luận Hacker News về "AI trong việc làm phần mềm", 2023–2025. Mỗi tuần có một kho narrative G_T học chỉ từ dữ liệu trước T.
1. Kho hình học tất định: embedding câu, đỉnh mật độ, bán kính cosine 0,55, hai tâm cách nhau (độ giống) dưới 0,65; narrative giữ mã qua các tuần. Khoảng 280 narrative sinh ra trong 2,5 năm.
2. Lúc sinh, Qwen3-8B viết 6 câu mệnh đề từ 16 bài bằng chứng; chọn câu có (mức đỡ trung bình của bằng chứng − mức đỡ của 12 bài nền).
3. Gán: mỗi bài hỏi tối đa 3 narrative gần nhất trong bán kính; Qwen3-14B cho log-odds "bài khẳng định câu"; lấy narrative có log-odds cao nhất nếu ≥ 24,5. Khoảng 11% bài được gán.
4. "Đang hoạt động" = ≥ 5 tác giả trong 28 ngày. "Nổi bật" = top 10 theo số tác giả, ≥ 5 tác giả, ≥ 3 thread. Ứng viên C_T = đang hoạt động trừ đang nổi bật. Đích dự báo: ứng viên nào nổi bật trong 7/14 ngày tới.

# Vấn đề (đo trên các mốc nghiệm thu)
- Bài khớp đúng mệnh đề (đa số ba bên chấm): 0,784, cần ≥ 0,80. Lỗi chủ yếu là "bài không nói điều đó", không phải ngược lập trường.
- ARI giữa hai lần chạy, mỗi lần bỏ ngẫu nhiên 10% tác giả khi học: 0,56, cần ≥ 0,60; tính trên bài cả hai bên cùng gán, sau bộ kiểm. Trước bộ kiểm, ở mốc chỉnh, ARI là 0,81. Ý lớn nhất bị chia khác nhau, ví dụ kho 1 có "AI enhances productivity when used wisely", kho 2 có "AI saves time on repetitive tasks" + "LLMs save time on repetitive coding tasks" + "AI makes coding more accessible".
- Ổn định hai tuần 0,95, narrative thật 0,885, lẫn lập trường 0: tốt.
- C_T gần rỗng ở 2023–2024 (0–1 phần tử), 11 ở 2025, vì chỉ 8–10 narrative đang hoạt động.
- Ràng buộc: mọi thứ tại T chỉ dùng dữ liệu trước T; không đổi ngưỡng cổng hay cách đo; chỉ còn MỘT lần nghiệm thu; tài nguyên là một GPU L4, khoảng 5 bài/giây.

# Các hướng đang cân nhắc
(a) gán vào narrative gần tâm nhất trong số đạt ngưỡng, thay vì điểm cao nhất.
(b) gộp hai narrative khi các bài khẳng định câu này phần lớn cũng khẳng định câu kia, cả hai chiều, chỉ dùng bài trước T; gộp vào cái sinh trước.
(c) kho đồng thuận: học trên nhiều lần bỏ tác giả rồi chỉ giữ narrative tái xuất hiện.
(d) cho một bài khẳng định nhiều narrative.
(e) hai bộ kiểm cùng đồng ý (8B và 14B, hoặc hai cách hỏi) để tăng độ đúng.

# Cần trả lời
1. Hướng nào có khả năng cao nhất cải thiện ĐỒNG THỜI ARI hai seed và độ đúng mà không làm C_T cạn thêm? Vì sao? Nêu hướng tốt hơn nếu có.
2. Với hướng chọn: thuật toán cụ thể từng bước, tham số, và cách chọn tham số trên mốc chỉnh.
3. Hướng nào trong số này là "làm đẹp số" (tăng ARI mà narrative không tốt hơn)? Hội đồng sẽ bắt bẻ gì?
4. Đề xuất sửa định nghĩa "nổi bật" để C_T không rỗng khi có ít narrative, mà vẫn kiểm chứng được.
