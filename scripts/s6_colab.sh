#!/usr/bin/env bash
# Chấm các phần còn lại của bộ gán thứ hai trên một phiên Colab rồi tắt phiên. Dùng: s6_colab.sh "2 3" ["L4 A100 G4"]
# Phiên tên nc-s6-second; chỉ tắt đúng phiên này. Phần đã có kết quả thì bỏ qua.
set -uo pipefail
cd "$(dirname "$0")/.."
D=data/interim/s6/second_opinion; S=nc-s6-second
P="microsoft/phi-4@187ef0342fff0eb3333be9f00389385e95ef0b61"
got=""
for try in $(seq 10); do
  for g in ${2:-L4 A100 G4}; do
    if perl -e 'alarm 180; exec @ARGV' colab new -s "$S" --gpu "$g"; then got=$g; break 2; fi
  done
  echo "$(date +%H:%M) chưa có GPU, thử lại sau 60 giây"; sleep 60
done
[ -n "$got" ] || { echo "Error: Colab không cấp GPU nào"; exit 1; }
trap 'colab stop -s "$S" || echo "CẢNH BÁO: chưa tắt được $S"; colab sessions' EXIT
echo "$(date +%H:%M) được $got"; bad=0
for k in $1; do
  [ -s "$D/out_$k/phi-4.parquet" ] && continue
  NC_SESSION=$S NC_BITS=4 bash scripts/s4_colab.sh "$D/todo_test_$k.parquet" "$D/out_$k" "$P" || { echo "Error: phần $k hỏng"; bad=1; }
  echo "$(date +%H:%M) hết phần $k"
done
exit $bad
