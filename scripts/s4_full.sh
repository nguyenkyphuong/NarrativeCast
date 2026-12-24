#!/usr/bin/env bash
# Kho đầy đủ tới hết dữ liệu, chạy MỘT lần sau khi khóa cấu hình (docs/04_design.md §9).
# Dùng: NC_SSH="ssh …" s4_full.sh <origin cuối, ví dụ 2026-12-14>. Chỉ in số lượng, không in nội dung bài.
set -euo pipefail
A="--last $1 --after-dev"; B="uv run --locked python -W ignore -m narrativecast.narratives.build"
export NC_TOKENS="${NC_TOKENS:-16000}"
until_done() { # <vai> <bước> …: sinh bảng việc, chấm, lặp tới khi không còn cặp nào
  local role="$1" n o; shift
  for n in 1 2 3 4; do
    o="$($B "$@" $A --role "$role")"; date; echo "$role: $o"
    case "$o" in *"cần chấm 0 bài"*) return 0 ;; esac
    ./scripts/s4_gpu.sh "$role"
  done; return 1
}
write() { local o; o="$($B groups $A --role "$1")"; echo "$1: $o"; case "$o" in *": 0") ;; *) NC_ROLE="$1" ./scripts/s4_gpu.sh claims ;; esac; }
$B stores $A
write writer; until_done writer support
write judge; until_done judge support
until_done judge pairs; until_done second pairs
echo "XONG KHO ĐẦY ĐỦ"; date
