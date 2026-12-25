#!/usr/bin/env bash
# Đọc mở qua đêm: thử lại mỗi 10 phút tới khi đủ lô hoặc hết giờ. Dùng: s7_overnight.sh <người đọc> <luồng> <giờ dừng, epoch>
set -uo pipefail
export OMP_NUM_THREADS=1
R="$1"; J="$2"; END="$3"
name() { uv run python -c "import sys; sys.path.insert(0,'scripts'); import re, s7_arbiter as a; print(re.sub(r'[^a-z0-9]+','-',a.READERS['$R'][1]))"; }
N="$(name)"
for S in test val; do
  D="data/interim/s7/arbiter_$S"; ALL=$(ls "$D" | grep -c '^batch_')
  while [ "$(date +%s)" -lt "$END" ] && [ "$(ls "$D" | grep -c "^${N}__")" -lt "$ALL" ]; do
    uv run python scripts/s7_arbiter.py ask $S "$R" "$J" 2>&1 | tail -1 | cut -c1-260
    date +%H:%M; [ "$(ls "$D" | grep -c "^${N}__")" -lt "$ALL" ] && sleep 600
  done
done
echo xong
