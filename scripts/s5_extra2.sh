#!/usr/bin/env bash
# Chấm bù cho h = 28 (docs/05_design.md §11): 14B trên Kaggle, 32B trên máy thuê.
# Chạy lại được: phần đã có điểm không chấm lại. Người dùng tự thuê và trả máy.
set -euo pipefail
PY=.venv/bin/python; OUT=data/interim/s5
M32=Qwen/Qwen3-32B@d47b0d4ae4b48fde975756bf360a63a9cca8d470
say() { echo "$(date +%H:%M) $*"; }
wait_finish14() {
  local d=$OUT/out_judge
  wait_kaggle nc-s5-judge 60 || say "14B báo lỗi, lấy phần đã xong"
  mkdir -p $d/raw; uvx kaggle kernels output "$(uvx kaggle config view | sed -n 's/^- username: //p')/nc-s5-judge" -p $d/raw -o >/dev/null
  if [ -f $d/raw/Qwen3-14B.parquet ]; then $PY -m narrativecast.forecast.extra add judge $d/raw/Qwen3-14B.parquet
  else say "Error: 14B chưa đủ, xem $d/raw"; return 1; fi
}
case "${1:?14 (chờ lượt Kaggle đang chạy) | 32 (cần NC_SSH của máy thuê)}" in
14) finish14; $PY -m narrativecast.forecast.extra todo second; say "XONG 14B, sẵn sàng cho 32B" ;;
32)
  : "${NC_SSH:?cần NC_SSH}"
  NC_BITS=4 NC_TOKENS=6000 NC_HF="${NC_HF:-/root/hf}" ./scripts/s4_ssh.sh $OUT/todo_second.parquet $OUT/out_second $M32
  $PY -m narrativecast.forecast.extra add second $OUT/out_second/Qwen3-32B.parquet
  $PY -m narrativecast.forecast.extra todo second # chỉ còn cặp đối chứng là đủ
  say "XONG 32B, trả máy thuê được rồi" ;;
esac
