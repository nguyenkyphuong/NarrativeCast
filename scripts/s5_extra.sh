#!/usr/bin/env bash
# Chấm bù cho h = 28 (docs/05_design.md §11). Chạy lại được: phần đã có điểm không chấm lại.
#   s5_extra.sh push14   gửi phần 14B còn thiếu lên Kaggle
#   s5_extra.sh wait14   chờ lượt đó, nhận điểm, lập bảng việc 32B
#   NC_SSH="ssh -p <cổng> root@<địa chỉ>" s5_extra.sh run32   chấm 32B trên máy thuê (GPU từ 24 GB)
# Người dùng tự thuê và tự trả máy.
set -euo pipefail
PY=.venv/bin/python
OUT=data/interim/s5
SLUG=nc-s5-judge
M14=Qwen/Qwen3-14B@40c069824f4251a91eefaf281ebe4c544efd3e18
M32=Qwen/Qwen3-32B@d47b0d4ae4b48fde975756bf360a63a9cca8d470
extra() { $PY -m narrativecast.forecast.extra "$@"; }
say() { echo "$(date +%H:%M) $*"; }

wait_kaggle() { # <phút tối đa>; trả về lỗi ngay khi lượt chạy hỏng
  local end=$((SECONDS + $1 * 60)) s last=""
  while ((SECONDS < end)); do
    s="$(NC_SLUG=$SLUG ./scripts/s4_kaggle.sh status 2>&1 | tail -1 || true)"
    [ "$s" = "$last" ] || { say "$s"; last="$s"; }
    case "$s" in
    *COMPLETE*) return 0 ;;
    *ERROR* | *CANCEL* | *"Cannot access"*) return 1 ;;
    esac
    sleep 20
  done
  say "Error: quá $1 phút"
  return 1
}

case "${1:?push14 | wait14 | run32}" in
push14)
  extra todo judge
  NC_TOKENS=5000 NC_BITS=4 NC_SLUG=$SLUG ./scripts/s4_kaggle.sh push $OUT/todo_judge.parquet $M14
  ;;
wait14)
  wait_kaggle 60 || { say "Error: 14B hỏng; lấy part*.parquet rồi 'extra add judge <tệp> partial'"; exit 1; }
  NC_SLUG=$SLUG ./scripts/s4_kaggle.sh pull $OUT/out_judge
  extra add judge $OUT/out_judge/Qwen3-14B.parquet
  extra todo second
  say "XONG 14B, sẵn sàng cho 32B"
  ;;
run32)
  : "${NC_SSH:?cần NC_SSH của máy thuê}"
  extra todo second
  NC_BITS=4 NC_TOKENS="${NC_TOKENS:-2000}" NC_HF="${NC_HF:-/root/hf}" ./scripts/s4_ssh.sh $OUT/todo_second.parquet $OUT/out_second $M32
  extra add second $OUT/out_second/Qwen3-32B.parquet
  say "XONG 32B, trả máy thuê được rồi"
  ;;
*) echo "Error: lệnh lạ $1"; exit 2 ;;
esac
