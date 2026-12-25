#!/usr/bin/env bash
# Chấm bù cho h = 28 (docs/05_design.md §11): 14B rồi 32B trên Kaggle. Lỗi ở bước nào dừng ở bước đó.
set -euo pipefail
PY=.venv/bin/python; OUT=data/interim/s5
wait_for() { # <slug> <phút tối đa>
  local end=$((SECONDS + $2 * 60)) s last=""
  while ((SECONDS < end)); do
    s="$(NC_SLUG=$1 ./scripts/s4_kaggle.sh status 2>&1 | tail -1 || true)"
    [ "$s" = "$last" ] || { echo "$(date +%H:%M) $s"; last="$s"; }
    case "$s" in *COMPLETE*) return 0 ;; *ERROR* | *CANCEL* | *"Cannot access"*) return 1 ;; esac
    sleep 30
  done
  echo "Error: $1 quá $2 phút"; return 1
}
run() { # <vai> <slug> <mô hình> <phút>
  $PY -m narrativecast.forecast.extra todo "$1"
  NC_BITS=4 NC_SLUG=$2 ./scripts/s4_kaggle.sh push "$OUT/todo_$1.parquet" "$3" 2>&1 | tail -1
  sleep 45 # trạng thái của lượt trước còn hiện một lúc sau khi gửi
  wait_for "$2" "$4"
  NC_SLUG=$2 ./scripts/s4_kaggle.sh pull "$OUT/out_$1"
  local f="${3#*/}"
  $PY -m narrativecast.forecast.extra add "$1" "$OUT/out_$1/${f%@*}.parquet"
}
run judge nc-s5-14b Qwen/Qwen3-14B@40c069824f4251a91eefaf281ebe4c544efd3e18 120
NC_PARTS=1 NC_TOKENS=5000 run second nc-s5-32b Qwen/Qwen3-32B@d47b0d4ae4b48fde975756bf360a63a9cca8d470 180
echo XONG
