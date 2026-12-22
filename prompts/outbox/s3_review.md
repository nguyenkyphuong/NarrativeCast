Soát chéo code giai đoạn S3 (chỉ đọc, KHÔNG sửa file). Phạm vi: src/narrativecast/embed/{units,encode,pairs,evaluate}.py, scripts/s3_colab.sh, mục `embedding` trong configs/default.yaml, tests/test_embed.py, docs/03_codebook_pairs.md và các dòng S3 trong docs/DECISIONS.md.

Bối cảnh: mỗi bình luận được cắt thành đơn vị, nhúng theo tháng, có cache theo mã băm. Các phương án biểu diễn được so trên cặp bình luận gán nhãn S/O/D/M, chỉ từ 04/2023–06/2025. Mọi thứ tại thời điểm T chỉ được dùng dữ liệu trước T.

Tìm lỗi THẬT, ưu tiên: (1) rò rỉ tương lai; (2) cache trả vector cũ hoặc sai thứ tự; (3) sai trong AUC, bootstrap theo bài neo, chọn/báo cáo lẫn nhau, KTC của chênh lệch; (4) thiên lệch trong cách gộp cặp làm so sánh không công bằng; (5) script Colab gửi dữ liệu cá nhân hoặc bỏ sót lỗi. Không nêu góp ý về phong cách.

Trả lời bằng tiếng Việt, tối đa 60 dòng: mỗi lỗi gồm file:dòng, tình huống sai cụ thể, mức (nghiêm trọng / vừa / nhẹ), cách sửa. Nếu một mục không có lỗi thì nói rõ là đã kiểm tra.
