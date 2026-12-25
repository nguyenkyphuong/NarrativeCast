#!/usr/bin/env bash
# Một lần thuê GPU: LLM đọc narrative, rồi các phần còn thiếu của bộ gán thứ hai (NC_PARTS, mặc định 2 3). Chạy lại được: phần xong thì bỏ qua.
# Dùng: NC_SSH="ssh -p <cổng> -i <khóa> root@<địa chỉ>" s7_rent.sh   (xong thì người thuê tự hủy máy)
set -uo pipefail
cd "$(dirname "$0")/.."
export NC_BITS=4
P="microsoft/phi-4@187ef0342fff0eb3333be9f00389385e95ef0b61"
R=data/interim/s7_read; D=data/interim/s6/second_opinion; bad=0
[ -s $R/out/phi-4.parquet ] || NC_MODULE=narrativecast.reading.ask ./scripts/s4_ssh.sh $R/todo.parquet $R/out "$P" || bad=1
for k in ${NC_PARTS:-2 3}; do
  [ -s $D/out_$k/phi-4.parquet ] || ./scripts/s4_ssh.sh $D/todo_test_$k.parquet $D/out_$k "$P" || bad=1
done
[ $bad = 0 ] && echo "XONG HẾT: có thể hủy máy thuê" || echo "Error: còn phần chưa xong, chạy lại lệnh này"
exit $bad
