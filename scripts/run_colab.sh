#!/usr/bin/env bash
# Chạy MỘT lệnh Python của dự án trên GPU Colab rồi tải kết quả về. Luôn tắt phiên khi xong, kể cả khi lỗi.
#
#   ./scripts/run_colab.sh -n TÊN -i ĐẦU_VÀO [-i ...] -o ĐẦU_RA [-o ...] [-g T4|L4|A100] [-m PHÚT] -- LỆNH...
#   ./scripts/run_colab.sh -n gpu-check -i data/interim/gpu_check/input -o data/interim/gpu_check/output \
#       -- python -m narrativecast.gpu_check run
#
# -g  loại GPU, mặc định T4; chỉ lên L4/A100 khi thiếu VRAM hoặc quá chậm.
# -m  giới hạn thời gian chạy (phút), mặc định 240, để không cháy compute unit.
# Đường dẫn -i/-o tính từ gốc repo và phải nằm trong data/interim hoặc data/processed.
#
# Chạy tiếp khi bị ngắt: cứ 5 phút (NC_SYNC_SECONDS) kết quả mới trong -o được tải về; chạy lại đúng lệnh cũ
# thì phần đã có trong -o được đưa lên lại. Bước chạy phải bỏ qua phần đã xong và ghi file .tmp rồi đổi tên
# (mẫu: src/narrativecast/gpu_check.py). Không có Colab thì chạy thẳng: uv run --locked LỆNH...
set -euo pipefail
cd "$(dirname "$0")/.."
exec 3>&2   # thông báo luôn ra màn hình, kể cả khi bị ngắt lúc stderr đang chuyển vào log
ROOT="$PWD"

die() { echo "[run_colab] $*" >&2; exit 2; }

JOB=""; GPU=T4; MAX_MINUTES=240; INPUTS=(); OUTPUTS=()
while getopts "n:i:o:g:m:h" opt; do
  case "$opt" in
    n) JOB="$OPTARG" ;;
    i) INPUTS+=("${OPTARG%/}") ;;
    o) OUTPUTS+=("${OPTARG%/}") ;;
    g) GPU="$OPTARG" ;;
    m) MAX_MINUTES="$OPTARG" ;;
    *) sed -n '2,16p' "$0"; exit 2 ;;
  esac
done
shift $((OPTIND - 1))
[[ "$JOB" =~ ^[a-z0-9-]{1,30}$ ]] || die "-n cần tên gồm chữ thường, số, gạch ngang"
# colab tự đổi tên GPU lạ thành A100, nên phải chặn ở đây.
[[ "$GPU" =~ ^(T4|L4|A100)$ ]] || die "-g chỉ nhận T4, L4, A100"
[[ "$MAX_MINUTES" =~ ^[0-9]+$ ]] || die "-m cần số phút"
[ ${#INPUTS[@]} -gt 0 ] && [ ${#OUTPUTS[@]} -gt 0 ] && [ $# -gt 0 ] || die "thiếu -i, -o hoặc lệnh (xem -h)"
for p in "${INPUTS[@]}" "${OUTPUTS[@]}"; do
  case "$p" in
    *..*) die "đường dẫn không được chứa '..': $p" ;;
    data/interim/?*|data/processed/?*) ;;
    *) die "chỉ nhận đường dẫn trong data/interim/ hoặc data/processed/: $p" ;;
  esac
done
for p in "${INPUTS[@]}"; do [ -e "$p" ] || die "không có đầu vào: $p"; done

STAMP="$(date +%Y%m%d-%H%M%S)"
SESSION="narrativecast-$JOB-$STAMP"      # scripts/cleanup.sh nhận ra phiên của dự án nhờ tiền tố này
LOG="logs/colab_${JOB}_$STAMP.log"
TMP="data/tmp/colab/$SESSION"
mkdir -p logs "$TMP"
echo $$ > "$TMP/pid"                      # cleanup.sh không đụng vào lần chạy còn sống
say() { echo "[run_colab $(date +%H:%M:%S)] $*" | tee -a "$LOG" >&3; }

