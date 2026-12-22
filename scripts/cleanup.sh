#!/usr/bin/env bash
# Dọn những thứ dự án này để lại: phiên Colab quên tắt, file tạm, checkpoint đã kiểm tra xong, log cũ.
#
#   ./scripts/cleanup.sh            chỉ liệt kê kèm dung lượng, không xóa gì
#   ./scripts/cleanup.sh --apply    tắt phiên và xóa đúng những mục được liệt kê
#
# Checkpoint chỉ bị xóa khi người chạy đã kiểm tra kết quả và tạo file `checkpoints.verified` nằm cạnh
# thư mục `checkpoints/`. Mọi mục đều phải nằm trong dự án, được git bỏ qua và không chứa file đã commit.
# Không bao giờ đụng: data/raw, data/processed, data/audit, reports/, docs/, .venv, cache Hugging Face.
set -euo pipefail
cd "$(dirname "$0")/.."
ROOT="$(pwd -P)"
APPLY=0
case "${1:-}" in
  "") ;;
  --apply) APPLY=1 ;;
  *) sed -n '2,9p' "$0"; exit 2 ;;
esac
STATUS=0; TOTAL_KB=0; COUNT=0

alive() { [ -f "$1/pid" ] && kill -0 "$(cat "$1/pid")" 2>/dev/null; }

# --- Colab: chỉ phiên có tên bắt đầu bằng narrativecast- ---
echo "== Phiên Colab"
if SESSIONS="$(colab sessions 2>&1)"; then
  FOUND=0
  while IFS= read -r line; do
    [[ "$line" =~ ^\[([^]]+)\]\ .*Hardware: ]] || continue
    name="${BASH_REMATCH[1]}"
    if [[ "$name" != narrativecast-* ]]; then
      echo "  giữ   $line   (không phải của dự án)"
    elif alive "data/tmp/colab/$name"; then
      echo "  giữ   $name   (run_colab.sh đang chạy)"
    else
      FOUND=1
      if [ "$APPLY" = 1 ]; then
        if colab stop -s "$name" >/dev/null 2>&1; then echo "  đã tắt  $name"; else echo "  LỖI khi tắt $name"; STATUS=1; fi
      else
        echo "  sẽ tắt  $name"
      fi
    fi
  done <<< "$SESSIONS"
  [ "$FOUND" = 1 ] || echo "  (không có phiên nào của dự án cần tắt)"
else
  echo "  KHÔNG kiểm tra được phiên Colab: $(tail -n 1 <<< "$SESSIONS")"; STATUS=1
fi

# --- Trên máy ---
item() {  # item LOẠI ĐƯỜNG_DẪN
  local kind="$1" path="${2#./}" parent kb
  [ -e "$path" ] && [ ! -L "$path" ] || return 0
  parent="$(cd "$(dirname "$path")" && pwd -P)"
  case "$parent/" in "$ROOT/"*) ;; *) echo "  giữ   $path   (nằm ngoài dự án)"; return 0 ;; esac
  if [ -n "$(git ls-files -- "$path" | head -n 1)" ] || ! git check-ignore -q -- "$path"; then
    echo "  giữ   $path   (git đang theo dõi hoặc chưa commit)"; return 0
  fi
  kb="$(du -sk "$path" | cut -f1)"
  if [ "$APPLY" = 1 ]; then
    rm -rf -- "${ROOT:?}/$path" || { echo "  LỖI khi xóa $path"; STATUS=1; return 0; }
  fi
  TOTAL_KB=$((TOTAL_KB + kb)); COUNT=$((COUNT + 1))
  printf '  %-7s %8s KB  %-22s %s\n' "$([ "$APPLY" = 1 ] && echo "đã xóa" || echo "sẽ xóa")" "$kb" "$kind" "$path"
}

echo "== Trên máy"
while IFS= read -r p; do item "cache Python" "$p"; done \
  < <(find . \( -path ./.venv -o -path ./.git \) -prune -o -type d \( -name __pycache__ -o -name .ipynb_checkpoints \) -print -prune)
while IFS= read -r p; do item "file tạm" "$p"; done \
  < <(find . \( -path ./.venv -o -path ./.git -o -path ./data/tmp \) -prune -o -type f -name .DS_Store -print)
if [ -d data ]; then   # .tmp mới hơn 1 giờ có thể đang được ghi
  while IFS= read -r p; do item "file tạm" "$p"; done \
    < <(find data logs -path data/tmp -prune -o -type f -name '*.tmp' -mmin +60 -print)
fi
for d in data/tmp/colab/*/; do
  [ -d "$d" ] || continue
  if alive "${d%/}"; then echo "  giữ   ${d%/}   (đang chạy)"; else item "gói upload tạm" "${d%/}"; fi
done
UNVERIFIED=()
if [ -d data/interim ]; then
  while IFS= read -r p; do
    if [ -f "$p.verified" ]; then item "checkpoint đã kiểm tra" "$p"; else UNVERIFIED+=("$p"); fi
  done < <(find data/interim -type d -name checkpoints -print -prune)
fi
if [ -d logs ]; then
  while IFS= read -r p; do item "log cũ hơn 7 ngày" "$p"; done < <(find logs -type f -mtime +7 ! -name '*.tmp')
fi
[ "$COUNT" -gt 0 ] || echo "  (không có gì để xóa)"

# --- Không chắc: chỉ báo, không bao giờ tự xóa ---
echo "== Không chắc, giữ lại (người dùng quyết định)"
# Người dùng đã quyết định giữ (2026-12-22), không hỏi lại.
KEEP=" s2_ctx_dev.parquet s2_holdout.csv topic_model_m0 topic_scores_m0 "
UNSURE=0
for p in ${UNVERIFIED[@]+"${UNVERIFIED[@]}"}; do
  UNSURE=1; echo "  $(du -sh "$p" | cut -f1 | tr -d ' ')  $p   (checkpoint chưa có dấu .verified)"
done
for p in data/interim/*; do
  [ -e "$p" ] || continue
  [[ "$KEEP" != *" $(basename "$p") "* ]] || continue
  if ! grep -rqF --include='*.py' --include='*.yaml' --include='*.sh' --include=Makefile -- "$(basename "$p")" src configs scripts Makefile; then
    UNSURE=1; echo "  $(du -sh "$p" | cut -f1 | tr -d ' ')  $p   (không code nào nhắc tới)"
  fi
done
[ "$UNSURE" = 1 ] || echo "  (không có)"

echo "== $([ "$APPLY" = 1 ] && echo "Đã xóa" || echo "Sẽ xóa") $COUNT mục, $((TOTAL_KB / 1024)) MB"
exit "$STATUS"
