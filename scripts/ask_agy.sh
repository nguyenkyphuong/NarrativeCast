#!/usr/bin/env bash
# Giao việc cho Antigravity CLI (dùng quota Google AI Pro). Cách dùng:
#   ./scripts/ask_agy.sh prompts/outbox/s2_datasets.md [ten_output]
# Chọn model: export AGY_MODEL="<tên trong 'agy models'>"  (ví dụ model Gemini Carbon/Neon)
set -euo pipefail
PROMPT_FILE="$1"; NAME="${2:-$(basename "$PROMPT_FILE" .md)}"
mkdir -p docs/external logs
OUT="docs/external/${NAME}_agy.md"
MODEL_FLAG=(); [ -n "${AGY_MODEL:-}" ] && MODEL_FLAG=(--model "$AGY_MODEL")
agy ${MODEL_FLAG[@]+"${MODEL_FLAG[@]}"} -p "Đọc AGENTS.md trước. Sau đó làm việc sau và trả lời bằng Markdown:

$(cat "$PROMPT_FILE")" > "$OUT" 2> "logs/agy_${NAME}.log"
echo "Xong. Kết quả: $OUT"