STARTED=0
finish() {
  local code=$? left i
  trap '' INT TERM HUP
  set +e
  if [ "$STARTED" = 1 ]; then
    for i in 1 2 3; do
      colab stop -s "$SESSION" >> "$LOG" 2>&1
      if left="$(colab sessions 2>>"$LOG")" && ! grep -qF "[$SESSION]" <<< "$left"; then
        say "đã tắt phiên $SESSION"; left=""; break
      fi
      sleep 5
    done
    if [ -n "$left" ]; then
      say "CẢNH BÁO: chưa xác nhận được phiên đã tắt. Chạy: colab stop -s $SESSION"
      [ "$code" = 0 ] && code=1
    fi
  fi
  rm -rf "${ROOT:?}/$TMP"
  say "kết thúc, mã thoát $code, log: $LOG"
  exit "$code"
}
trap finish EXIT
trap 'exit 130' INT
trap 'exit 143' TERM HUP

# --- Gói upload: code + đầu vào + phần kết quả đã có (để chạy tiếp) ---
LIST="$TMP/files"
git ls-files -co --exclude-standard -- src configs pyproject.toml uv.lock README.md > "$LIST"
for p in "${INPUTS[@]}" "${OUTPUTS[@]}"; do
  [ -e "$p" ] && find "$p" -type f ! -name '*.tmp' ! -name .DS_Store >> "$LIST"
done
if grep -iE '(^|/)(\.env[^/]*|\.author_key|\.netrc|id_(rsa|ed25519|ecdsa)[^/]*|token(\.txt)?|[^/]*(secret|credential)[^/]*|[^/]*(\.pem|\.key|_key))$' "$LIST" >&2; then
  die "các file trên trông như khóa bí mật, không upload"
fi
# Dữ liệu người dùng: chỉ đưa lên cột cần cho phép tính, không có cột tác giả dù đã băm.
uv run --locked python - "$LIST" <<'PY' || die "hãy tạo file đầu vào chỉ gồm cột cần thiết"
import sys
from pathlib import Path

import polars as pl

bad = [
    f"{p}: {sorted(cols)}"
    for p in Path(sys.argv[1]).read_text().splitlines()
    if p.endswith(".parquet")
    and (cols := {"by", "author", "email", "url"} & set(pl.read_parquet_schema(p)))
]
print("\n".join(bad), end="", file=sys.stderr)
sys.exit(bool(bad))
PY

GIT="$(git describe --always --dirty --abbrev=12)"
UV_VERSION="$(uv --version | awk '{print $2}')"
{
  echo 'set -euo pipefail; cd /content/narrativecast'
  echo 'export PYTHONHASHSEED=0 PYTHONUNBUFFERED=1 HF_HUB_DISABLE_TELEMETRY=1 HF_HUB_DISABLE_PROGRESS_BARS=1'
  echo "export NARRATIVECAST_RUNNER=colab NARRATIVECAST_GIT=$GIT"
  echo 'nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader'
  # Đúng bản uv và đúng uv.lock như trên máy; --no-dev bỏ pytest, ruff.
  echo "python3 -m pip install -q uv==$UV_VERSION"
  echo 'python3 -m uv sync --locked --no-dev --no-progress 2>&1 | tail -n 3'
  echo 'echo "--- bắt đầu lệnh ---"'
  printf 'python3 -m uv run --locked --no-dev'; printf ' %q' "$@"; echo
} > "$TMP/colab_job.sh"
echo "$TMP/colab_job.sh" >> "$LIST"
COPYFILE_DISABLE=1 tar -czf "$TMP/up.tgz" -T "$LIST"
SHA="$(shasum -a 256 "$TMP/up.tgz" | cut -d' ' -f1)"
split -b 32m -a 4 "$TMP/up.tgz" "$TMP/up.part-"   # colab upload gửi cả file trong một request
say "gói upload: $(wc -l < "$LIST" | tr -d ' ') file, $(du -h "$TMP/up.tgz" | cut -f1); commit $GIT"

# --- Phiên GPU ---
remote() {  # remote HÀNH_ĐỘNG [TÊN=GIÁ_TRỊ ...]
  local action="$1" args=(); shift
  for kv in "$@"; do args+=(--env "$kv"); done
  colab exec -s "$SESSION" -f scripts/colab_remote.py --timeout 300 --env "NC_ACTION=$action" ${args[@]+"${args[@]}"}
}
retry() { local i; for i in 1 2 3; do "$@" && return 0; sleep 5; done; return 1; }

