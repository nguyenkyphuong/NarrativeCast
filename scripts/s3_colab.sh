#!/usr/bin/env bash
# Nhúng trên GPU của Colab bằng đúng mã trong src/, tải kết quả về cùng cấu trúc cache rồi tắt máy ảo.
# CHỈ dùng khi chạy tại máy không nổi hoặc mất nhiều giờ (CLAUDE.md mục 0.7).
# Dùng: s3_colab.sh <thư mục đơn vị> <thư mục ra> "<mô hình...>" "<đơn vị...>" ["GPU theo thứ tự thử"]
# Chỉ gửi mã nguồn, cấu hình và văn bản đã che link/email/@tên; không gửi id bài hay mã tác giả.
set -euo pipefail
UNITS="$1"; OUT="$2"; MODELS="$3"; KINDS="$4"; GPUS="${5:-T4 L4 G4 A100}"
S="nc-s3-$$"; TMP="$(mktemp -d)"
trap 'colab stop -s "$S" >/dev/null 2>&1 || echo "CẢNH BÁO: chưa tắt được $S, kiểm tra colab sessions"; rm -rf "$TMP"' EXIT
# Gói về chỉ có phần văn bản đã gửi: chép đè lên cache chính thì mất vector cũ của cả tháng.
case "$(cd "$(dirname "$OUT")" && pwd)/$(basename "$OUT")" in "$PWD/data/embeddings"|"$PWD/data/embeddings/"*)
  echo "Error: OUT phải là thư mục riêng, rồi ghép bằng encode --extra"; exit 1 ;; esac
mkdir -p "$OUT" "$TMP/units"
for k in $KINDS; do  # chỉ gửi văn bản đã che, tháng và mã băm; không gửi id bài
  uv run --locked python -c "import polars as pl, sys; pl.read_parquet(sys.argv[1]).select('month', 'text', 'hash').write_parquet(sys.argv[2])" "$UNITS/$k.parquet" "$TMP/units/$k.parquet"
done
COPYFILE_DISABLE=1 tar czf "$TMP/in.tgz" -C "$PWD" src configs/default.yaml -C "$TMP" units
ver() { uv run --locked python -c "from importlib.metadata import version as v; print(v('$1'))"; }
PKGS="polars==$(ver polars) sentence-transformers==$(ver sentence-transformers) transformers==$(ver transformers) peft==$(ver peft)"
cat > "$TMP/job.py" <<PY
import subprocess
def sh(c):
    p = subprocess.Popen(c, shell=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    tail = []
    for line in p.stdout:
        tail = (tail + [line])[-40:]
        if " trong " in line: print(line, end="", flush=True)
    if p.wait(): raise SystemExit("".join(tail))
sh("cd /content && tar xzf in.tgz && pip install -q $PKGS")
sh("cd /content && PYTHONPATH=src python -m narrativecast.embed.encode --units units --out emb --models $MODELS --kinds $KINDS")
sh("cd /content && tar cf out.tar -C emb . && split -b 100M -d -a 3 out.tar part_ && md5sum part_* > parts.md5")
open("/content/status", "w").write("ok")
PY
# Việc chạy tách rời trên máy ảo; máy này chỉ hỏi định kỳ nên rớt mạng hay ngủ máy không làm hỏng.
cat > "$TMP/start.py" <<'PY'
import subprocess
subprocess.Popen("python -u job.py > job.log 2>&1 || echo fail > status", shell=True, cwd="/content", start_new_session=True)
PY
cat > "$TMP/poll.py" <<'PY'
import os
tail = open("/content/job.log").read().splitlines()[-30:]
status = open("/content/status").read().strip() if os.path.exists("/content/status") else "running"
print("\n".join(tail if status == "fail" else tail[-1:]))
print("STATUS", status)
PY
retry() { for n in 1 2 3 4 5 6 7 8; do "$@" && return 0; sleep $((n * 10)); done; return 1; }
ok=""
for g in $GPUS; do  # GPU có thể tạm hết (503): thử loại kế tiếp
  if colab new -s "$S" --gpu "$g"; then ok="$g"; break; fi
done
[ -n "$ok" ] || { echo "Không xin được GPU nào: $GPUS"; exit 1; }
retry colab upload -s "$S" "$TMP/in.tgz" /content/in.tgz
retry colab upload -s "$S" "$TMP/job.py" /content/job.py
colab exec -s "$S" -f "$TMP/start.py"
misses=0
while :; do
  sleep 20
  if out="$(perl -e "alarm shift; exec @ARGV" 120 colab exec -s "$S" --timeout 60 -f "$TMP/poll.py" 2>/dev/null)"; then misses=0; else misses=$((misses + 1)); fi
  [ "$misses" -lt 90 ] || { echo "Error: mất liên lạc với máy ảo quá lâu"; exit 1; }
  [ "$misses" -eq 0 ] || continue
  echo "$out"
  case "$out" in *"STATUS ok"*) break ;; *"STATUS fail"*) echo "Error: việc trên máy ảo thất bại"; exit 1 ;; esac
done
# Tải từng mảnh 100 MB và hỏi máy ảo giữa các mảnh: tải một file lớn quá lâu thì Colab thu hồi máy (23/12/2026).
retry colab download -s "$S" /content/parts.md5 "$TMP/parts.md5"
get() { colab download -s "$S" "/content/$2" "$TMP/$2" < /dev/null && [ "$(openssl md5 -r "$TMP/$2" | cut -d' ' -f1)" = "$1" ]; }
while read -r sum name; do
  retry get "$sum" "$name"
  colab exec -s "$S" --timeout 60 -f "$TMP/poll.py" < /dev/null > /dev/null 2>&1 || true
done < "$TMP/parts.md5"
cat "$TMP"/part_* > "$TMP/out.tar"
mkdir "$TMP/out"; tar xf "$TMP/out.tar" -C "$TMP/out"  # giải nén trọn vẹn rồi mới đưa vào chỗ thật
cp -R "$TMP/out/." "$OUT/"
echo "Xong: $OUT"
