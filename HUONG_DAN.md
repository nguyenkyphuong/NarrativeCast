# Hướng dẫn: để Claude Code tự làm trọn đồ án NarrativeCast (macOS)

Ý tưởng: **mỗi giai đoạn = 1 session Claude Code mới** (context sạch nên tốn ít token). Giữa các session, "trí nhớ" nằm trong file: `CLAUDE.md` (luật chung), `docs/PLAN.md` (11 giai đoạn S0→S10), `docs/HANDOFF.md` (bàn giao). Việc nặng mà không cần Claude thì **Claude tự giao** cho Codex (ChatGPT Plus), Antigravity (Google AI Pro) và tự mở ChatGPT/Gemini web trong Chrome của bạn. Bạn không phải dán tay.

---

## Bước 1 — Cài công cụ (một lần, khoảng 15 phút)

```bash
# Homebrew (nếu chưa có): https://brew.sh
brew install git node uv pandoc

# Claude Code (bộ cài chính thức, tự cập nhật)
curl -fsSL https://claude.ai/install.sh | bash
claude --version            # mở terminal mới nếu báo "command not found"

# Codex CLI — đăng nhập bằng tài khoản ChatGPT Plus, không tốn phí thêm
npm install -g @openai/codex
codex login                 # chọn "Sign in with ChatGPT"

# Antigravity CLI (agy) — thay cho Gemini CLI (Gemini CLI đã ngừng cho gói AI Pro từ 18/06/2026)
curl -fsSL https://antigravity.google/cli/install.sh | bash
agy                         # đăng nhập Google lần đầu, gõ /exit để thoát
agy models                  # xem tên model, ví dụ Gemini 4 Carbon / Neon
```

Chọn model cho Codex: mở `codex`, gõ `/model`, chọn **GPT‑6.2 Astra** và mức suy luận cao. Không dùng GPT‑6.3 Astra. Các script của dự án tự ghim model trong `scripts/codex_model.sh`, không phụ thuộc lựa chọn này.

**Claude in Chrome (để Claude tự dùng ChatGPT/Gemini web):**
1. Extension Claude in Chrome phải đăng nhập **cùng tài khoản Claude** với Claude Code (kiểm tra bằng `/status` trong Claude Code).
2. Trong Chrome, đăng nhập sẵn `chatgpt.com` (Plus) và `gemini.google.com` (AI Pro). Để Chrome luôn mở khi Claude chạy.
3. Chạy `claude --chrome` lần đầu, nhấn Enter ở hộp thoại giới thiệu, rồi gõ `/chrome` → bật **Enabled by default** nếu muốn khỏi gõ `--chrome`. (Bật mặc định tốn thêm chút context, nên kit dùng cờ `--chrome` trong script là đủ.)
4. Ở chế độ **auto**, Claude được phép thao tác trên chatgpt.com và gemini.google.com mà không hỏi từng bước.

## Bước 2 — Tạo thư mục dự án

1. Giải nén `narrativecast-kit.zip` vào `~/narrativecast` (hoặc nơi bạn muốn).
2. Chạy:
```bash
cd ~/narrativecast
bash setup.sh               # tạo AGENTS.md, GEMINI.md (trỏ tới CLAUDE.md), git init, kiểm tra công cụ
```

## Bước 3 — Plugin và MCP miễn phí (đã cấu hình sẵn)

`.mcp.json` trong kit đã khai báo 3 MCP. Lần đầu chạy `claude` trong thư mục, bấm **chấp nhận** khi được hỏi:
| MCP | Dùng để | Ghi chú |
|---|---|---|
| **context7** | Tra tài liệu mới nhất của các thư viện Claude chọn dùng, để code không dùng API cũ | Miễn phí, không cần key |
| **hf** (Hugging Face) | Tìm dataset, model embedding | Miễn phí; đăng nhập HF nếu được hỏi |
| **playwright** | Mở demo, bấm thử, chụp màn hình cho báo cáo | Chạy local qua `npx` |

Cài máy chủ ngôn ngữ Python trước: `npm install -g pyright`. Rồi trong Claude Code, gõ:
```
/plugin install pyright-lsp@claude-plugins-official      # hiểu code Python chính xác hơn, ít đọc file thừa
/plugin install commit-commands@claude-plugins-official  # lệnh commit gọn
```
(Nếu tên plugin khác đi, gõ `/plugin` → tab **Discover** → tìm "python" và "commit".)

Không nên cài thêm nhiều MCP: mỗi MCP vẫn chiếm một ít context. Gõ `/mcp` để tắt cái không dùng. `/code-review` có sẵn, dùng ở S10.

Kit cũng có sẵn:
- Skill **`/handoff`**: kết thúc giai đoạn (cập nhật HANDOFF, PLAN, DECISIONS, commit, in câu lệnh cho session sau).
- Skill **`/delegate`**: giao việc cho Codex / Antigravity / ChatGPT‑Gemini web.
- Subagent **`leakage-auditor`** (soát rò rỉ dữ liệu, như giảng viên khó tính) và **`runner`** (model Haiku, chạy lệnh dài, chỉ trả tóm tắt).
- `.claude/settings.json`: cho phép sẵn lệnh an toàn (uv, python, pytest, git commit…), chặn đọc `.env`, `sudo`, `git push --force`.

