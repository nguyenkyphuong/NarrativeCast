# HANDOFF — bàn giao giữa các session
(Session sau CHỈ cần đọc file này + CLAUDE.md + mục giai đoạn trong PLAN.md. Giữ file < 60 dòng; ghi đè, không nối dài.)

## Giai đoạn vừa xong
- S0 — Môi trường & khung repo (2026-12-21)

## Giai đoạn tiếp theo
- S1 — Tổng quan tài liệu & phát biểu bài toán (Opus)

## Trạng thái hiện tại
- Cài đặt: `make setup`; kiểm tra: `make check` (lint + test). Thêm thư viện: `uv add <gói>`.
- Lệnh chạy lại toàn bộ pipeline: chưa có, vì chưa có pipeline (thêm target vào Makefile khi có).
- Dữ liệu ở: `data/{raw,interim,processed}` (trống)
- Kết quả chính: (chưa có)
- Code: `src/narrativecast/config.py` (`load_config`), `src/narrativecast/seed.py` (`seed_everything`); cấu hình `configs/default.yaml`.

## Việc dở dang / lỗi đã biết
- (không)

## Đang chờ từ công cụ ngoài
WAITING_FOR_USER: no
- (không). Chỉ đổi thành `yes` khi mọi kênh ngoài bị chặn; ghi rõ người dùng cần làm gì (ví dụ: đăng nhập lại chatgpt.com trong Chrome).

## Ghi chú cho session sau
- Máy: Apple M4, RAM 16 GB, trống ~125 GB. Không có GPU CUDA; torch dùng MPS.
- Chưa có Homebrew libomp: nếu chọn LightGBM/XGBoost, kiểm tra import trước, có thể cần `brew install libomp`.
- Codex đã đăng nhập. `agy` đã cài, `ask_agy.sh` đã sửa lỗi bash 3.2 nhưng chưa gọi thử một prompt thật. Chưa thử ChatGPT/Gemini web.
- Lệnh chậm: tách thành các phần độc lập chạy song song (không quá tải máy), vẫn chạy đủ mọi test.
