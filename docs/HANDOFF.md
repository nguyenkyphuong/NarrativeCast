# HANDOFF — bàn giao giữa các session
(Session sau CHỈ cần đọc file này + CLAUDE.md + mục giai đoạn trong PLAN.md. Giữ file < 60 dòng; ghi đè, không nối dài.)

## Giai đoạn vừa xong
- S2 — Dữ liệu (2026-12-22). Qua G1.
- Chuẩn bị trước S3 (2026-12-22): Google Colab và dọn dẹp. S3 **chưa bắt đầu**.

## Giai đoạn tiếp theo
- S3 — Tiền xử lý & biểu diễn văn bản (Sonnet). Đọc thêm `docs/02_data.md` §4–6.

## Những điều đã chốt (chi tiết: `docs/01_problem.md`, `docs/02_data.md`, `docs/DECISIONS.md`)
- Phạm vi hẹp: tranh luận về AI viết phần mềm trên Hacker News. Dữ liệu **nối tới 20/12/2026** qua API chính thức (quyết định trước khi xem kết quả), cho 50/50/49 origin test ở h = 3/7/14.
- Train tới 06/2025, validation 07–12/2025, test khóa từ 05/01/2026. Chưa ai đọc nội dung sau 06/2025; 2026 mới chỉ được đếm.
- Bộ lọc chủ đề: regex ứng viên (từ vựng tự mở rộng từ 3 tháng trước) + bộ phân loại hai tầng cập nhật theo 7 kỳ, chỉ học nhãn trước kỳ. Ngưỡng chung 0,752.
- Tác giả băm HMAC (khóa `data/.author_key`, không commit). `parent` trỏ tới bài sau bị xóa; sửa giờ chỉ nhìn 20 id trước, ngưỡng 4 giờ.

## Trạng thái hiện tại
- Tái tạo dữ liệu: `make data` (chạy tiếp được; cache có dấu vân tay). Test: `make test` (24 xanh).
- **Tập chính: `data/processed/topic.parquet`**, cột `id, type, t, author, root, parent, root_title, text, quote`; `quote` là đoạn trích người khác, tách khỏi lời tác giả.
- Trung gian: `data/interim/{clean,candidates,topic_scores,topic_model}`; trạng thái `dead`/`deleted` chỉ có trong `data/audit/`.
- Bảng: `reports/tables/s2_data_quality.md`, `s2_topic_filter.md`, `s2_topic_boundary.md`. Hình: `reports/figures/s2_volume.png`.
- Con số chính:
  - 189.691 bài đúng chủ đề, 46.791 tác giả, 38.033 thread; 0 ngày trống trên 1.450 ngày.
  - **G1 precision 0,905 (KTC 0,856–0,938)** theo đa số Claude/Gemini/Codex gán mù; recall trong ứng viên 0,384.

## Việc dở dang / lỗi đã biết
- **Bộ lọc nhảy bậc ở mốc kỳ**: tỉ số mô hình mới/cũ trên cùng tháng là 0,83–1,65; lớn nhất 1,65 ở 07/2025, 1,23 ở 01/2026. S4/S5 cần tính đến khi đo tăng trưởng quanh các mốc này (01/2024, 07/2025, 01/2026).
- Giai đoạn phát triển thưa: khoảng 25–110 bài/ngày (2023–06/2025); có tuần một thread chiếm 57% số bài. 1% tác giả viết khoảng 20% số bài.
- Recall khoảng 0,4: narrative nhỏ có thể thiếu bài.
- Từ S1 còn tồn: ARI giữa seed thấp (việc của S4); script phép thử S1 chưa khóa phiên bản.

## Đang chờ từ công cụ ngoài
WAITING_FOR_USER: no
- (không). Codex đã soát rò rỉ code S2 (`docs/external/s2_leakage_codex.md`); mọi lỗi đã sửa và S2 đã chạy lại.

## Ghi chú cho session sau
- Máy: Apple M4, RAM 16 GB, MPS. Chấm toàn bộ 1,4 triệu ứng viên bằng hai mô hình mất khoảng 3 giờ; huấn luyện 7 kỳ × 2 mô hình khoảng 1 giờ.
- **GPU**: `./scripts/run_colab.sh -n <tên> -i <vào> -o <ra> -- python -m ...` (Colab Pro, T4). Cài thư viện mất khoảng 2 phút mỗi phiên, nên gộp việc. Đầu vào có cột `author` bị từ chối: phải tạo file chỉ gồm `id, text`. Khuôn mẫu có checkpoint: `src/narrativecast/gpu_check.py`.
- Dọn dẹp 2026-12-22: 0 phiên Colab phải tắt, đã xóa 9 mục (9 MB).
- Dọn dẹp: `./scripts/cleanup.sh` (thêm `--apply` mới xóa). Đang chờ người dùng quyết định: `data/interim/{s2_ctx_dev.parquet (2,9 GB), topic_model_m0, topic_scores_m0, s2_holdout.csv}` không code nào nhắc tới.
- Gán nhãn hàng loạt: `scripts/s2_label.sh codex|agy <dir> 4`. Quota Codex và agy đều có lúc cạn; khi đó dùng subagent Claude Sonnet làm người gán thứ ba.
- Pattern regex: dùng `(?-u:\b)`, nhanh gấp khoảng 10 lần `\b` unicode trong polars.
- ClickHouse Playground giới hạn 60.000 dòng/giờ; API Firebase của HN không giới hạn (96 kết nối song song chạy ổn).
- Kênh ngoài: `ask_agy.sh` (AGY_MODEL=gemini-4-neon-high), ChatGPT web, Gemini Deep Research; dán bằng `pbcopy` + cmd+V.
