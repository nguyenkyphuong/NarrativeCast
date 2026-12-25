#!/usr/bin/env bash
# Chấm bù cho h = 28: lấy điểm 14B từ Kaggle (đã gửi bằng s5_extra.sh), rồi chấm 32B trên Colab.
# Colab hết GPU thì quay về Kaggle (hai T4). Lỗi ở bước nào dừng ở bước đó; luôn trả máy Colab.
set -euo pipefail
PY=.venv/bin/python; OUT=data/interim/s5; S=nc-s5
M32=Qwen/Qwen3-32B@d47b0d4ae4b48fde975756bf360a63a9cca8d470
say() { echo "$(date +%H:%M) $*"; }
lim() { perl -e 'alarm shift; exec @ARGV' "$@"; }
mine() { lim 40 colab sessions 2>/dev/null | grep -qw "$S"; }
trap 'if mine; then lim 60 colab stop -s "$S" >/dev/null 2>&1 || true; mine && say "CẢNH BÁO: phiên $S chưa tắt" || say "đã trả máy Colab"; fi' EXIT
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
wait_kaggle nc-s5-14b 90
NC_SLUG=nc-s5-14b ./scripts/s4_kaggle.sh pull $OUT/out_judge
$PY -m narrativecast.forecast.extra add judge $OUT/out_judge/Qwen3-14B.parquet
$PY -m narrativecast.forecast.extra todo second
done32=""
for g in L4 L4 G4 A100 H100; do # GPU nhỏ nhất đủ dùng trước; tràn bộ nhớ thì trả máy, thử loại lớn hơn
  say "xin $g"; lim 90 colab new -s $S --gpu $g >/dev/null 2>&1 || true
  mine || continue
  tokens=9000; [ "$g" = L4 ] && tokens=3000
  say "được $g, chấm 32B"
  if NC_SESSION=$S NC_BITS=4 NC_TOKENS=$tokens ./scripts/s4_colab.sh $OUT/todo_second.parquet $OUT/out_second "$M32"; then done32=1; break; fi
  say "hỏng trên $g, trả máy"; lim 60 colab stop -s $S >/dev/null 2>&1 || true
done
if [ -z "${done32:-}" ]; then
  say "32B trên Kaggle"
  NC_PARTS=1 NC_TOKENS=5000 NC_BITS=4 NC_SLUG=nc-s5-32b ./scripts/s4_kaggle.sh push $OUT/todo_second.parquet "$M32" 2>&1 | tail -1
  sleep 45; wait_kaggle nc-s5-32b 180
  NC_SLUG=nc-s5-32b ./scripts/s4_kaggle.sh pull $OUT/out_second
fi
$PY -m narrativecast.forecast.extra add second $OUT/out_second/Qwen3-32B.parquet
say XONG
