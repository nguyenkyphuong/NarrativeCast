Bạn là người phản biện khó tính. CHỈ ĐỌC, không sửa file. Soát các file sau của dự án NarrativeCast (dự báo narrative, dữ liệu Hacker News 2022–2025; mọi thứ học tại thời điểm T chỉ được dùng dữ liệu trước T):

- src/narrativecast/data/candidates.py, topic.py, topic_outside.py, topic_eval.py, topic_remote.py, topic_check.py, topic_compare.py
- src/narrativecast/embed/confirm.py, embed/pairs.py, embed/units.py
- scripts/s2_colab.sh, scripts/s3_colab.sh
- phần liên quan trong docs/02_data.md, docs/03_representation.md, configs/default.yaml

Không mở .env, không đọc thư mục ngoài repo. Tìm:
1. Rò rỉ tương lai (nhãn, từ vựng, cách ghép, ngưỡng, chọn mô hình) theo kỳ.
2. Sai thống kê: trọng số lấy mẫu tầng, ước lượng recall hai vòng, KTC, mẫu kiểm tra trùng với nhãn huấn luyện (kể cả cùng thread).
3. Lỗi code làm sai kết quả âm thầm: join mất dòng, thứ tự dòng, ghi đè, cache cũ không được phát hiện khi đổi danh sách ứng viên.
4. Khẳng định trong tài liệu không được số liệu đỡ.

Mỗi phát hiện: mức độ (nặng/vừa/nhẹ), file:dòng, kịch bản hỏng cụ thể, cách sửa ngắn. Bỏ qua chuyện văn phong. Không tìm thấy thì nói thẳng.
