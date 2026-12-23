#!/usr/bin/env bash
# Giao việc cho Codex CLI (dùng quota ChatGPT Plus). Cách dùng:
#   ./scripts/ask_codex.sh prompts/outbox/s0_scaffold.md [ten_output]
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/codex_model.sh"
PROMPT_FILE="$1"; NAME="${2:-$(basename "$PROMPT_FILE" .md)}"
mkdir -p docs/external logs
OUT="docs/external/${NAME}_codex.md"
codex exec --model "$CODEX_MODEL" ${CODEX_EFFORT:+-c model_reasoning_effort=$CODEX_EFFORT} --sandbox workspace-write --output-last-message "$OUT" \
  "Đọc AGENTS.md trước. Sau đó làm việc sau:

$(cat "$PROMPT_FILE")" < /dev/null > "logs/codex_${NAME}.log" 2>&1
echo "Xong. Kết quả: $OUT  | Log: logs/codex_${NAME}.log"
git diff --stat || true
