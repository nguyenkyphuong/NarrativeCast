#!/usr/bin/env bash
# Nhúng phần văn bản còn thiếu trên Kaggle (hai GPU T4, miễn phí). Dataset và kernel đều riêng tư.
# Dùng: s3_kaggle.sh push <thư mục từ encode --missing> "<mô hình/đơn vị ...>" | start | status | pull <thư mục ra>
# Chỉ gửi mã nguồn, cấu hình và (tháng, văn bản đã che link/email/@tên, mã băm); không gửi id bài hay tác giả.
# Sau pull, ghép bằng: encode --extra <thư mục ra> --no-model
set -euo pipefail
K() { uvx kaggle "$@"; }
SLUG=nc-embed; KERNEL=data/interim/embed_kaggle_kernel
if [ -z "${NC_DRY:-}" ]; then
  USER_NAME="$(K config view | sed -n 's/^- username: //p')"
  [ -n "$USER_NAME" ] && [ "$USER_NAME" != None ] || { echo "Error: chưa đăng nhập Kaggle"; exit 1; }
else USER_NAME=dry; fi
case "${1:?push|start|status|pull}" in
status) K kernels status "$USER_NAME/$SLUG"; exit ;;
pull)
  OUT="${2:?thư mục ra}"
  [ ! -e "$OUT" ] || { echo "Error: $OUT đã có; dùng thư mục mới để không đè lên vector cũ"; exit 1; }
  T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
  K kernels output "$USER_NAME/$SLUG" -p "$T" -o
  mkdir -p "$T/emb"; tar xf "$T/emb.tar" -C "$T/emb"
  B="$(cat "$T/emb/bundle.txt")"; [ -n "$B" ] || { echo "Error: thiếu mã gói"; exit 1; }
  grep -qF "$B" "$KERNEL/job.py" || { echo "Error: kết quả thuộc một lượt gửi khác"; exit 1; }
  rm -rf "$T/emb/bundle.txt" "$T"/emb/*/.locks; mkdir -p "$(dirname "$OUT")"; mv "$T/emb" "$OUT"
  du -sh "$OUT"; exit ;;
start)
  msg="$(K kernels push -p "$KERNEL" --accelerator NvidiaTeslaT4 2>&1)"; echo "$msg"
  case "$msg" in *rror*) exit 1 ;; esac; exit ;;
push) UNITS="${2:?thư mục đơn vị}"; JOBS="${3:?mô hình/đơn vị}" ;;
*) echo "Error: lệnh lạ $1"; exit 2 ;;
esac
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
mkdir -p "$TMP/data" "$TMP/job/configs" "$KERNEL"
cp -R src "$TMP/job/"; cp configs/default.yaml "$TMP/job/configs/"
uv run --locked python - "$UNITS" "$TMP/job/units" $JOBS <<'PY'
import sys
from pathlib import Path
import polars as pl
src, out, *jobs = sys.argv[1:]
for job in jobs:
    df = pl.read_parquet(f"{src}/{job}.parquet").select("month", "text", "hash")
    sizes = df.group_by("month").len().sort("len", "month", descending=[True, False])
    halves, load = ([], []), [0, 0]
    for month, n in sizes.iter_rows():  # tháng lớn trước, luôn đưa cho GPU đang ít việc hơn
        g = load.index(min(load)); halves[g].append(month); load[g] += n
    for g, months in enumerate(halves):
        f = Path(out, str(g), f"{job}.parquet"); f.parent.mkdir(parents=True, exist_ok=True)
        df.filter(pl.col("month").is_in(months)).write_parquet(f)
    print(job, "văn bản mỗi GPU:", load)
PY
COPYFILE_DISABLE=1 tar cf "$TMP/data/job.bin" --exclude __pycache__ -C "$TMP/job" .
MD5="$(openssl md5 -r "$TMP/data/job.bin" | cut -d' ' -f1)"
mv "$TMP/data/job.bin" "$TMP/data/embed_$MD5.bin"
ver() { uv run --locked python -c "from importlib.metadata import version as v; print(v('$1'))"; }
PKGS=""; for p in polars sentence-transformers transformers peft; do PKGS="$PKGS $p==$(ver $p)"; done
sed -e "s/@MD5@/$MD5/" -e "s/@PKGS@/$PKGS/" -e "s#@JOBS@#$JOBS#" scripts/s3_kaggle_job.py > "$KERNEL/job.py"
if [ -n "${NC_DRY:-}" ]; then  # chạy thử cả chuỗi tại máy, không gửi gì đi
  mkdir -p "$NC_DRY/out"
  NC_WORK="$NC_DRY/work" NC_OUT="$NC_DRY/out" NC_INPUT="$TMP/data" uv run --locked python "$KERNEL/job.py"; exit
fi
cat > "$TMP/data/dataset-metadata.json" <<J
{"title": "$SLUG-input", "id": "$USER_NAME/$SLUG-input", "licenses": [{"name": "other"}]}
J
cat > "$KERNEL/kernel-metadata.json" <<J
{"id": "$USER_NAME/$SLUG", "title": "$SLUG", "code_file": "job.py", "language": "python", "kernel_type": "script",
 "is_private": "true", "enable_gpu": "true", "enable_internet": "true", "machine_shape": "NvidiaTeslaT4",
 "dataset_sources": ["$USER_NAME/$SLUG-input"]}
J
if K datasets status "$USER_NAME/$SLUG-input" >/dev/null 2>&1; then
  K datasets version -p "$TMP/data" -m "$MD5"
else
  K datasets create -p "$TMP/data"
fi
ok=""
for _ in $(seq 1 40); do
  if K datasets files "$USER_NAME/$SLUG-input" 2>/dev/null | grep -q "embed_$MD5.bin"; then ok=1; break; fi
  sleep 15
done
[ -n "$ok" ] || { echo "Error: Kaggle chưa xử lý xong dữ liệu; chạy lại bằng: $0 start"; exit 1; }
"$0" start
