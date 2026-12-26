#!/usr/bin/env bash
# Chấm bảng việc trên máy thuê qua SSH, mỗi GPU một bản mô hình và một phần bảng.
# Dùng: NC_SSH="ssh -p <cổng> -i <khóa> root@<địa chỉ>" s4_ssh.sh <bảng vào.parquet> <thư mục ra> "<repo@revision>"
# NC_MODULE=<module>: chạy module khác cùng giao diện (vd. narrativecast.reading.ask).
# NC_GPUS="2 3": chỉ dùng các GPU này (mặc định mọi GPU).
# Máy của người lạ: chỉ gửi mã nguồn, cấu hình và văn bản đã che; không id bài, tác giả, khóa hay token.
set -euo pipefail
IN="$1"; OUT="$2"; M="$3"; R="${NC_SSH:?cần NC_SSH} -o ConnectTimeout=20 -o ServerAliveInterval=10 -o ServerAliveCountMax=3"
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT; mkdir -p "$OUT"
uv run --locked python -c "import polars as pl, sys; d = pl.read_parquet(sys.argv[1]); d.select([c for c in ('i', 'title', 'post', 'claims', 'posts') if c in d.columns]).write_parquet(sys.argv[2])" "$IN" "$TMP/in.parquet"
ver() { uv run --locked python -c "from importlib.metadata import version as v; print(v('$1'))"; }
JOB="$({ cat "$TMP/in.parquet"; echo "$M ${NC_BITS:-}"; cat src/narrativecast/narratives/verify.py; [ -z "${NC_MODULE:-}" ] || cat "src/${NC_MODULE//.//}.py"; } | openssl md5 -r | cut -c1-12)"; NAME="$(basename "${M%@*}")"
cat > "$TMP/job.sh" <<J
set -e
export PATH="${NC_VENV:-/venv/main}/bin:\$PATH" HF_HOME="${NC_HF:-/dev/shm/hf}" HF_XET_CACHE=/dev/shm/xet HF_XET_CHUNK_CACHE_SIZE_BYTES=0 USE_HUB_KERNELS=NO PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
cd ~/nc/$JOB
[ -f ~/nc/ready ] || { { python -m pip --version > /dev/null 2>&1 && P="python -m pip" || P="uv pip"; } && \$P install -q polars==$(ver polars) transformers==$(ver transformers) accelerate bitsandbytes && touch ~/nc/ready; } # cài một lần
G=(${NC_GPUS:-\$(nvidia-smi --query-gpu=index --format=csv,noheader)}); N=\${#G[@]}
python -c "import polars as pl; d = pl.read_parquet('in.parquet'); [d.gather_every(\$N, k).write_parquet(f'in{k}.parquet') for k in range(\$N)]"
python -c "from huggingface_hub import snapshot_download as s; s('${M%@*}', revision='${M#*@}')"
pids=""; for k in \$(seq 0 \$((N - 1))); do CUDA_VISIBLE_DEVICES=\${G[\$k]} NC_BITS=${NC_BITS:-} NC_TOKENS=${NC_TOKENS:-} PYTHONPATH=src python -u -W ignore -m ${NC_MODULE:-narrativecast.narratives.verify} in\$k.parquet out\$k.parquet "${M%@*}" "${M#*@}" > gpu\$k.log 2>&1 & pids="\$pids \$!"; done
for p in \$pids; do wait \$p; done
python -c "import polars as pl; pl.concat([pl.read_parquet(f'out{k}.parquet') for k in range(\$N)]).sort('i').write_parquet('out.parquet')"
J
COPYFILE_DISABLE=1 tar czf "$TMP/in.tgz" --exclude __pycache__ -C "$PWD" src configs/default.yaml -C "$TMP" in.parquet job.sh
retry() { for n in 1 2 3 4 5; do "$@" && return 0; sleep $((n * 4)); done; return 1; }
send() { $R "mkdir -p ~/nc/$JOB && tar xzf - -C ~/nc/$JOB" < "$TMP/in.tgz"; }
retry send
# Chạy tách khỏi kết nối: mạng rớt thì máy thuê vẫn làm tiếp, gọi lại script là nối lại.
retry $R "cd ~/nc/$JOB; [ -f started ] || { touch started; nohup sh -c 'bash job.sh > job.log 2>&1 && echo ok > status || echo fail > status' > /dev/null 2>&1 < /dev/null & }"
while :; do
  sleep 10; s="$($R "cd ~/nc/$JOB; cat status 2>/dev/null || echo running; tail -qn1 gpu*.log 2>/dev/null | tr '\r' '\n' | grep 'tiến độ' | tail -n 8" 2>/dev/null)" || continue
  echo "$s"; case "$s" in ok*) break ;; fail*) $R "cd ~/nc/$JOB; tail -n 15 job.log gpu*.log; rm -f started status" || true; echo "Error: máy thuê báo lỗi"; exit 1 ;; esac
done
get() { $R "cat ~/nc/$JOB/out.parquet" > "$OUT/$NAME.parquet"; }
retry get; $R "tail -qn1 ~/nc/$JOB/gpu*.log" || true; echo "Xong: $OUT/$NAME.parquet"
