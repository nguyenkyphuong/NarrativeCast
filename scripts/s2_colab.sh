#!/usr/bin/env bash
# Huấn luyện và chấm bộ lọc chủ đề trên GPU của Colab bằng đúng mã trong src/, rồi tải kết quả về.
# CHỈ dùng khi chạy tại máy không nổi hoặc mất nhiều giờ (CLAUDE.md mục 0.7).
# Tương đương `topic train`, `topic score`, `boundary`, `topic_eval sample`, `topic_check score`.
# Dùng: s2_colab.sh ["GPU theo thứ tự thử"]. Không gửi id bài, id thread hay tên tác giả.
# Trọng số mô hình không được tải về; muốn có thì chạy các lệnh trên ngay tại máy.
set -euo pipefail
GPUS="${1:-A100 L4}"; S="nc-s2-$$"; TMP="$(mktemp -d)"
trap 'colab stop -s "$S" >/dev/null 2>&1 || echo "CẢNH BÁO: chưa tắt được $S, kiểm tra colab sessions"; rm -rf "$TMP"' EXIT
uv run --locked python -m narrativecast.data.topic_remote export "$TMP/job"
cp -R src pyproject.toml "$TMP/job/"
COPYFILE_DISABLE=1 tar cf "$TMP/in.tar" --exclude __pycache__ -C "$TMP/job" .
split -b 40m "$TMP/in.tar" "$TMP/part_"
ver() { uv run --locked python -c "from importlib.metadata import version as v; print(v('$1'))"; }
PKGS="polars==$(ver polars) transformers==$(ver transformers) scikit-learn==$(ver scikit-learn) joblib==$(ver joblib) sentencepiece==$(ver sentencepiece) protobuf==$(ver protobuf)"
cat > "$TMP/job.py" <<PY
import subprocess
def sh(c): subprocess.run(c, shell=True, check=True)
sh("mkdir -p nc && cat part_* > in.tar && tar xf in.tar -C nc && rm part_* in.tar && pip install -q $PKGS")
def pack():  # gói cả khi một bước hỏng, để không mất phần đã huấn luyện và chấm
    sh("cd nc && ls -d data/interim/topic_* reports/tables | tar czf ../out.tgz --exclude='*.safetensors' "
       "--exclude='*.joblib' --exclude='tokenizer*' -T -")
for step in ("topic train", "topic score", "boundary", "topic_eval sample 5", "topic_check score"):
    print("BƯỚC", step, flush=True)
    try: sh(f"cd nc && mkdir -p reports/tables && PYTHONPATH=src PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True python -u -W ignore -m narrativecast.data.{step}")
    except Exception: pack(); raise
pack()
open("/content/status", "w").write("ok")
PY
cat > "$TMP/start.py" <<'PY'
import subprocess
subprocess.Popen("python -u job.py > job.log 2>&1 || echo fail > status", shell=True, cwd="/content", start_new_session=True)
PY
# Hỏi bằng exec (không chỉ tải file) để Colab không coi máy ảo là bỏ không và thu hồi.
cat > "$TMP/poll.py" <<'PY'
import os, re
lines = [x for x in open("/content/job.log", errors="replace").read().split("\n") if x.strip()]
status = open("/content/status").read().strip() if os.path.exists("/content/status") else "running"
good = [x for x in lines if re.match(r"(BƯỚC|chấm|mpnet|roberta|deberta|tfidf|20\d\d-)", x)]
print("\n".join(lines[-30:] if status == "fail" else good[-1:]))
print("STATUS", status)
PY
retry() { for n in 1 2 3 4 5 6 7 8; do "$@" && return 0; sleep $((n * 10)); done; return 1; }
ok=""
for g in $GPUS; do if colab new -s "$S" --gpu "$g"; then ok="$g"; break; fi; done
[ -n "$ok" ] || { echo "Error: không xin được GPU nào: $GPUS"; exit 1; }
echo "GPU $ok"
for f in "$TMP"/part_* "$TMP/job.py"; do retry colab upload -s "$S" "$f" "/content/$(basename "$f")"; done
colab exec -s "$S" -f "$TMP/start.py"
misses=0; last=""
while :; do
  sleep 20
  if out="$(perl -e "alarm shift; exec @ARGV" 120 colab exec -s "$S" --timeout 60 -f "$TMP/poll.py" 2>/dev/null)"; then misses=0; else misses=$((misses + 1)); fi
  [ "$misses" -lt 30 ] || { echo "Error: mất liên lạc với máy ảo quá lâu"; exit 1; }
  [ "$misses" -eq 0 ] || continue
  [ "$out" = "$last" ] || { date +%H:%M; echo "$out"; last="$out"; }
  case "$out" in *"STATUS ok"*) break ;; *"STATUS fail"*)
    retry colab download -s "$S" /content/out.tgz data/interim/topic_out_fail.tgz || true
    colab download -s "$S" /content/job.log logs/s2_colab_fail.log || true
    echo "Error: việc trên máy ảo thất bại; phần đã xong ở data/interim/topic_out_fail.tgz"; exit 1 ;; esac
done
# Giữ gói tại máy: nếu bước nhập báo lỗi thì sửa rồi nhập lại, không phải thuê GPU lần nữa.
OUT=data/interim/topic_out.tgz; retry colab download -s "$S" /content/out.tgz "$OUT"
retry colab download -s "$S" /content/job.log logs/s2_colab_job.log
mkdir "$TMP/out"; tar xzf "$OUT" -C "$TMP/out"
uv run --locked python -m narrativecast.data.topic_remote import "$TMP/out"
echo "Xong S2"
