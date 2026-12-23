# HANDOFF — bàn giao giữa các session
(Session sau CHỈ cần đọc file này + CLAUDE.md + mục giai đoạn trong PLAN.md. Giữ file < 60 dòng; ghi đè, không nối dài.)

## Giai đoạn vừa xong
- S3 — Tiền xử lý & biểu diễn (2026-12-23). Trong S3, bộ lọc chủ đề của S2 cũng được làm lại, nên **mọi số cũ về 189.691 bài đã hết hiệu lực**.

## Giai đoạn tiếp theo
- S4 — Phát hiện & theo dõi narrative (Opus). Đọc thêm `docs/03_representation.md` §1, §5 và `docs/02_data.md` §4–5.

## Những điều đã chốt (chi tiết: `docs/01_problem.md`, `docs/02_data.md`, `docs/03_representation.md`, `docs/DECISIONS.md`)
- Phạm vi: tranh luận về AI viết phần mềm trên Hacker News, 01/2023–20/12/2026. Train tới 06/2025, validation 07–12/2025, test khóa từ 05/01/2026.
- Chưa ai đọc nội dung sau 06/2025 để thiết kế; AI chỉ gán nhãn chủ đề 07–12/2025 cho mô hình lọc kỳ 2026-01.
- Bộ lọc: MPNet + RoBERTa-large + TF-IDF, cập nhật 7 kỳ, chỉ học nhãn trước kỳ, ngưỡng 0,5.
- Biểu diễn chính: `qwen4b_stance/comment` (2.560 chiều). Phụ: `small` (0.6B, độ nhạy), `split` (0.6B theo đoạn), `leak_check` (MiniLM, ra đời trước dữ liệu).

## Trạng thái hiện tại
- Tập chính `data/processed/topic.parquet`: **395.237 bài, 69.581 tác giả, 62.394 thread, 0 ngày trống**.
- Đọc vector: `corpus_embeddings(cfg, "main")` trong `narrativecast.embed.encode`, trả về bảng đơn vị và ma trận cùng thứ tự dòng.
- Lệnh: `make data`, `make embed` (bỏ qua tháng đã có), `make embed-eval`, `make test` (34 xanh).
- Bảng: `reports/tables/s2_filter_compare.md`, `s2_topic_check.md`, `s2_human_eval4.md`, `s3_representation.md`, `s3_confirm.md`, `s3_human.md`.
- Con số chính:
  - Bộ lọc trên mẫu mới eval4: precision 0,890 (0,850–0,921), recall trong ứng viên 0,769 (0,718–0,824). Người chấm mù 80 bài: khớp AI 72/80, κ 0,79; precision theo người 0,90.
  - Biểu diễn chính: S@1 − O@1 = 0,450 (0,393–0,507); bản 0.6B 0,307. Người kiểm 50 cặp: khớp 84%, κ 0,75.

## Việc dở dang / lỗi đã biết
- **Độ gần không đủ để gộp narrative**: bài gần nhất cùng mệnh đề chỉ 45%; theo tứ phân vị cosine là 32/36/49/64%. S4 cần thêm bước kiểm (gợi ý: NLI theo cặp, hoặc LLM chấm); ngưỡng cosine đặt theo từng mô hình.
- Bước nhảy của bộ lọc ở mốc kỳ còn 0,86–1,22 (lớn nhất ở 07/2025); S4/S5 cần tính đến khi đo tăng trưởng quanh mốc này.
- Precision từng kỳ 0,79–0,92; kỳ đầu (04/2023) thấp nhất. Muốn siết ngưỡng thì dùng điểm trong `data/interim/topic_scores`, không cần chạy lại.
- Trọng số bộ lọc mới không có tại máy (huấn luyện trên Colab, chỉ tải điểm về). Lọc bài mới thì phải huấn luyện lại.
- Các bảng so sánh embedding được đo trên tập trước khi nới bộ lọc.
- Từ S1 còn tồn: ARI giữa seed thấp (việc của S4).
- Đã hứa: chấm mù một mẫu 2026 cho bộ lọc, **chỉ để báo cáo**, sau khi phương pháp đã khóa.

## Đang chờ từ công cụ ngoài
WAITING_FOR_USER: no
- (không). Codex đã soát code S3 và bộ lọc mới (`docs/external/s3_review_codex.md`, `s2_filter_review_codex.md`).

## Ghi chú cho session sau
- Máy: Apple M4, RAM 16 GB, thường có agent của dự án khác chạy cùng. Ma trận 4B nặng 2 GB (float16), đổi sang float32 là 4 GB: đọc theo tháng bằng `mmap_mode="r"`, hoặc cắt còn 256 chiều (gần như không mất gì ở vòng 1).
- Mặc định chạy tại máy; Colab chỉ khi thật nặng (CLAUDE.md §0.7). Máy ảo bị thu hồi sau khoảng 30 phút không có `colab exec`, kể cả khi đang tải file.
- Cấm GPT-6.3 Astra; script đã ghim `gpt-6.2-astra`. Quota Antigravity tuần này còn ít; hết thì dùng Claude (`s2_label.sh claude`), nhưng giữ ít nhất một họ khác để kiểm chéo.
- Người dùng sẵn lòng chấm tay. S4 nên chuẩn bị trang chấm narrative tiếng Việt (khoảng 100 mục, 1 giờ) theo mẫu trang của S2 (`data/topic_human.py`).
