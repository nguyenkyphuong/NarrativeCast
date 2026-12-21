#!/usr/bin/env bash
# Chạy MỘT giai đoạn trong một session Claude Code mới, không cần ngồi canh.
#   ./scripts/run_phase.sh S3            (mặc định Sonnet)
#   MODEL=opus ./scripts/run_phase.sh S4
# Cần Chrome đang mở, extension Claude in Chrome đã đăng nhập cùng tài khoản Claude, và bạn đã đăng nhập chatgpt.com, gemini.google.com.
set -euo pipefail
PHASE="$1"; MODEL="${MODEL:-sonnet}"
mkdir -p logs
PROMPT="Bắt đầu giai đoạn ${PHASE}. Đọc CLAUDE.md, docs/HANDOFF.md và mục ${PHASE} trong docs/PLAN.md (không đọc gì khác trừ khi cần).
Lập kế hoạch ngắn rồi làm tới tiêu chí 'Done khi'. Tự quyết định, ghi lý do vào docs/DECISIONS.md.
Việc có ký hiệu 🟢/🔵/💬 thì TỰ làm qua skill /delegate (💬 dùng skill /web-llm điều khiển Chrome). Không dừng chờ người dùng; chỉ đặt WAITING_FOR_USER: yes khi mọi kênh đều bị chặn.
Lệnh dài giao subagent runner. Xong thì chạy /handoff."
claude -p "$PROMPT" --chrome --model "$MODEL" --permission-mode auto 2>&1 | tee "logs/session_${PHASE}.log" | tail -n 20
