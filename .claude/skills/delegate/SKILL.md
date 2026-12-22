---
name: delegate
description: Giao một việc tự chứa (code có spec rõ, unit test, tra cứu tài liệu, nghiên cứu, viết văn, review chéo) cho Codex CLI, Antigravity CLI hoặc ChatGPT/Gemini web để tiết kiệm token Claude.
---
Chọn kênh:
- **Codex** (`./scripts/ask_codex.sh`): việc code có spec rõ, không cần hiểu toàn bộ dự án: khung, test, giao diện, refactor cơ học, review chéo.
- **Antigravity** (`./scripts/ask_agy.sh`): nghiên cứu web dài, xử lý văn bản hàng loạt, tóm tắt tài liệu dài. Tìm paper thì ưu tiên công bố từ 2023.
- **ChatGPT / Gemini web** (skill `/web-llm`, tự điều khiển Chrome): suy luận toán học (ChatGPT Astra), Deep Research (Gemini), viết văn dài. Không chờ người dùng dán tay.
- **Google Colab** (`./scripts/run_colab.sh`): không phải agent mà là GPU, cho embedding và train/tune mô hình sâu (S3, S6, S7). Mẫu lệnh ở đầu script; chạy nền và chỉ đọc cuối log. Bước chạy phải có checkpoint như `src/narrativecast/gpu_check.py`. Bị ngắt thì chạy lại đúng lệnh cũ. Kiểm tra kết quả xong thì `touch <thư mục>/checkpoints.verified` để lần dọn dẹp sau được xóa checkpoint.

Quy trình (cho agent ngoài):
1. Viết prompt TỰ CHỨA vào `prompts/outbox/<giai_doan>_<ten>.md`: bối cảnh 3–5 dòng (dẫn tới CLAUDE.md/AGENTS.md nếu là CLI), đầu vào, đầu ra mong muốn (đường dẫn file, định dạng), tiêu chí chấp nhận, điều cấm (không sửa file ngoài phạm vi).
2. Gọi script tương ứng hoặc skill `/web-llm`; output lưu vào `docs/external/`. Chạy nền nếu lâu. Trong lúc chờ web trả lời, có thể chạy song song việc Codex/agy.
3. Chỉ đọc phần tóm tắt/kết quả (`head -n 80`), rồi `git diff --stat` nếu agent ngoài sửa code.
4. KIỂM TRA trước khi chấp nhận: chạy test, soát rò rỉ thời gian, kiểm tra trích dẫn có thật. Agent ngoài có thể sai — Claude chịu trách nhiệm cuối.
