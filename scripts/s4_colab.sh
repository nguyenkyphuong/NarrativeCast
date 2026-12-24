#!/usr/bin/env bash
# Chấm cặp bài–mệnh đề bằng mô hình mở trên GPU của Colab (narratives/verify.py), rồi tắt máy ảo.
# CHỈ dùng khi chạy tại máy mất nhiều giờ (CLAUDE.md mục 0.7).
# Dùng: s4_colab.sh <cặp.parquet> <thư mục ra> "<repo@revision ...>" ["GPU theo thứ tự thử"]
# Chỉ gửi mã nguồn và (số thứ tự, mệnh đề, tiêu đề thread, văn bản đã che link/email); không gửi id bài hay tác giả.
set -euo pipefail
PAIRS="$1"; OUT="$2"; MODELS="$3"; GPUS="${4:-L4 A100}"
S="nc-s4-$$"; TMP="$(mktemp -d)"
trap 'colab stop -s "$S" >/dev/null 2>&1 || echo "CẢNH BÁO: chưa tắt được $S, kiểm tra colab sessions"; rm -rf "$TMP"' EXIT
mkdir -p "$OUT"
uv run --locked python -c "import polars as pl, sys; pl.read_parquet(sys.argv[1]).select('i','claim','title','post').write_parquet(sys.argv[2])" "$PAIRS" "$TMP/pairs.parquet"
COPYFILE_DISABLE=1 tar czf "$TMP/in.tgz" --exclude __pycache__ -C "$PWD" src configs/default.yaml -C "$TMP" pairs.parquet
ver() { uv run --locked python -c "from importlib.metadata import version as v; print(v('$1'))"; }
cat > "$TMP/job.sh" <<J
set -e
cd /content && tar xzf in.tgz && pip install -q polars==$(ver polars) transformers==$(ver transformers) accelerate
mkdir -p out
for m in $MODELS; do
  PYTHONPATH=src python -u -W ignore -m narrativecast.narratives.verify pairs.parquet "out/\$(basename "\${m%@*}").parquet" "\${m%@*}" "\${m#*@}"
done
tar cf out.tar -C out .
echo ok > status
J
printf 'import subprocess\nsubprocess.Popen("bash job.sh > job.log 2>&1 || echo fail > status", shell=True, cwd="/content", start_new_session=True)\n' > "$TMP/start.py"
cat > "$TMP/poll.py" <<'PY'
import os
tail = open("/content/job.log").read().replace("\r", "\n").splitlines()[-25:]
status = open("/content/status").read().strip() if os.path.exists("/content/status") else "running"
print("\n".join(tail if status == "fail" else tail[-1:])[-3000:])
print("STATUS", status)
PY
ok=""; for g in $GPUS; do if colab new -s "$S" --gpu "$g"; then ok="$g"; break; fi; done
[ -n "$ok" ] || { echo "Không xin được GPU nào: $GPUS"; exit 1; }
echo "GPU $ok"
retry() { for n in 1 2 3 4 5; do "$@" && return 0; sleep $((n * 5)); done; return 1; }
retry colab upload -s "$S" "$TMP/in.tgz" /content/in.tgz
retry colab upload -s "$S" "$TMP/job.sh" /content/job.sh
colab exec -s "$S" -f "$TMP/start.py"
misses=0
while :; do
  sleep 15
  if out="$(perl -e "alarm shift; exec @ARGV" 120 colab exec -s "$S" --timeout 60 -f "$TMP/poll.py" 2>/dev/null)"; then misses=0; else misses=$((misses + 1)); fi
  [ "$misses" -lt 60 ] || { echo "Error: mất liên lạc với máy ảo"; exit 1; }
  [ "$misses" -eq 0 ] || continue
  echo "$out"
  case "$out" in *"STATUS ok"*) break ;; *"STATUS fail"*) echo "Error: việc trên máy ảo thất bại"; exit 1 ;; esac
done
retry colab download -s "$S" /content/out.tar "$TMP/out.tar"
tar xf "$TMP/out.tar" -C "$OUT"
echo "Xong: $OUT"
