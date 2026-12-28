#!/usr/bin/env bash
# Nối các lượt GPU của việc chấm dự báo đăng ký trước. Chạy lại được từ bước bất kỳ.
#   s8_chain.sh assign [embed|judge|second|control|phi4]   nhúng → 14B → 32B → đối chứng nhúng → phi-4, trên mọi ứng viên
#   s8_chain.sh fast                               như assign, phi-4 chạy song song với 14B → 32B (dùng ngày 28/12)
#   s8_chain.sh topic                              chờ bộ lọc chủ đề rồi lập data/registered/topic.parquet
set -euo pipefail
PY=.venv/bin/python; D=data/registered
M14=Qwen/Qwen3-14B@40c069824f4251a91eefaf281ebe4c544efd3e18
M32=Qwen/Qwen3-32B@d47b0d4ae4b48fde975756bf360a63a9cca8d470
PHI=microsoft/phi-4@187ef0342fff0eb3333be9f00389385e95ef0b61
say() { echo "$(date +%H:%M) $*"; }
wait_for() { # <số phút> <lệnh xem trạng thái...>
  local end=$((SECONDS + $1 * 60)) s last=""; shift
  while ((SECONDS < end)); do
    s="$("$@" 2>&1 | tail -1 || true)"
    [ "$s" = "$last" ] || { say "$s"; last="$s"; }
    case "$s" in *COMPLETE*) return 0 ;; *ERROR* | *CANCEL*) say "Error: lượt chạy hỏng"; return 1 ;; esac
    sleep 30
  done
  say "Error: quá giờ"; return 1
}
judge() { # <vai> <mô hình> <token> <số phần>
  $PY -m narrativecast.registered.assign todo "$1"
  NC_SLUG="nc-s8-$1" NC_BITS=4 NC_TOKENS="$3" NC_PARTS="$4" ./scripts/s4_kaggle.sh push "$D/todo_$1.parquet" "$2" 2>&1 | tr '\r' '\n' | tail -1
  sleep 20
  wait_for 240 env NC_SLUG="nc-s8-$1" ./scripts/s4_kaggle.sh status
  NC_SLUG="nc-s8-$1" ./scripts/s4_kaggle.sh pull "$D/out_$1"
  local name="${2%@*}"; $PY -m narrativecast.registered.assign add "$1" "$D/out_$1/${name##*/}.parquet"
  say "XONG $1"
}
embedded() {
  wait_for 240 ./scripts/s8_embed.sh status
  ./scripts/s8_embed.sh pull > /dev/null
  $PY -m narrativecast.registered.embed check
}
main() { # trong hàm để bash đọc hết tệp trước khi chạy: sửa tệp giữa chừng không làm hỏng lượt đang chạy
  case "${1:?assign | fast | topic}" in
  topic)
    wait_for 480 ./scripts/s8_topic.sh status
    ./scripts/s8_topic.sh pull > /dev/null
    $PY -m narrativecast.registered.collect topic $D/topic_out/raw.parquet $D/topic_out/calibration.json
    say "XONG topic" ;;
  fast)
    embedded; say "XONG embed"; local p j bad=0
    (judge phi4 "$PHI" 5000 2) > logs/s8_fast_phi4.log 2>&1 & p=$!
    (judge judge "$M14" 5000 2; judge second "$M32" 2000 1) > logs/s8_fast_judge.log 2>&1 & j=$!
    wait $p || { echo "Error phi4, xem logs/s8_fast_phi4.log"; bad=1; }
    wait $j || { echo "Error judge, xem logs/s8_fast_judge.log"; bad=1; }
    return $bad ;;
  assign)
    local at="${2:-embed}"
    case "$at" in embed) embedded; say "XONG embed" ;; esac
    case "$at" in embed | judge) judge judge "$M14" 5000 2 ;; esac
    case "$at" in embed | judge | second) judge second "$M32" 2000 1 ;; esac
    case "$at" in embed | judge | second | control) # chỉ còn 300 bài đối chứng chưa nhúng ở đây
      ./scripts/s8_embed.sh push 2>&1 | tail -1; sleep 20; embedded; say "XONG control" ;; esac
    judge phi4 "$PHI" 5000 2 ;;
  *) echo "Error: lệnh lạ $1"; exit 2 ;;
  esac
}
main "$@"; exit
