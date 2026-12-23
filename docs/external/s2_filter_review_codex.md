**Phát hiện 7 lỗi.** Chưa thấy rò rỉ tương lai trong quá trình huấn luyện các kỳ dự báo.

| Mức | File:dòng | Lỗi và cách sửa |
|---|---|---|
| Cao | `topic_remote.py:58–74` | Import dựng lại ánh xạ từ ứng viên hiện tại. Nếu thêm một ID nhỏ trong lúc Colab chạy, các số thứ tự sau đó có thể đổi thành ID sai dù số dòng vẫn khớp. Lưu ánh xạ lúc export và kiểm tra checksum trước import. |
| Cao | `topic.py:225–226,243–244` và `scripts/s2_colab.sh:22` | Colab trả fingerprint nhưng loại trọng số. Chạy `topic train` tại máy sẽ bỏ qua mô hình chưa có trọng số; khi cần chấm bài mới sẽ lỗi. Chỉ dùng cache khi đủ file mô hình và tokenizer. |
| Vừa | `topic_remote.py:28,49–51` | Inner join làm mất nhãn có ID không còn trong ứng viên mà không báo lỗi. Kiểm tra tính duy nhất và số dòng sau join cho cả hai CSV. |
| Vừa | `topic.py:241–242` | Fingerprint TF-IDF thiếu trọng số thực tế tính từ `t`. Sửa timestamp qua mốc 04/2023 mà vẫn thuộc cùng tập train có thể dùng lại mô hình sai. Băm thêm vector `weight` thực tế. |
| Vừa | `embed/encode.py:48–49,87,188–192` | `spec_hash` thiếu `no_float16`. Đổi chế độ chính xác vẫn có thể dùng lại vector FP16, kể cả với mô hình yêu cầu BF16/FP32. Thêm tham số này và dtype tính toán vào fingerprint. |
| Vừa | `topic_check.py:94,120` và `topic.py:43–48` | Xáo từ trước khi cắt văn bản làm thay đổi cả nội dung được nhìn thấy. Eval4 thực tế có 79 lời tác giả và 427 bài cha vượt giới hạn. Cắt trước khi xáo và tính lại AP để kết luận về thứ tự từ. |
| Vừa | `topic_eval.py:103–111` | Chỉ kiểm tra quyết định trên 900 bài mẫu. Nếu bộ lọc đổi quyết định ở các bài ngoài mẫu, báo cáo vẫn dùng mẫu cũ với trọng số tổng thể mới. Lưu và kiểm tra fingerprint toàn bộ tập `(id, kept)` lúc rút mẫu. |

**Các phần đã kiểm tra đạt**

- Cả ba mô hình, TF-IDF, chuẩn hóa và trọng số ghép chỉ học từ quá khứ. Train/held tách theo thread. Đối chiếu thực tế cả 7 kỳ, cả 3 mô hình đều khớp tập held dự kiến.
- Ánh xạ giữ đúng thứ tự và phần dư chia 4. Hiện tại 1.401.254 ID ứng viên khớp toàn bộ ID điểm, không mất dòng.
- Precision và recall eval4 tính đúng trên tổng thể đủ điều kiện gồm 85.196 bài giữ và 318.258 bài loại.
- Các số liệu có bảng đối chiếu trong `docs/02_data.md` mục 4–6 khớp `reports/tables/s2_*.md`. Bảng so sánh 4.827 bài không có bảng S2 tương ứng để xác minh.

Đã kiểm tra chỉ đọc, không sửa file.