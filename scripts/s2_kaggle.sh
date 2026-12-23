#!/usr/bin/env bash
# Như s2_colab.sh nhưng chạy trên Kaggle với hai GPU T4 (dùng khi Colab hết chỗ).
# Cần đăng nhập trước: uvx kaggle auth login. Dataset và kernel đều ở chế độ riêng tư.
# Dùng: s2_kaggle.sh push | start | status | pull
#   push: gửi dữ liệu rồi chạy; start: chạy lại kernel đã dựng, không gửi lại dữ liệu;
#   pull: chỉ tải gói về data/interim, chưa nhập.
set -euo pipefail
K() { uvx kaggle "$@"; }
SLUG=nc-topic-filter; OUT=data/interim/topic_out_kaggle; KERNEL=data/interim/topic_kaggle_kernel
USER_NAME="$(K config view | sed -n 's/^- username: //p')"
[ -n "$USER_NAME" ] && [ "$USER_NAME" != None ] || { echo "Error: chưa đăng nhập Kaggle"; exit 1; }
case "${1:?push|start|status|pull}" in
status) K kernels status "$USER_NAME/$SLUG"; exit ;;
pull) mkdir -p "$OUT"; K kernels output "$USER_NAME/$SLUG" -p "$OUT" -o; ls -la "$OUT"; exit ;;
start)  # CLI vẫn trả mã 0 khi Kaggle từ chối, nên phải đọc thông báo
  msg="$(K kernels push -p "$KERNEL" --accelerator NvidiaTeslaT4 2>&1)"; echo "$msg"
  case "$msg" in *rror*) exit 1 ;; esac; exit ;;
push) ;;
*) echo "Error: lệnh lạ $1"; exit 2 ;;
esac
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
mkdir -p "$TMP/data" "$KERNEL"
uv run --locked python -m narrativecast.data.topic_remote export "$TMP/job"
cp -R src pyproject.toml "$TMP/job/"
# Đuôi .bin để Kaggle không tự giải nén hay đổi định dạng.
COPYFILE_DISABLE=1 tar cf "$TMP/data/job.bin" --exclude __pycache__ -C "$TMP/job" .
MD5="$(openssl md5 -r "$TMP/data/job.bin" | cut -d' ' -f1)"
mv "$TMP/data/job.bin" "$TMP/data/job_$MD5.bin"
ver() { uv run --locked python -c "from importlib.metadata import version as v; print(v('$1'))"; }
PKGS=""; for p in polars transformers scikit-learn joblib sentencepiece protobuf; do PKGS="$PKGS $p==$(ver $p)"; done
cat > "$TMP/data/dataset-metadata.json" <<J
{"title": "$SLUG-input", "id": "$USER_NAME/$SLUG-input", "licenses": [{"name": "other"}]}
J
cat > "$KERNEL/kernel-metadata.json" <<J
{"id": "$USER_NAME/$SLUG", "title": "$SLUG", "code_file": "job.py", "language": "python", "kernel_type": "script",
 "is_private": "true", "enable_gpu": "true", "enable_internet": "true", "machine_shape": "NvidiaTeslaT4",
 "dataset_sources": ["$USER_NAME/$SLUG-input"]}
J
sed -e "s/@MD5@/$MD5/" -e "s/@PKGS@/$PKGS/" scripts/s2_kaggle_job.py > "$KERNEL/job.py"
if K datasets status "$USER_NAME/$SLUG-input" >/dev/null 2>&1; then
  K datasets version -p "$TMP/data" -m "$MD5"
else
  K datasets create -p "$TMP/data"
fi
# "ready" có thể là của bản cũ khi bản mới còn đang xử lý, nên chờ tới khi thấy đúng tên file mới.
ok=""
for _ in $(seq 1 40); do
  if K datasets files "$USER_NAME/$SLUG-input" 2>/dev/null | grep -q "job_$MD5.bin"; then ok=1; break; fi
  sleep 15
done
[ -n "$ok" ] || { echo "Error: Kaggle chưa xử lý xong dữ liệu; chạy lại bằng: $0 start"; exit 1; }
"$0" start
