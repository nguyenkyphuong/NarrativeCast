# PLAN — NarrativeCast (mỗi giai đoạn = 1 session Claude Code riêng)

Đây là khung khởi đầu. Từ S1 trở đi, Claude được viết lại nội dung các giai đoạn sau cho phù hợp với phương pháp đã chọn (ghi lý do vào DECISIONS.md). Mỗi giai đoạn chỉ ghi **mục tiêu** và **tiêu chí xong**, không áp phương pháp.

Công cụ có thể dùng: 🟣 Claude Code · 🟢 Codex CLI (ChatGPT Plus) · 🔵 Antigravity CLI `agy` (Google AI Pro) · 💬 ChatGPT/Gemini web, Claude tự điều khiển qua Chrome bằng skill `/web-llm`. Claude tự quyết dùng công cụ nào cho việc nào.
Model Claude: **Opus** cho S1, S2, S4, S5, S6; **Sonnet** cho phần còn lại.

---

## S0 — Môi trường & khung repo · Sonnet ✅
- Mục tiêu: môi trường Python tái lập được, khung repo theo CLAUDE.md §6, lệnh chạy test.
- [x] **Done khi**: test rỗng chạy xanh, commit đầu tiên.

## S1 — Tổng quan tài liệu & phát biểu bài toán · **Opus**
- Mục tiêu: hiểu các nghiên cứu **gần đây (ưu tiên từ 2023)** sát nhất với bài toán, rồi **tự chọn** định nghĩa, dữ liệu cần có, phương pháp, baseline và cách đánh giá dựa trên đó.
- Gợi ý: nhờ Gemini Deep Research và ChatGPT (suy luận cao) qua `/web-llm` để mở rộng tìm kiếm và phản biện; tự kiểm tra từng paper có thật và đúng năm.
- **Done khi**:
  - `docs/01_literature.md`: các công trình liên quan (đa số từ 2023 trở đi; bài cũ hơn chỉ khi là nền tảng, có ghi lý do), mỗi cái có nguồn kiểm tra được, và bảng "họ làm gì / dùng được gì cho đề tài".
  - `docs/01_problem.md`: phát biểu hình thức mọi điểm ở CLAUDE.md §2, kèm lý do và nguồn.
  - `docs/DECISIONS.md`: các lựa chọn chính kèm nguồn và phương án đã loại.
  - Các mục S2–S10 bên dưới được viết lại cụ thể theo các lựa chọn này.
  - `reports/refs.bib`.

## S2 — Dữ liệu · **Opus**
- Mục tiêu: chọn chủ đề, nền tảng và dataset (không giới hạn ở ví dụ trong đề), tải, làm sạch và khám phá dữ liệu đáp ứng yêu cầu rút ra ở S1.
- **Done khi**: dữ liệu chuẩn hóa tải lại được bằng script, báo cáo khám phá dữ liệu kèm hình, nguồn và điều khoản ghi rõ, lý do chọn trong DECISIONS.md.

## S3 — Tiền xử lý & biểu diễn văn bản · Sonnet
- **Done khi**: bước này chạy lại được bằng một lệnh, kết quả trung gian được lưu để không tính lại.

## S4 — Phát hiện & theo dõi narrative theo thời gian · **Opus**
- **Done khi**: có narrative theo từng thời điểm và quan hệ giữa chúng qua thời gian, có hình minh họa, có đánh giá chất lượng và độ ổn định, có test tự động chứng minh không rò rỉ tương lai, subagent `leakage-auditor` không còn lỗi nghiêm trọng.

## S5 — Nhãn, đặc trưng, baseline & khung đánh giá · **Opus**
- **Done khi**: nhãn đúng định nghĩa ở S1, khung đánh giá theo thời gian, kết quả các baseline đã chọn trong `reports/tables/`.

## S6 — Mô hình chính · **Opus**
- **Done khi**: kết quả mô hình chính so với baseline theo các horizon, có độ bất định, xác suất đầu ra được kiểm tra là có ý nghĩa, `leakage-auditor` không còn lỗi nghiêm trọng.

## S7 — Ablation, phân tích lỗi, case study · Sonnet
- **Done khi**: ablation trả lời câu hỏi "ngữ nghĩa có giúp không", phân tích lỗi, case study trên dữ liệu thật đã chọn, minh họa kiểu "diễn biến qua các tuần → dự đoán → kiểm chứng" như ví dụ trong đề, `docs/07_analysis.md`.

## S8 — Demo · Sonnet
- **Done khi**: demo tương tác chạy bằng một lệnh, hiển thị đúng output đề yêu cầu và "dự đoán so với thực tế", có ảnh chụp màn hình.

## S9 — Báo cáo, slide, vấn đáp · Sonnet
- **Done khi**: báo cáo PDF dạng bài báo, slide, `reports/QA.md`; mọi con số trong báo cáo khớp `reports/tables/`.

## S10 — Kiểm toán cuối · Sonnet
- **Done khi**: clone sạch chạy lại được, review độc lập (subagent + agent ngoài) không còn lỗi nghiêm trọng, README hoàn chỉnh, `docs/GRADING_CHECKLIST.md` tick đủ.
