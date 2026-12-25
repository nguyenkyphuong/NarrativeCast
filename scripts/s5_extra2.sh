#!/usr/bin/env bash
# Chấm bù cho h = 28 (docs/05_design.md §11): 14B trên Kaggle, 32B trên Colab (hết máy thì Kaggle).
# Chạy lại được: phần đã có điểm không chấm lại. Luôn trả máy khi xong hoặc khi lỗi.
set -euo pipefail
PY=.venv/bin/python; OUT=data/interim/s5; S=nc-s5
M14=Qwen/Qwen3-14B@40c069824f4251a91eefaf281ebe4c544efd3e18
M32=Qwen/Qwen3-32B@d47b0d4ae4b48fde975756bf360a63a9cca8d470
say() { echo "$(date +%H:%M) $*"; }
lim() { perl -e 'alarm shift; exec @ARGV' "$@"; }
mine() { lim 40 colab sessions 2>/dev/null | grep -qw "$S"; }
give_back() { mine || return 0; lim 60 colab stop -s "$S" >/dev/null 2>&1 || true; if mine; then say "CẢNH BÁO: phiên $S chưa tắt"; else say "đã trả máy Colab"; fi; }
trap give_back EXIT
get() { # <phút> <GPU...>: Colab hay hết máy (lỗi 503), nên hỏi lại nhiều vòng
  local end=$((SECONDS + $1 * 60)) g; shift
  while ((SECONDS < end)); do
    for g in "$@"; do
      lim 60 colab new -s $S --gpu "$g" >/dev/null 2>&1 || true
      if mine; then GPU=$g; say "được $g"; return 0; fi
    done
  done
  say "Colab hết máy: $*"; return 1
}
wait_kaggle() { # <slug> <phút>
  local end=$((SECONDS + $2 * 60)) s last=""
  while ((SECONDS < end)); do
    s="$(NC_SLUG=$1 ./scripts/s4_kaggle.sh status 2>&1 | tail -1 || true)"
    [ "$s" = "$last" ] || { say "$s"; last="$s"; }
    case "$s" in *COMPLETE*) return 0 ;; *ERROR* | *CANCEL* | *"Cannot access"*) return 1 ;; esac
    sleep 20
  done
  say "Error: $1 quá $2 phút"; return 1
}
kaggle() { # <vai> <mô hình> <số tiến trình> <token> <phút>
  local slug=nc-s5-$1
  say "gửi $1 lên Kaggle"
  NC_PARTS=$3 NC_TOKENS=$4 NC_BITS=4 NC_SLUG=$slug ./scripts/s4_kaggle.sh push "$OUT/todo_$1.parquet" "$2" 2>&1 | tail -1
  sleep 45; wait_kaggle "$slug" "$5" || return 1
  NC_SLUG=$slug ./scripts/s4_kaggle.sh pull "$OUT/out_$1" || return 1
  local f="${2#*/}"; $PY -m narrativecast.forecast.extra add "$1" "$OUT/out_$1/${f%@*}.parquet"
}
colab32() { # <token>
  say "chấm 32B trên $GPU"
  NC_SESSION=$S NC_BITS=4 NC_TOKENS=$1 ./scripts/s4_colab.sh $OUT/todo_second.parquet $OUT/out_second $M32 || return 1
  $PY -m narrativecast.forecast.extra add second $OUT/out_second/Qwen3-32B.parquet
}
if [ "${1:-all}" = all ]; then
  $PY -m narrativecast.forecast.extra todo judge
  kaggle judge $M14 2 5000 90 || { say "Error: 14B hỏng"; exit 1; }
fi
$PY -m narrativecast.forecast.extra todo second
if get 6 L4 G4 A100 && { t=9000; [ "$GPU" = L4 ] && t=3000; colab32 $t; }; then say XONG; exit 0; fi
give_back
kaggle second $M32 1 4000 180 || { say "Error: 32B hỏng"; exit 1; }
say XONG
