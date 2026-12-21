# HANDOFF — bàn giao giữa các session
(Session sau CHỈ cần đọc file này + CLAUDE.md + mục giai đoạn trong PLAN.md. Giữ file < 60 dòng; ghi đè, không nối dài.)

## Giai đoạn vừa xong
- S1 — Tổng quan tài liệu & phát biểu bài toán (2026-12-21)

## Giai đoạn tiếp theo
- S2 — Dữ liệu (Opus). Đọc thêm `docs/01_problem.md` §0–2 và §9.

## Những điều đã chốt (chi tiết: `docs/01_problem.md`, `docs/DECISIONS.md`)
- **Phạm vi hẹp, không nới rộng**: tranh luận về AI viết phần mềm trên Hacker News, 01/2023–21/08/2026. Người dùng và giảng viên đều nhấn mạnh chủ đề không được quá rộng.
- Narrative = mệnh đề có lập trường, nhiều tác giả lặp lại; kho narrative bền vững, cập nhật mỗi thứ Hai.
- Nhãn chính: ngoài Top-K trong 28 ngày qua, lọt Top-K (số tác giả khác nhau) trong h = 3/7/14 ngày tới; h = 7 là chính, K = 10 dự kiến.
- Train tới 06/2025, validation 07–12/2025, **test khóa từ 05/01/2026**. Chưa ai xem nội dung hay kết quả của 2026, mới đếm số lượng.
- H1: thời gian + xã hội + ngữ nghĩa > thời gian + xã hội, theo AP ở h = 7.
- **Chất lượng phải đủ để dự báo được** (người dùng nhấn mạnh): 5 cổng G1–G5. Không qua cổng thì không đi tiếp.

## Trạng thái hiện tại
- Cài đặt: `make setup`; kiểm tra: `make check`. Pipeline chính: chưa có.
- Dữ liệu: `data/interim/s1_probe/` chỉ là phép thử (05/2024–06/2025), không dùng cho kết quả.
- Con số chính: `reports/tables/s1_feasibility.md`. AP logistic chỉ tần suất 0,33/0,35/0,43 (h = 3/7/14) so với nền 0,066/0,044/0,039, trên narrative thô.
- Tài liệu: `docs/01_literature.md`, `reports/refs.bib` (52 mục, lấy tự động từ nguồn gốc).

## Việc dở dang / lỗi đã biết
- Độ ổn định giữa hai seed còn thấp (ARI 0,41–0,51 với kho bền vững; cổng G3 đòi 0,60): việc chính của S4.
- Ba phép đo ngữ nghĩa thô chưa cải thiện dự báo: rủi ro lớn nhất của H1.
- Nhiều bài mới đọc ở mức tóm tắt (cột "Đọc" trong 01_literature.md). Bài PeerJ của Wu và cs. chưa đọc được vì trang chặn truy cập tự động.
- Script phép thử trong `scripts/s1_probe/` dùng `uv run --with`, chưa khóa phiên bản.

## Đang chờ từ công cụ ngoài
WAITING_FOR_USER: no
- Báo cáo Gemini Deep Research đang được viết; không chặn S2. Nếu có, nằm ở `docs/external/s1_literature_gemini.md`.

## Ghi chú cho session sau
- Máy: Apple M4, RAM 16 GB, torch dùng MPS. MiniLM: 48 nghìn văn bản (cắt 160 token) mất khoảng 90 giây.
- DuckDB đọc thẳng Parquet từ Hugging Face; 14 tháng của chủ đề tải xong dưới 2 phút với 5 tiến trình. Cần `install httpfs` một lần.
- Thẻ dữ liệu `open-index/hacker-news` ghi sai thống kê tổng: tự kiểm tra độ đầy đủ. Dữ liệu dừng ở 21/08/2026.
- LightGBM/XGBoost có thể cần `brew install libomp`.
- Kênh ngoài đã thử được: `ask_agy.sh` (AGY_MODEL=gemini-4-neon-high), ChatGPT web (GPT-6.3 Astra), Gemini Deep Research. Dán prompt bằng `pbcopy` + cmd+V; lấy kết quả bằng nút Sao chép + `pbpaste`, vì `javascript_tool` cắt chuỗi ở 1.000 ký tự.
- Lệnh chậm: chia phần độc lập chạy song song, vẫn chạy đủ mọi test.
