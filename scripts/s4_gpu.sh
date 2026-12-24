#!/usr/bin/env bash
# Gửi bảng việc hiện tại của narratives/build.py lên GPU rồi nhập kết quả vào cache.
# Dùng: NC_SESSION=<phiên Colab> s4_gpu.sh claims|pairs   (không có NC_SESSION: tự xin và tự tắt phiên)
set -euo pipefail
B="uv run --locked python -W ignore -m narrativecast.narratives.build"; D=data/interim/s4
M="$(uv run --locked python -c "from narrativecast.config import load_config as c; v = c()['narratives']['verifier']; print(v['repo'] + '@' + v['revision'])")"
rm -rf "$D/out_$1"
./scripts/s4_colab.sh "$D/todo_$1.parquet" "$D/out_$1" "$M" > "logs/s4_gpu_$1.log" 2>&1 || { grep -v '│' "logs/s4_gpu_$1.log" | tail -n 5; exit 1; }
grep -h 'giây' "logs/s4_gpu_$1.log" | sort -u | tail -n 1 || true  # bước đặt câu không in tốc độ
case "$1" in claims) $B add-claims "$D"/out_claims/*.parquet ;; pairs) $B add-scores "$D"/out_pairs/*.parquet ;; esac