## Bước 4 — Chạy từng giai đoạn

**Cách A — có mặt, chạy tay (khuyên dùng cho S0–S2 để quen):**
```bash
cd ~/narrativecast
claude --chrome
```
- Bấm **Shift+Tab** tới chế độ **auto** (tự sửa file, tự chạy lệnh; chỉ chặn việc rủi ro).
- Dán câu lệnh của giai đoạn trong `prompts/SESSION_PROMPTS.md`.
- Khi nó chạy `/handoff` xong: gõ `/clear` rồi dán lệnh giai đoạn tiếp theo. **Đừng làm nhiều giai đoạn trong một session.**

**Cách B — tự động "tung hoành", mỗi giai đoạn một session mới:**
```bash
./scripts/run_all.sh S0 S10       # chạy lần lượt; S1, S2, S4, S5, S6 dùng Opus, còn lại Sonnet
./scripts/run_phase.sh S5         # hoặc chạy lẻ một giai đoạn
```
Claude tự gọi Codex, Antigravity và tự mở ChatGPT/Gemini trong Chrome. Script chỉ **dừng** khi bị chặn thật, ví dụ ChatGPT đòi đăng nhập lại hoặc có CAPTCHA (`WAITING_FOR_USER: yes` trong `docs/HANDOFF.md`). Bạn xử lý xong rồi chạy tiếp từ giai đoạn đó.

Muốn tự do hoàn toàn (không hỏi gì): thêm `--dangerously-skip-permissions`, **chỉ** khi chạy trong thư mục riêng này hoặc máy ảo. Chế độ auto thường đã đủ.

## Bước 5 — Chia việc với ChatGPT / Gemini / Antigravity

Bạn không phải làm gì ở bước này: Claude tự chia việc.

| Giai đoạn | Claude tự giao cho | Việc |
|---|---|---|
| Công cụ | Thường được giao |
|---|---|
| ChatGPT web (GPT‑6.2 Astra, suy luận cao; không dùng 6.3 Astra), qua Chrome | Phản biện phương pháp, suy luận toán, viết văn |
| Gemini web (Deep Research), qua Chrome | Tìm paper (ưu tiên từ 2023), tìm dataset |
| Antigravity `agy` | Nghiên cứu dài, xử lý văn bản hàng loạt |
| Codex CLI | Code có spec rõ, unit test, review chéo |

Claude tự quyết giao gì cho ai; bảng trên chỉ là xu hướng thường gặp.

Nếu ChatGPT hoặc Gemini web báo hết lượt hay đòi đăng nhập, Claude tự chuyển sang `codex`/`agy` thay thế, chỉ dừng hỏi bạn khi cả hai đều không dùng được. Lúc Claude điều khiển Chrome, bạn có thể xem nhưng đừng bấm vào các tab nó đang dùng.

Mẹo: khi hết quota Claude giữa chừng, mở **Antigravity** trong cùng thư mục; nó đọc `AGENTS.md` (cùng nội dung CLAUDE.md) và dùng được cả Claude Sonnet/Opus trên quota Google AI Pro. Dán cùng câu lệnh giai đoạn, bảo nó cập nhật HANDOFF.md khi xong.

## Mẹo tiết kiệm token

- `/clear` giữa các giai đoạn; `/compact` khi một giai đoạn dài; `/context` để xem cái gì đang chiếm chỗ; `/usage` để xem quota.
- Opus cho S1, S2, S4, S5, S6, Sonnet cho phần còn lại (`/model`). Hạ `/effort` khi làm việc đơn giản.
- Lệnh dài để subagent `runner` chạy; Claude chỉ đọc tóm tắt.
- Câu lệnh cụ thể ("làm S5 theo PLAN") thay vì mơ hồ ("làm tiếp đi").
- Nếu nó đi sai hướng: **Esc** để dừng, **Esc Esc** hoặc `/rewind` để quay lại điểm trước.

## Để thực sự được 10

Kit đã cài "tiêu chuẩn điểm 10" vào `CLAUDE.md` và `docs/GRADING_CHECKLIST.md`: tài liệu mới (từ 2023), phát biểu hình thức, chống rò rỉ thời gian, baseline có căn cứ, kiểm định thống kê, ablation, case study, demo, báo cáo dạng paper. Kit **không áp sẵn** phương pháp, mô hình hay chủ đề dữ liệu nào: Claude tự nghiên cứu và tự chọn ở S1, S2, ghi lý do vào `docs/DECISIONS.md`. Phần còn lại là **bạn phải hiểu nó khi vấn đáp**: S9 sinh `reports/QA.md` với 30 câu hỏi; hãy đọc `docs/DECISIONS.md` (lý do của từng lựa chọn) trước buổi bảo vệ.
