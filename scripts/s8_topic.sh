#!/usr/bin/env bash
# Học lại bộ lọc chủ đề và chấm bài mới trên Kaggle (2x T4, ~3 giờ). Dataset và kernel riêng tư.
# Dùng: s8_topic.sh push | status | pull. Chỉ gửi văn bản đã che và số thứ tự, không id hay tác giả.
set -euo pipefail
K() { uvx kaggle "$@"; }
SLUG=nc-s8-topic; KERNEL=data/registered/kaggle_topic; OUT=data/registered/topic_out
USER_NAME="$(K config view | sed -n 's/^- username: //p')"
[ -n "$USER_NAME" ] && [ "$USER_NAME" != None ] || { echo "Error: chưa đăng nhập Kaggle"; exit 1; }
case "${1:?push|status|pull}" in
status) K kernels status "$USER_NAME/$SLUG"; exit ;;
pull) mkdir -p "$OUT"; K kernels output "$USER_NAME/$SLUG" -p "$OUT" -o
  grep -qF "$(cat "$OUT/bundle.txt")" "$KERNEL/job.py" || { echo "Error: kết quả của lượt khác"; exit 1; }
  ls -R "$OUT"; exit ;;
push) ;;
bundle) KERNEL="${2:?thư mục}" ;;  # chỉ đóng gói, để chạy trên máy thuê (s8_ssh.sh)
*) echo "Error: lệnh lạ $1"; exit 2 ;;
esac
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT; mkdir -p "$TMP/data" "$KERNEL"
.venv/bin/python -m narrativecast.registered.collect job "$TMP/job"
cp -R src "$TMP/job/"
COPYFILE_DISABLE=1 tar cf "$TMP/job.bin" --exclude __pycache__ -C "$TMP/job" .
MD5="$(openssl md5 -r "$TMP/job.bin" | cut -d' ' -f1)"; mv "$TMP/job.bin" "$TMP/data/topic_$MD5.bin"
ver() { .venv/bin/python -c "from importlib.metadata import version as v; print(v('$1'))"; }
PKGS=""; for p in polars transformers scikit-learn joblib sentencepiece protobuf requests pyyaml; do PKGS="$PKGS $p==$(ver $p)"; done
sed -e "s/@MD5@/$MD5/g" -e "s/@PKGS@/$PKGS/" scripts/s8_topic_job.py > "$KERNEL/job.py"
[ "$1" = push ] || { mv "$TMP"/data/*.bin "$KERNEL/"; exit; }
echo "{\"title\": \"$SLUG-input\", \"id\": \"$USER_NAME/$SLUG-input\", \"licenses\": [{\"name\": \"other\"}]}" > "$TMP/data/dataset-metadata.json"
echo "{\"id\": \"$USER_NAME/$SLUG\", \"title\": \"$SLUG\", \"code_file\": \"job.py\", \"language\": \"python\", \"kernel_type\": \"script\", \"is_private\": \"true\", \"enable_gpu\": \"true\", \"enable_internet\": \"true\", \"machine_shape\": \"NvidiaTeslaT4\", \"dataset_sources\": [\"$USER_NAME/$SLUG-input\"]}" > "$KERNEL/kernel-metadata.json"
if K datasets status "$USER_NAME/$SLUG-input" >/dev/null 2>&1; then K datasets version -p "$TMP/data" -m "$MD5"; else K datasets create -p "$TMP/data"; fi
ok=""; for _ in $(seq 60); do K datasets files "$USER_NAME/$SLUG-input" 2>/dev/null | grep -q "topic_$MD5.bin" && { ok=1; break; }; sleep 5; done
[ -n "$ok" ] || { echo "Error: Kaggle chưa xử lý xong dữ liệu"; exit 1; }
K kernels push -p "$KERNEL" --accelerator NvidiaTeslaT4
