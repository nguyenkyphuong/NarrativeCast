Bạn là người soát mã độc lập. Chỉ đọc, KHÔNG sửa file. Dự án dự báo narrative theo thời gian; luật quan trọng nhất: không rò rỉ tương lai.

Soát bộ lọc chủ đề mới: src/narrativecast/data/topic.py, topic_remote.py, topic_eval.py, topic_check.py, boundary.py, topic_human.py, scripts/s2_colab.sh, mục topic trong configs/default.yaml, tests/test_data.py; và phần dùng lại vector trong src/narrativecast/embed/encode.py (known_vectors, encode_months).

Tìm: (1) rò rỉ tương lai: mô hình, TF-IDF, trọng số ghép hay chuẩn hóa của một kỳ có dùng nhãn hay văn bản đăng từ đầu kỳ đó trở đi không; thread có nằm ở cả hai phía train/held không; (2) sai sót khi đổi id sang số thứ tự và đổi ngược (thứ tự, phần dư chia 4, join mất dòng); (3) cache dùng lại sai (dấu vân tay thiếu thứ gì); (4) ước lượng precision/recall sai trọng số hay sai tổng thể; (5) lỗi thật khác. Số liệu trong docs/02_data.md mục 4-6 có khớp reports/tables/s2_*.md không.

Chỉ nêu lỗi thật, mỗi lỗi: file:dòng, kịch bản sai cụ thể, mức nặng (cao/vừa/thấp), cách sửa. Không có lỗi thì nói rõ đã kiểm gì. Trả lời tiếng Việt, ngắn.
