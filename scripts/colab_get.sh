#!/usr/bin/env bash
# Xin nhiều loại GPU của Colab cùng lúc và giữ phiên. Dùng: colab_get.sh "A100 G4 L4" [số phút chờ]
# Mỗi loại một phiên tên nc-<loại>. Loại nào được cấp thì ghi vào logs/colab_<loại>.ok. KHÔNG tự tắt phiên:
# xong việc phải `colab stop -s nc-<loại>`, vì phiên để không vẫn trừ đơn vị tính toán.
set -uo pipefail
mkdir -p logs; END=$(( $(date +%s) + ${2:-30} * 60 ))
one() {
  s="nc-$(printf '%s' "$1" | tr 'A-Z' 'a-z')"; rm -f "logs/colab_$1.ok"
  while [ "$(date +%s)" -lt "$2" ]; do
    if colab new -s "$s" --gpu "$1" > "logs/colab_$1.log" 2>&1; then echo "$s" > "logs/colab_$1.ok"; echo "ĐƯỢC $1: $s"; return; fi
    sleep 20
  done
  echo "HẾT GIỜ $1"
}
for g in $1; do one "$g" "$END" & done
wait
