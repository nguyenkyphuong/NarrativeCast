#!/usr/bin/env bash
# Gửi bảng việc hiện tại của narratives/build.py lên GPU rồi nhập kết quả vào cache.
# Dùng: NC_SESSION=<phiên Colab> s4_gpu.sh claims|writer|judge|second   (không có NC_SESSION: tự xin, tự tắt phiên)
#   claims: viết câu ứng viên; writer: chấm để chọn câu; judge: chấm bài cần gán; second: 32B chấm lại bài judge cho qua (cần NC_TOKENS nhỏ)
set -euo pipefail
B="uv run --locked python -W ignore -m narrativecast.narratives.build"; D=data/interim/s4
get() { uv run --locked python -c "from narrativecast.config import load_config as c; print(c()['narratives']['verifier']['$1'])"; }
R="${NC_ROLE:-judge}"; [ "$1" = claims ] || R="$1"
if [ "$R" != writer ]; then M="$(get "$R")"; NC_BITS="$(get judge_bits)"; export NC_BITS; [ "$R" = judge ] || export NC_TOKENS=2500; else M="$(get writer)"; fi
rm -rf "$D/out_$1"
RUN=s4_colab.sh; [ -z "${NC_SSH:-}" ] || RUN=s4_ssh.sh  # NC_SSH: máy thuê qua SSH
"./scripts/$RUN" "$D/todo_$1.parquet" "$D/out_$1" "$M" > "logs/s4_gpu_$1.log" 2>&1 || { grep -v '│' "logs/s4_gpu_$1.log" | tail -n 5; exit 1; }
grep -h 'cặp/giây' "logs/s4_gpu_$1.log" | sort -u | tail -n 1 || true  # bước đặt câu không in tốc độ
case "$1" in claims) $B add-claims "$D"/out_claims/*.parquet --role "$R" ;; *) $B add-scores "$D/out_$1"/*.parquet --role "$1" ;; esac
