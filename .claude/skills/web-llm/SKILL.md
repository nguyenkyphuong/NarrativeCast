---
name: web-llm
description: "Tự mở ChatGPT (chatgpt.com) hoặc Gemini (gemini.google.com) trong Chrome của người dùng qua Claude in Chrome, gửi một prompt trong prompts/outbox/, chờ trả lời và lưu kết quả vào docs/external/. Dùng cho việc 💬 trong PLAN: suy luận toán, Deep Research, viết văn báo cáo."
---
Điều kiện: session chạy với `claude --chrome` (hoặc `/chrome` đã bật mặc định), Chrome đang mở và người dùng đã đăng nhập ChatGPT/Gemini.

## Quy trình (tiết kiệm token)
1. Prompt phải nằm sẵn trong `prompts/outbox/<tên>.md` (tự chứa, ghi rõ định dạng đầu ra Markdown). Nếu dài > 6.000 ký tự: tải file lên khung chat (upload) thay vì gõ, kèm câu "Đọc file đính kèm và làm theo".
2. `tabs_context_mcp` (createIfEmpty) → mở **tab mới** (`tabs_create_mcp`), không dùng tab người dùng đang mở.
3. Mở trang:
   - ChatGPT: `https://chatgpt.com/` → mở menu chọn model, chọn **GPT‑6.2 Astra**, suy luận cao (không có thì model khác như GPT‑6.2 Sol). **TUYỆT ĐỐI KHÔNG dùng GPT‑6.3 Astra** (người dùng cấm). Trước khi gửi, kiểm tra tên model đang hiện; nếu là 6.3 Astra hoặc không xác định được thì không gửi, chuyển sang `./scripts/ask_codex.sh`. Ghi lại model đã dùng.
   - Gemini: `https://gemini.google.com/app` → chọn model mạnh nhất (Carbon/Neon, chế độ suy nghĩ cao). Với việc tìm paper, bật **Deep Research** nếu có.
4. Đưa prompt vào ô nhập: ưu tiên `find` ô nhập rồi `form_input`; nếu không được thì click vào ô và `computer` type. Nhấn Enter/nút gửi. Deep Research có thể hỏi xác nhận kế hoạch: bấm "Start research".
5. Chờ: dùng Bash `sleep 45` giữa các lần kiểm tra (đừng chụp màn hình liên tục). Kiểm tra xong bằng cách tìm nút "Stop"/"Dừng" đã biến mất hoặc nút "Copy" xuất hiện dưới câu trả lời cuối. Tối đa ~25 phút với Deep Research, ~8 phút với chat thường.
6. Lấy CHỈ câu trả lời cuối (không lấy cả trang) bằng `javascript_tool`:
   - ChatGPT: `[...document.querySelectorAll('[data-message-author-role="assistant"]')].pop()?.innerText`
   - Gemini: `[...document.querySelectorAll('model-response, message-content')].pop()?.innerText`
   - Với Deep Research của Gemini: mở báo cáo, dùng nút Share/Export → Copy, hoặc lấy innerText của khung báo cáo.
   - Nếu selector không ra gì: `get_page_text` rồi tự cắt phần câu trả lời cuối.
7. Ghi vào `docs/external/<tên>_<chatgpt|gemini>.md`, dòng đầu ghi: nguồn, model, thời điểm. Đóng tab vừa mở.
8. Kiểm tra lại nội dung như mọi nguồn ngoài (con số, trích dẫn có thật, rò rỉ dữ liệu).

## Khi gặp vấn đề
- Trang đăng nhập, CAPTCHA, hết lượt dùng: không cố vượt. Chuyển sang kênh khác (`./scripts/ask_agy.sh` cho Gemini, `./scripts/ask_codex.sh` cho GPT), ghi lý do vào DECISIONS.md, chỉ đặt `WAITING_FOR_USER: yes` trong HANDOFF.md khi cả hai kênh đều không dùng được.
- Không bấm vào hộp thoại xác nhận xóa/chia sẻ. Không thay đổi cài đặt tài khoản người dùng.
- Không đưa dữ liệu cá nhân (username thật) vào prompt.
