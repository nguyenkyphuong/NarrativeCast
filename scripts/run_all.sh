#!/usr/bin/env bash
# Chạy nối tiếp các giai đoạn, mỗi giai đoạn một session mới (context sạch = tiết kiệm token).
# Claude tự dùng Codex, Antigravity và ChatGPT/Gemini web (qua Chrome). Chỉ dừng khi bị chặn thật
# (ví dụ trang đăng nhập/CAPTCHA) — khi đó HANDOFF.md có WAITING_FOR_USER: yes.
#   ./scripts/run_all.sh S2 S10      (chạy từ S2 tới S10)
set -euo pipefail
FROM="${1:-S0}"; TO="${2:-S10}"
OPUS_PHASES=" S1 S2 S4 S5 S6 "
for i in $(seq "${FROM#S}" "${TO#S}"); do
  P="S$i"
  M=sonnet; [[ "$OPUS_PHASES" == *" $P "* ]] && M=opus
  echo "=== $P ($M) ==="
  MODEL="$M" ./scripts/run_phase.sh "$P"
  if grep -q "WAITING_FOR_USER: yes" docs/HANDOFF.md 2>/dev/null; then
    echo ">>> $P cần bạn: xem mục 'Đang chờ từ công cụ ngoài' trong docs/HANDOFF.md"; exit 0
  fi
done
echo "Đã chạy xong $FROM → $TO."
