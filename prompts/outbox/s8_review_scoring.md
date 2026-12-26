Bạn soát mã, CHỈ ĐỌC, không sửa tệp nào, không chạy lệnh mạng. Repo: NarrativeCast (đọc CLAUDE.md nếu cần).

Bối cảnh: dự báo đăng ký trước (reports/registered/2026-12-25_h28.json) sắp được chấm bằng bài mới. Luật: reports/registered/2026-12-25_h28_scoring.md, 2026-12-26_level_scoring.md, 2026-12-26_preliminary_scoring.md. Mã: src/narrativecast/registered/{collect,embed,assign,score}.py; mã gốc để so: src/narrativecast/{narratives/registry.py,forecast/second_opinion.py,forecast/labels.py,direction/model.py,data/topic.py}.

Việc: tìm lỗi khiến con số chấm SAI hoặc KHÔNG đúng luật. Tập trung: phép tính độ lệch Poisson sau quy tổng, RPS và mẫu số, tập hàng (n >= 3, mọi narrative còn sống), nhãn của bộ gán hai (n và c cùng bộ hai), cắt cửa sổ [T, min(end, T+28 ngày)), tác giả đếm một lần, gộp nhiều origin, kiểu số (UInt tràn), join làm rơi hoặc nhân hàng, thứ tự hàng giữa các mô hình, run_more dùng trọng số đã lưu.
KHÔNG tính hay in số kết quả của origin 2026-11-30, 2026-12-07, 2026-12-14. Có thể chạy `.venv/bin/python -m narrativecast.registered.score check`.

Trả lời tiếng Việt, dưới 400 từ: từng lỗi có tệp:dòng, ví dụ đầu vào làm sai, mức nặng; rồi danh sách điều đã kiểm và thấy đúng. Không thấy lỗi thì nói thẳng, đừng bịa.
