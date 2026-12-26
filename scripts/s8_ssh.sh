#!/usr/bin/env bash
# Chạy việc GPU của S8 trên máy thuê thay cho Kaggle; cùng mã và cùng gói với bản Kaggle.
#   NC_SSH="ssh -p <cổng> root@<địa chỉ>" s8_ssh.sh prep | topic | embed | control | judge <vai>
# topic dùng GPU 0 1; các việc khác dùng NC_GPUS (mặc định "2 3") nên chạy song song với topic được.
# Máy của người lạ: chỉ gửi mã, cấu hình, văn bản công khai đã che và số thứ tự.
set -euo pipefail
PY=.venv/bin/python; D=data/registered; GPUS="${NC_GPUS:-2 3}"; VENV="${NC_VENV:-/venv/main}"
NC_SSH="${NC_SSH:?cần NC_SSH} -o StrictHostKeyChecking=accept-new"; export NC_SSH
R="$NC_SSH -o ConnectTimeout=20 -o ServerAliveInterval=10 -o ServerAliveCountMax=3"
say() { echo "$(date +%H:%M) $*"; }
retry() { for n in 1 2 3 4 5; do "$@" && return 0; sleep $((n * 4)); done; return 1; }
remote() { # <tên việc> <thư mục gói>: chạy job.py tách khỏi kết nối, chờ xong
  local W="nc8/$1" s last=""
  sed -i '' -e "s#/kaggle/#/root/$W/#g" -e "s#/tmp/nc\"#/root/$W/work\"#" "$2/job.py"
  cat > "$2/run.sh" <<J
export PATH="$VENV/bin:\$PATH" HF_HOME=/root/hf USE_HUB_KERNELS=NO
cd /root/$W; mkdir -p input working; mv *.bin input/ 2>/dev/null; rm -rf work
if python -u job.py > job.log 2>&1; then echo ok > status; else echo fail > status; fi
J
  COPYFILE_DISABLE=1 tar czf "$2.tgz" -C "$2" .
  send() { $R "mkdir -p /root/$W && tar xzf - -C /root/$W" < "$2.tgz"; }
  retry send "$1" "$2"
  retry $R "cd /root/$W; [ -f started ] || { touch started; rm -f status; nohup bash run.sh > /dev/null 2>&1 < /dev/null & }"
  while :; do
    sleep 15; s="$($R "cat /root/$W/status 2>/dev/null || echo running; grep -a BƯỚC /root/$W/job.log | tail -n 1" 2>/dev/null)" || continue
    [ "$s" = "$last" ] || { say "$1: $s"; last="$s"; }
    case "$s" in ok*) return 0 ;; fail*) $R "tail -n 25 /root/$W/job.log; rm -f /root/$W/started"; say "Error: $1 hỏng trên máy thuê"; return 1 ;; esac
  done
}
fetch() { # <tên việc> <thư mục ra>
  mkdir -p "$2"; get() { $R "tar cf - -C /root/nc8/$1/working ." | tar xf - -C "$2"; }; retry get "$1" "$2"
}
embed() { # <tên lượt>
  local B="$TMP/$1"; mkdir -p "$B"; ./scripts/s8_embed.sh bundle "$B"
  local g; read -r -a g <<< "$GPUS"
  sed -i '' "s/\"CUDA_VISIBLE_DEVICES\": str(k)/\"CUDA_VISIBLE_DEVICES\": \"${g[*]}\".split()[k % ${#g[@]}]/" "$B/job.py"
  remote "$1" "$B"; fetch "$1" "$TMP/out"; mkdir -p "$D/emb"; tar xf "$TMP/out/emb.tar" -C "$D/emb"
  $PY -m narrativecast.registered.embed check; say "XONG $1"
}
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
case "${1:?prep | topic | embed | control | judge}" in
prep) retry $R "nvidia-smi --query-gpu=index,name,memory.total --format=csv,noheader; df -h /root | tail -1; free -g | sed -n 2p; $VENV/bin/python -c 'import torch; print(torch.__version__, torch.cuda.device_count())'" ;;
topic) mkdir -p "$TMP/b"; ./scripts/s8_topic.sh bundle "$TMP/b"; remote topic "$TMP/b"; fetch topic "$D/topic_out"
  ls "$D/topic_out/model"/*
  $PY -m narrativecast.registered.collect topic $D/topic_out/raw.parquet $D/topic_out/calibration.json; say "XONG topic" ;;
embed | control) embed "$1" ;;
judge)
  case "${2:?vai}" in
  judge) M=Qwen/Qwen3-14B@40c069824f4251a91eefaf281ebe4c544efd3e18 T=5000 ;;
  second) M=Qwen/Qwen3-32B@d47b0d4ae4b48fde975756bf360a63a9cca8d470 T=2000 ;;
  phi4) M=microsoft/phi-4@187ef0342fff0eb3333be9f00389385e95ef0b61 T=5000 ;;
  esac
  $PY -m narrativecast.registered.assign todo "$2"
  NC_GPUS="$GPUS" NC_HF=/root/hf NC_BITS=4 NC_TOKENS="$T" ./scripts/s4_ssh.sh "$D/todo_$2.parquet" "$D/out_$2" "$M"
  N="${M%@*}"; $PY -m narrativecast.registered.assign add "$2" "$D/out_$2/${N##*/}.parquet"; say "XONG $2" ;;
*) echo "Error: lệnh lạ $1"; exit 2 ;;
esac