if command -v caffeinate >/dev/null; then caffeinate -i -w $$ & fi   # máy Mac không ngủ giữa chừng
say "tạo phiên $SESSION ($GPU)"
STARTED=1   # đặt trước khi gọi: lệnh tạo có thể lỗi sau khi máy ảo đã được cấp
colab new -s "$SESSION" --gpu "$GPU" >> "$LOG" 2>&1 || { tail -n 5 "$LOG" >&2; die "không tạo được phiên $GPU"; }
retry remote prepare >> "$LOG" 2>&1 || die "kernel không trả lời"
for f in "$TMP"/up.part-*; do
  retry colab upload -s "$SESSION" "$f" "/content/nc_io/$(basename "$f")" >> "$LOG" 2>&1 || die "upload lỗi"
done
remote unpack "NC_SHA=$SHA" >> "$LOG" 2>&1 || die "gói upload hỏng"
remote start "NC_JOB=$TMP/colab_job.sh" >> "$LOG" 2>&1 || die "không khởi động được việc"
say "đã upload, đang cài thư viện theo uv.lock rồi chạy: $*"

OUT_LINES="$(printf '%s\n' "${OUTPUTS[@]}")"
sync_outputs() {
  local reply count parts sha i name
  reply="$(remote pack "NC_OUTPUTS=$OUT_LINES" 2>>"$LOG" | grep '^@@PACK')" || return 1
  read -r _ count parts sha <<< "$reply"
  if [ "$count" -gt 0 ]; then
    rm -rf "$TMP/down"; mkdir -p "$TMP/down/files"
    for ((i = 0; i < parts; i++)); do
      name="$(printf 'down.part-%04d' "$i")"
      retry colab download -s "$SESSION" "/content/nc_io/$name" "$TMP/down/$name" >> "$LOG" 2>&1 || return 1
    done
    cat "$TMP"/down/down.part-* > "$TMP/down/all.tgz"
    [ "$(shasum -a 256 "$TMP/down/all.tgz" | cut -d' ' -f1)" = "$sha" ] || { say "gói tải về sai mã băm"; return 1; }
    tar -xzf "$TMP/down/all.tgz" -C "$TMP/down/files" || return 1
    rsync -a "$TMP/down/files/" "$ROOT/" || return 1     # rsync ghi file tạm rồi đổi tên
    rm -rf "$TMP/down"
    say "đã tải về $count file"
  fi
  remote ack >> "$LOG" 2>&1
}

OFFSET=0; FAILS=0; STATE=running; T0=$SECONDS; LAST_SYNC=$SECONDS
while [ "$STATE" = running ]; do
  sleep "${NC_POLL_SECONDS:-20}" & wait $!     # wait để Ctrl+C có tác dụng ngay
  if REPLY_TEXT="$(remote poll "NC_OFFSET=$OFFSET" 2>>"$LOG")" && grep -q '^@@STATE' <<< "$REPLY_TEXT"; then
    FAILS=0
    grep -v '^@@' <<< "$REPLY_TEXT" | sed '/^$/d' >> "$LOG" || true
    OFFSET="$(sed -n 's/^@@OFFSET //p' <<< "$REPLY_TEXT" | tail -n 1)"
    STATE="$(sed -n 's/^@@STATE //p' <<< "$REPLY_TEXT" | tail -n 1)"
  else
    FAILS=$((FAILS + 1)); say "mất liên lạc với phiên ($FAILS/5)"
    [ "$FAILS" -lt 5 ] || die "phiên không còn trả lời; chạy lại lệnh cũ để làm tiếp từ checkpoint"
  fi
  if [ "$STATE" = running ]; then
    if [ $((SECONDS - LAST_SYNC)) -ge "${NC_SYNC_SECONDS:-300}" ]; then
      sync_outputs || say "chưa tải được checkpoint, sẽ thử lại"
      LAST_SYNC=$SECONDS
    fi
    if [ $((SECONDS - T0)) -ge $((MAX_MINUTES * 60)) ]; then
      sync_outputs || true
      die "quá $MAX_MINUTES phút; chạy lại lệnh cũ để làm tiếp từ checkpoint, hoặc tăng -m"
    fi
  fi
done

CODE="${STATE#exit:}"
retry sync_outputs || die "việc đã xong (mã $CODE) nhưng tải kết quả về bị lỗi"
[ "$CODE" = 0 ] || { say "lệnh trên Colab lỗi, mã $CODE"; tail -n 15 "$LOG" >&2; }
exit "$CODE"
