#!/usr/bin/env bash
# Chấm cặp bài–mệnh đề bằng mô hình mở trên GPU của Colab (narratives/verify.py), rồi tắt máy ảo.
# CHỈ dùng khi chạy tại máy mất nhiều giờ (CLAUDE.md mục 0.7).
# Dùng: s4_colab.sh <bảng việc.parquet> <thư mục ra> "<repo@revision ...>" ["GPU theo thứ tự thử"]
# Chỉ gửi mã nguồn và (số thứ tự, mệnh đề, tiêu đề thread, văn bản đã che link/email); không gửi id bài hay tác giả.
set -euo pipefail
PAIRS="$1"; OUT="$2"; MODELS="$3"; GPUS="${4:-L4 A100}"
# NC_SESSION=<tên>: dùng phiên đang mở (xin bằng colab_get.sh) và KHÔNG tắt nó khi xong.
S="${NC_SESSION:-nc-s4-$$}"; TMP="$(mktemp -d)"
if [ -n "${NC_SESSION:-}" ]; then trap 'rm -rf "$TMP"' EXIT; else trap 'colab stop -s "$S" >/dev/null 2>&1 || echo "CẢNH BÁO: chưa tắt được $S, kiểm tra colab sessions"; rm -rf "$TMP"' EXIT; fi
mkdir -p "$OUT"
# Mỗi lệnh gọi từ xa có giới hạn thời gian: lệnh colab đôi khi treo mãi mà không báo lỗi.
retry() { for n in 1 2 3 4 5; do perl -e "alarm shift; exec @ARGV" "${LIMIT:-60}" "$@" && return 0; sleep $((n * 5)); done; return 1; }
uv run --locked python -c "import polars as pl, sys; d = pl.read_parquet(sys.argv[1]); d.select([c for c in ('i', 'title', 'post', 'claims', 'posts') if c in d.columns]).write_parquet(sys.argv[2])" "$PAIRS" "$TMP/pairs.parquet"
COPYFILE_DISABLE=1 tar czf "$TMP/in.tgz" --exclude __pycache__ -C "$PWD" src configs/default.yaml -C "$TMP" pairs.parquet
ver() { uv run --locked python -c "from importlib.metadata import version as v; print(v('$1'))"; }
cat > "$TMP/job.sh" <<J
set -e
rm -rf /content/out /content/out.tar; cd /content && tar xzf in.tgz && pip install -q polars==$(ver polars) transformers==$(ver transformers) accelerate bitsandbytes
mkdir -p out
for m in $MODELS; do
  NC_BITS=${NC_BITS:-} NC_TOKENS=${NC_TOKENS:-} PYTHONPATH=src python -u -W ignore -m narrativecast.narratives.verify pairs.parquet "out/\$(basename "\${m%@*}").parquet" "\${m%@*}" "\${m#*@}"
  tar cf part.tar -C out . && mv part.tar out.tar  # gói sau từng mô hình: hỏng giữa chừng vẫn còn phần trước
done
echo ok > status
J
printf 'import os, subprocess\nif not os.path.exists("/content/job.log"): subprocess.Popen("bash job.sh > job.log 2>&1 || echo fail > status", shell=True, cwd="/content", start_new_session=True)\n' > "$TMP/start.py"
cat > "$TMP/poll.py" <<'PY'
import os
tail = open("/content/job.log").read().replace("\r", "\n").splitlines()[-25:]
status = open("/content/status").read().strip() if os.path.exists("/content/status") else "running"
print("\n".join(tail if status == "fail" else tail[-1:])[-3000:])
print("STATUS", status)
PY
ok="${NC_SESSION:-}"; [ -n "$ok" ] || for g in $GPUS; do if colab new -s "$S" --gpu "$g"; then ok="$g"; break; fi; done
[ -n "$ok" ] || { echo "Không xin được GPU nào: $GPUS"; exit 1; }
echo "GPU $ok"
printf 'import os\nfor f in ("status", "job.log"):\n    if os.path.exists("/content/" + f): os.remove("/content/" + f)\n' > "$TMP/clean.py"
retry colab exec -s "$S" -f "$TMP/clean.py" > /dev/null 2>&1
LIMIT=300 retry colab upload -s "$S" "$TMP/in.tgz" /content/in.tgz
LIMIT=300 retry colab upload -s "$S" "$TMP/job.sh" /content/job.sh
retry colab exec -s "$S" -f "$TMP/start.py"  # start.py tự bỏ qua nếu việc đã chạy
misses=0
while :; do
  sleep 8
  if out="$(perl -e "alarm shift; exec @ARGV" 40 colab exec -s "$S" --timeout 30 -f "$TMP/poll.py" 2>/dev/null)"; then misses=0; else misses=$((misses + 1)); fi
  [ "$misses" -lt 60 ] || { echo "Error: mất liên lạc với máy ảo"; exit 1; }
  [ "$misses" -eq 0 ] || continue
  echo "$out"
  case "$out" in *"STATUS ok"*) break ;; *"STATUS fail"*) echo "Error: việc trên máy ảo thất bại"
      colab download -s "$S" /content/out.tar "$TMP/out.tar" && tar xf "$TMP/out.tar" -C "$OUT" && echo "Đã tải phần làm xong về $OUT"; exit 1 ;; esac
done
LIMIT=300 retry colab download -s "$S" /content/out.tar "$TMP/out.tar"
tar xf "$TMP/out.tar" -C "$OUT"
echo "Xong: $OUT"
