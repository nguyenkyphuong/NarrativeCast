## Kết quả soát chéo S3

Phát hiện 8 vấn đề. Mình chỉ đọc code và tài liệu, không sửa file, không chạy pipeline. Các tình huống dưới đây được xác định bằng phân tích tĩnh.

### 1. Rò rỉ tương lai

- **Nghiêm trọng** — `configs/default.yaml:78–87`, `encode.py:154–166`. Gemma phát hành 04/09/2025 nhưng được dùng để so sánh và chọn biểu diễn trên dữ liệu kết thúc 06/2025. Không thể tái hiện lựa chọn này tại thời điểm bắt đầu validation 07/2025. Chưa có bằng chứng mô hình học chính các bình luận tương lai. **Sửa:** loại Gemma khỏi lựa chọn chính tại mốc đó, chỉ báo cáo như thí nghiệm hồi cứu. Kiểm tra ngày phát hành tại mỗi mốc lựa chọn.
- **Vừa** — `evaluate.py:85–87`, `pairs.py:148–161`. TF-IDF học IDF trên toàn bộ 27 tháng, bài neo cũng được tìm láng giềng trong cả các tháng sau nó. Hợp lệ nếu đây là benchmark hồi cứu tại cuối 06/2025, nhưng sẽ rò rỉ nếu diễn giải thành truy hồi tại ngày đăng bài neo. **Sửa:** giới hạn ứng viên và fit IDF trước T nếu dùng để đánh giá truy hồi trực tuyến.

Đã kiểm tra `units.py:103–128`, `pairs.py:33–49`. Không thấy lấy từ vựng tháng sau hoặc lấy mẫu ngoài khoảng quy định, với giả định từ vựng đầu vào của S2 đúng.

### 2. Cache và thứ tự vector

- **Nghiêm trọng** — `encode.py:191–199`, `pairs.py:76–77`. Loader chỉ kiểm tra hash văn bản. Đổi revision, prompt hoặc `max_length` rồi chạy đánh giá trực tiếp vẫn đọc vector cũ mà không báo lỗi. **Sửa:** truyền cấu hình kỳ vọng vào loader, đối chiếu `spec_hash`, số dòng và kích thước ma trận.
- **Nghiêm trọng** — `encode.py:159–162,191–199`. Với đầu vào có tháng `[01,02,01]`, loader trả vector theo `[01,01,02]`. Hash từng tháng vẫn khớp. Pipeline hiện tại giảm nguy cơ nhờ dữ liệu được sắp thời gian, nhưng hàm không bảo đảm đúng hợp đồng. **Sửa:** lưu chỉ số dòng trước khi chia tháng rồi đặt vector về vị trí gốc, hoặc từ chối đầu vào có tháng xen kẽ.
- **Vừa** — `encode.py:52–57,171–187`. Ghi đè `.npy` trước `.json` không nguyên tử. Nếu bị ngắt giữa hai lần ghi, metadata cũ có thể xác nhận nhầm ma trận mới hoặc ma trận chưa ghi xong. **Sửa:** ghi file tạm, thay thế nguyên tử và kiểm tra checksum ma trận khi đọc.

### 3. AUC, bootstrap và lựa chọn

- **Nghiêm trọng** — `evaluate.py:125–150`, `docs/DECISIONS.md:56`. Quy tắc chọn phương án rẻ hơn khi KTC chênh lệch chứa 0 chưa được thực hiện trên nửa chọn. Code chỉ giữ bootstrap của nửa báo cáo. Nếu dùng cột `gap_lo/gap_hi` để quyết định thì đã dùng tập báo cáo để chọn. **Sửa:** tính KTC ghép cặp riêng trên nửa chọn, khóa phương án thắng trước khi đọc kết quả báo cáo.

Đã kiểm tra `evaluate.py:26–49,122–150`. Công thức AUC, xử lý hòa điểm, bootstrap nguyên bài neo và phép trừ hai mẫu bootstrap cùng lượt đều đúng. Việc chọn hai phương án chạy NLI cũng chỉ dựa trên nửa chọn.

### 4. Thiên lệch gộp cặp

- **Vừa** — `pairs.py:103–117,145–154`, `evaluate.py:85–114,140–147`. Pool bảo đảm Top‑1 cho 24 phương án embedding cơ sở, nhưng TF-IDF, vector cắt chiều và các biến thể hiệu chỉnh lập trường không có quyền đóng góp Top‑1 tương đương. AUC vì thế phụ thuộc vào phương án nào tạo pool. `DECISIONS.md:58` đã nhận diện một phần vấn đề. **Sửa:** gộp Top‑1 của mọi phương án được so sánh hoặc dùng tập đánh giá độc lập với các phương án.

### 5. Colab và dữ liệu cá nhân

- **Vừa** — `scripts/s3_colab.sh:10–11,32`, `units.py:110–118`. Script gửi nguyên Parquet có `post_id` công khai của Hacker News. Có thể tra ngược bài và tác giả dù đã bỏ trường `author`. Script cũng không kiểm tra việc che thông tin trong văn bản trước khi upload. **Sửa:** chỉ xuất `month`, `text`, `hash` theo đúng thứ tự, kiểm tra dữ liệu nhạy cảm trước khi gửi.

Đã kiểm tra `scripts/s3_colab.sh:5–8,17–35`. Có xử lý mã thoát tiến trình con và trap dừng Colab. Riêng lỗi `colab stop` bị nuốt bởi `|| true`, nên cần cảnh báo nếu dừng thất bại.

**Ưu tiên sửa trước khi chốt S3:** kiểm tra cache lúc đọc, tách KTC lựa chọn khỏi báo cáo, và khóa điều kiện thời gian của mô hình. Các test hiện có chưa bao phủ ba trường hợp này.