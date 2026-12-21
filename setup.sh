#!/usr/bin/env bash
# Chạy MỘT LẦN trong thư mục dự án:  bash setup.sh /đường/dẫn/DE_TAI.txt
set -euo pipefail
cd "$(dirname "$0")"
[ -n "${1:-}" ] && cp "$1" ./DE_TAI.txt
[ -f DE_TAI.txt ] || echo "⚠️  Chưa có DE_TAI.txt — hãy chép vào thư mục này."
chmod +x scripts/*.sh
ln -sf CLAUDE.md AGENTS.md          # Codex và Antigravity đọc AGENTS.md, Claude đọc CLAUDE.md → cùng một luật
ln -sf CLAUDE.md GEMINI.md
mkdir -p data/raw data/interim data/processed logs reports/figures reports/tables prompts/outbox docs/external
[ -d .git ] || git init -q
git add -A && git commit -qm "chore: project kit" || true
echo "Kiểm tra công cụ:"
for c in claude codex agy uv git node; do
  if command -v $c >/dev/null; then echo "  ✓ $c"; else echo "  ✗ $c (chưa cài — xem HUONG_DAN.md)"; fi
done
