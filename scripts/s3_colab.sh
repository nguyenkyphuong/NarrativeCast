#!/usr/bin/env bash
# Nhúng trên GPU của Colab bằng đúng mã trong src/, tải kết quả về cùng cấu trúc cache rồi tắt máy ảo.
# Dùng: s3_colab.sh <thư mục đơn vị> <thư mục ra> "<mô hình...>" "<đơn vị...>" ["GPU theo thứ tự thử"]
# Chỉ gửi mã nguồn, cấu hình và văn bản đã che link/email/@tên; không gửi id bài hay mã tác giả.
set -euo pipefail
UNITS="$1"; OUT="$2"; MODELS="$3"; KINDS="$4"; GPUS="${5:-T4 L4 G4 A100}"
S="nc-s3-$$"; TMP="$(mktemp -d)"
trap 'colab stop -s "$S" >/dev/null 2>&1 || echo "CẢNH BÁO: chưa tắt được $S, kiểm tra colab sessions"; rm -rf "$TMP"' EXIT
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
sh("cd /content && tar cf out.tar -C emb .")
PY
ok=""
for g in $GPUS; do  # GPU có thể tạm hết (503): thử loại kế tiếp
  if colab new -s "$S" --gpu "$g"; then ok="$g"; break; fi
done
[ -n "$ok" ] || { echo "Không xin được GPU nào: $GPUS"; exit 1; }
colab upload -s "$S" "$TMP/in.tgz" /content/in.tgz
colab exec -s "$S" --timeout 0 -f "$TMP/job.py"
colab download -s "$S" /content/out.tar "$TMP/out.tar"
tar xf "$TMP/out.tar" -C "$OUT"
echo "Xong: $OUT"
