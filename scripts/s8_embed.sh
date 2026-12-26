#!/usr/bin/env bash
# Nhúng bài mới bằng Qwen 4B và MiniLM trên Kaggle (2x T4). Chỉ gửi văn bản đã che, không id.
# Dùng: s8_embed.sh push | status | pull
set -euo pipefail
K() { uvx kaggle "$@"; }
SLUG=nc-s8-embed; KERNEL=data/registered/kaggle_embed; OUT=data/registered/emb
USER_NAME="$(K config view | sed -n 's/^- username: //p')"
[ -n "$USER_NAME" ] && [ "$USER_NAME" != None ] || { echo "Error: chưa đăng nhập Kaggle"; exit 1; }
case "${1:?push|status|pull}" in
status) K kernels status "$USER_NAME/$SLUG"; exit ;;
pull) T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT; K kernels output "$USER_NAME/$SLUG" -p "$T" -o > /dev/null
  B="$(cat "$T/bundle.txt")"; [ -n "$B" ] && grep -qF "$B" "$KERNEL/job.py" || { echo "Error: kết quả của lượt khác"; exit 1; }
  mkdir -p "$OUT/$B"; tar xf "$T/emb.tar" -C "$OUT"; rmdir "$OUT/$B" 2>/dev/null || true; ls -R "$OUT"; exit ;;
push) ;;
bundle) KERNEL="${2:?thư mục}" ;;  # chỉ đóng gói, để chạy trên máy thuê (s8_ssh.sh)
*) echo "Error: lệnh lạ $1"; exit 2 ;;
esac
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT; mkdir -p "$TMP/data" "$TMP/job/configs" "$KERNEL"
.venv/bin/python -m narrativecast.registered.embed units "$TMP/job"
cp -R src "$TMP/job/"; cp configs/default.yaml "$TMP/job/configs/"
COPYFILE_DISABLE=1 tar cf "$TMP/job.bin" --exclude __pycache__ -C "$TMP/job" .
MD5="$(openssl md5 -r "$TMP/job.bin" | cut -d' ' -f1)"; mv "$TMP/job.bin" "$TMP/data/embed_$MD5.bin"
ver() { .venv/bin/python -c "from importlib.metadata import version as v; print(v('$1'))"; }
PKGS=""; for p in polars transformers sentence-transformers; do PKGS="$PKGS $p==$(ver $p)"; done
cat > "$KERNEL/job.py" <<PY
import hashlib, os, subprocess, sys
from pathlib import Path
f = next(Path("/kaggle/input").rglob("embed_$MD5.bin"))
assert hashlib.md5(f.read_bytes()).hexdigest() == "$MD5"
work = Path("/tmp/nc"); work.mkdir()
subprocess.run(["tar", "xf", str(f), "-C", str(work)], check=True)
subprocess.run("$PKGS".join([sys.executable + " -m pip install -q ", ""]), shell=True, check=True)
Path("/kaggle/working/bundle.txt").write_text("$MD5")
jobs = []
for k in (0, 1):
    env = os.environ | {"PYTHONPATH": "src", "CUDA_VISIBLE_DEVICES": str(k)}
    cmd = [sys.executable, "-u", "-W", "ignore", "-m", "narrativecast.embed.encode", "--units", f"units{k}", "--out", f"emb/$MD5-{k}", "--models", "minilm", "qwen4b_stance", "--kinds", "comment"]
    jobs.append(subprocess.Popen(cmd, cwd=work, env=env))
bad = [j.wait() for j in jobs]
subprocess.run(["tar", "cf", "/kaggle/working/emb.tar", "-C", str(work / "emb"), "."], check=True)
print("XONG", bad, flush=True)
if any(bad): raise SystemExit(1)
PY
[ "$1" = push ] || { mv "$TMP"/data/*.bin "$KERNEL/"; exit; }
echo "{\"title\": \"$SLUG-input\", \"id\": \"$USER_NAME/$SLUG-input\", \"licenses\": [{\"name\": \"other\"}]}" > "$TMP/data/dataset-metadata.json"
echo "{\"id\": \"$USER_NAME/$SLUG\", \"title\": \"$SLUG\", \"code_file\": \"job.py\", \"language\": \"python\", \"kernel_type\": \"script\", \"is_private\": \"true\", \"enable_gpu\": \"true\", \"enable_internet\": \"true\", \"machine_shape\": \"NvidiaTeslaT4\", \"dataset_sources\": [\"$USER_NAME/$SLUG-input\"]}" > "$KERNEL/kernel-metadata.json"
if K datasets status "$USER_NAME/$SLUG-input" >/dev/null 2>&1; then K datasets version -p "$TMP/data" -m "$MD5"; else K datasets create -p "$TMP/data"; fi
ok=""; for _ in $(seq 60); do K datasets files "$USER_NAME/$SLUG-input" 2>/dev/null | grep -q "embed_$MD5.bin" && { ok=1; break; }; sleep 5; done
[ -n "$ok" ] || { echo "Error: Kaggle chưa xử lý xong dữ liệu"; exit 1; }
K kernels push -p "$KERNEL" --accelerator NvidiaTeslaT4
