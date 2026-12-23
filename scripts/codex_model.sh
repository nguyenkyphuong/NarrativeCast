# Model GPT dùng cho mọi lệnh Codex của dự án; được `source` từ các script gọi codex.
# Người dùng CẤM GPT-6.3 Astra (23/12/2026). Đổi model khác: CODEX_MODEL=gpt-6.2-sol ./scripts/...
export CODEX_MODEL="${CODEX_MODEL:-gpt-6.2-astra}"
case "$(printf '%s' "$CODEX_MODEL" | tr 'A-Z' 'a-z')" in
  *6.3*astra*|*astra*6.3*) echo "Không được dùng $CODEX_MODEL (người dùng cấm GPT-6.3 Astra)." >&2; exit 2 ;;
esac
# Mức suy luận: để trống là mặc định của CLI (log ghi "none", rất nhanh). Đặt CODEX_EFFORT=medium|high khi cần kỹ hơn.
export CODEX_EFFORT="${CODEX_EFFORT:-}"
