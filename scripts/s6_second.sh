#!/usr/bin/env bash
# Chấm nốt bộ gán thứ hai (phi-4) trên Kaggle rồi chấm lại H1. Chạy lại được: phần đã kéo về thì bỏ qua.
# Tối đa 2 phần chạy cùng lúc. Dùng: s6_second.sh [số giờ chờ tối đa, mặc định 20]
set -uo pipefail
D=data/interim/s6/second_opinion
P="microsoft/phi-4@187ef0342fff0eb3333be9f00389385e95ef0b61"
END=$((SECONDS + ${1:-20} * 3600))
say() { echo "$(date '+%d/%m %H:%M') $*"; }
job() { local k=$1; shift; NC_BITS=4 NC_SLUG=nc-s6-second-$k perl -e 'alarm 900; exec @ARGV' bash scripts/s4_kaggle.sh "$@" 2>&1; }
tries=(0 0 0 0)
while ((SECONDS < END)); do
  busy=0; left=0
  for k in 0 1 2 3; do
    [ -s "$D/out_$k/phi-4.parquet" ] && continue
    left=$((left + 1)); s="$(job "$k" status | tail -1)"
    case "$s" in
    *RUNNING* | *QUEUED*) busy=$((busy + 1)) ;;
    *COMPLETE*) job "$k" pull "$D/out_$k" | tail -1; [ -s "$D/out_$k/phi-4.parquet" ] && { say "nhận phần $k"; left=$((left - 1)); } ;;
    *ERROR* | *CANCEL* | *"Cannot access"* | *"not found"* | *403* | *404*)
      if ((busy < 2 && tries[k] < 4)); then
        tries[k]=$((tries[k] + 1)); say "gửi phần $k, lần ${tries[k]}: $(job "$k" push "$D/todo_test_$k.parquet" "$P" | tail -1)"; busy=$((busy + 1))
      fi ;;
    *) say "phần $k: ${s:0:120}" ;;
    esac
  done
  ((left == 0)) && break
  sleep 300
done
((left == 0)) || { say "Error: hết giờ, còn $left phần; chạy lại script này"; exit 1; }
.venv/bin/python -m narrativecast.forecast.second_opinion add test phi4 $D/out_{0,1,2,3}/phi-4.parquet || exit 1
.venv/bin/python -m narrativecast.forecast.verdict second || exit 1
say XONG
