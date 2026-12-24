# Các đợt nhãn huấn luyện của bộ lọc chủ đề

Nhãn và trọng số ở `configs/topic_labels.csv` (cột `batch`). Mỗi file `.py` là bản ghi nguyên văn đoạn mã đã rút mẫu, để kiểm được khung, tầng và seed; không phải bước của `make data`.

| Đợt | Khung (ứng viên của ngày rút) | Tầng (số bài) | Seed | Bên gán | Số nhãn dùng |
|---|---|---|---|---|---|
| train | 01–03/2023 | lời tác giả có từ AI (chữ số đầu) × có từ lập trình (chữ số sau): 11: 500, 01: 400, 10: 300, 00: 300 | 42 | Codex | 1.500 |
| train2 | như trên, trừ bài đã rút | 1.500 / 1.300 / 700 / 1.000 | 43 | Codex | 4.500 |
| train3 | như trên, trừ bài đã rút | 3.300 / 2.600 / 1.500 / 1.600 | 44 | Codex | 9.000 |
| eval1 | 04/2023–06/2025 (mẫu kiểm tra của bản đầu, sau chuyển thành nhãn học) | được giữ 200, bị loại 300 | không ghi lại | Gemini và Claude, chỉ giữ bài trùng nhãn | 477 / 500 đã rút |
| p1 | 04–12/2023 | điểm bộ lọc bản 0: ≤ −3 (30%), −3 đến 2 (30%), > 2 (40%) | 61 | Gemini | 1.500 |
| p2 | 2024 | như p1 | 61 | Gemini | 1.100 / 2.000 đã rút |
| p3 | 01–06/2025 | như p1 | 61 | Gemini | 1.750 / 2.000 đã rút |
| p4 | 07–12/2025 | như p1 | 61 | Gemini | 950 / 2.000 đã rút |
| p5 | 6 kỳ 04/2023–12/2025, trừ bài đã có nhãn | điểm bản 1: < 0,05 (100), < 0,3 (220), < 0,752 (260), còn lại (120) mỗi kỳ | 11 | Codex, Claude | 4.200 |
| p6 | như p5 | 150 / 320 / 380 / 150 mỗi kỳ | 12 | Codex, Gemini | 5.950 / 6.000 đã rút |
| p7 | 01/2023–12/2025, chỉ ứng viên mới có nhờ nhóm từ kỹ thuật | 7 kỳ × (10% điểm TF-IDF cao nhất: 360, còn lại: 360) | 700–706 | Codex, Claude | 5.040 |

- `weight` = số bài của tầng / số bài rút. Ở p2, p3, p4, p6 chỉ một phần số lô được gán xong; lô nào được dùng thì dùng trọn 50 bài. Thứ tự bài đã xáo trộn trước khi chia lô, nên phần được dùng vẫn là mẫu ngẫu nhiên của đợt.
- `fit_weight` chỉnh lại để tổng mỗi ô kỳ × nhóm từ khóa bằng số ứng viên thật (`python -m narrativecast.data.topic weights`).
- Bên gán chỉ thấy số thứ tự, tiêu đề, bài cha và nội dung; không thấy tầng, điểm lọc hay giờ đăng.
- Văn bản mẫu nằm ở `data/interim/s2_labels/` (không commit).
