#!/usr/bin/env bash
# Chấm bù cho h = 28 (docs/05_design.md §11): phần còn thiếu của 14B rồi 32B, trong một phiên Colab.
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
get() { for g in "$@"; do say "xin $g"; lim 90 colab new -s $S --gpu "$g" >/dev/null 2>&1 || true; if mine; then GPU=$g; say "được $g"; return 0; fi; done; return 1; }
score() { # <vai> <mô hình> <token mỗi lô>
  say "chấm $1"; NC_SESSION=$S NC_BITS=4 NC_TOKENS=$3 ./scripts/s4_colab.sh "$OUT/todo_$1.parquet" "$OUT/out_$1" "$2" || return 1
  local f="${2#*/}"; $PY -m narrativecast.forecast.extra add "$1" "$OUT/out_$1/${f%@*}.parquet"
}
get L4 L4 G4 A100 H100 || { say "Error: Colab hết GPU"; exit 1; }
if [ "${1:-all}" = all ]; then
  $PY -m narrativecast.forecast.extra todo judge
  score judge $M14 7000
fi
$PY -m narrativecast.forecast.extra todo second
tokens=9000; [ "$GPU" = L4 ] && tokens=3000
if ! score second $M32 $tokens; then
  say "32B hỏng trên $GPU, thử GPU lớn hơn"; give_back
  get G4 A100 H100 || { say "Error: Colab hết GPU lớn"; exit 1; }
  score second $M32 6000
fi
say XONG
