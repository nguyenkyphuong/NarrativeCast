#!/usr/bin/env bash
# Chạy S5 cho một giai đoạn: s5_forecast.sh train | val   (val chỉ sau khi khóa định nghĩa)
set -euo pipefail
STAGE="${1:?train|val}"; PY=.venv/bin/python; mkdir -p logs
R="$PY -m narrativecast.forecast.run"
$PY -m narrativecast.forecast.panel "$STAGE"
$R data "$STAGE"
pids=()
for s in plain learn tabpfn chronos; do $R $s "$STAGE" > "logs/s5_${s}_$STAGE.log" 2>&1 & pids+=($!); done
for p in "${pids[@]}"; do wait "$p" || { echo "Error: một bước hỏng, xem logs/s5_*_$STAGE.log"; exit 1; }; done
$PY -m narrativecast.forecast.report scores "$STAGE" > "logs/s5_report_$STAGE.log"
echo "XONG $STAGE"
