#!/usr/bin/env bash
# Chấm cặp bài–mệnh đề (hoặc đặt câu) trên Kaggle (hai GPU T4, miễn phí). Dataset và kernel riêng tư.
# Dùng: s4_kaggle.sh push <bảng vào.parquet> "<repo@revision ...>" | status | pull <thư mục ra>
# Chỉ gửi mã nguồn, cấu hình và bảng vào không có id bài hay tác giả.
set -euo pipefail
K() { uvx kaggle "$@"; }
SLUG="${NC_SLUG:-nc-verify}"; KERNEL="data/interim/s4/kaggle_$SLUG"  # NC_SLUG khác để chạy hai lượt cùng lúc
USER_NAME="$(K config view | sed -n 's/^- username: //p')"
[ -n "$USER_NAME" ] && [ "$USER_NAME" != None ] || { echo "Error: chưa đăng nhập Kaggle"; exit 1; }
case "${1:?push|status|pull}" in
status) K kernels status "$USER_NAME/$SLUG"; exit ;;
pull)
  OUT="${2:?thư mục ra}"; T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
  K kernels output "$USER_NAME/$SLUG" -p "$T" -o > /dev/null
  B="$(cat "$T/bundle.txt")"; [ -n "$B" ] && grep -qF "$B" "$KERNEL/job.py" || { echo "Error: kết quả của lượt khác"; exit 1; }
  mkdir -p "$OUT"; cp "$T"/*.parquet "$OUT/"; ls "$OUT"; exit ;;
push) IN="${2:?bảng vào}"; MODELS="${3:?repo@revision}" ;;
*) echo "Error: lệnh lạ $1"; exit 2 ;;
esac
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
mkdir -p "$TMP/data" "$KERNEL"
uv run --locked python -c "import polars as pl, sys; d = pl.read_parquet(sys.argv[1]); d.select([c for c in ('i', 'title', 'post', 'claims', 'posts') if c in d.columns]).write_parquet(sys.argv[2])" "$IN" "$TMP/in.parquet"
COPYFILE_DISABLE=1 tar cf "$TMP/job.bin" --exclude __pycache__ -C "$PWD" src configs/default.yaml -C "$TMP" in.parquet
MD5="$(openssl md5 -r "$TMP/job.bin" | cut -d' ' -f1)"; mv "$TMP/job.bin" "$TMP/data/verify_$MD5.bin"
ver() { uv run --locked python -c "from importlib.metadata import version as v; print(v('$1'))"; }
cat > "$KERNEL/job.py" <<PY
import hashlib, os, shutil, subprocess, sys
from pathlib import Path
f = next(Path("/kaggle/input").rglob("verify_$MD5.bin"))
assert hashlib.md5(f.read_bytes()).hexdigest() == "$MD5"
work = Path("/tmp/nc"); work.mkdir()
subprocess.run(["tar", "xf", str(f), "-C", str(work)], check=True)
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "polars==$(ver polars)", "transformers==$(ver transformers)", "accelerate", "bitsandbytes"], check=True)
Path("/kaggle/working/bundle.txt").write_text("$MD5")
bad = []
# NC_PARTS=1: một mô hình chia trên hai T4 (cho 32B). Mặc định mỗi T4 giữ một bản mô hình và chấm một nửa bảng: nhanh gấp đôi so với chia một mô hình ra hai máy.
split = """import polars as pl
d = pl.read_parquet("in.parquet")
for k in range(${NC_PARTS:-2}): d.gather_every(${NC_PARTS:-2}, k).write_parquet(f"in{k}.parquet")"""
subprocess.run([sys.executable, "-c", split], cwd=work, check=True)
for m in "$MODELS".split():
    repo, rev = m.split("@")
    name = repo.split("/")[-1]
    env = os.environ | {"PYTHONPATH": "src", "NC_BITS": "${NC_BITS:-}", "NC_TOKENS": "${NC_TOKENS:-}"}
    cmd = [sys.executable, "-u", "-W", "ignore", "-m", "narrativecast.narratives.verify"]
    jobs = [subprocess.Popen([*cmd, f"in{k}.parquet", f"out{k}.parquet", repo, rev], cwd=work, env=env | {"XDG_DATA_HOME": f"/tmp/share{k}", "PYTORCH_CUDA_ALLOC_CONF": "expandable_segments:True", "CUDA_VISIBLE_DEVICES": str(k) if ${NC_PARTS:-2} == 2 else "0,1"}) for k in range(${NC_PARTS:-2})]
    ends = [j.wait() for j in jobs]
    for k in range(len(jobs)):  # giữ phần đã xong dù phần kia hỏng
        if (work / f"out{k}.parquet").exists():
            shutil.copy(work / f"out{k}.parquet", f"/kaggle/working/part{k}_{name}.parquet")
    if any(ends):
        bad.append(repo)
        continue
    join = f"import polars as pl; pl.concat([pl.read_parquet(f'out{{k}}.parquet') for k in range(${NC_PARTS:-2})]).sort('i').write_parquet('/kaggle/working/{name}.parquet')"
    subprocess.run([sys.executable, "-c", join], cwd=work, check=True)
print("XONG", bad, flush=True)
if bad: raise SystemExit(1)
PY
echo "{\"title\": \"$SLUG-input\", \"id\": \"$USER_NAME/$SLUG-input\", \"licenses\": [{\"name\": \"other\"}]}" > "$TMP/data/dataset-metadata.json"
echo "{\"id\": \"$USER_NAME/$SLUG\", \"title\": \"$SLUG\", \"code_file\": \"job.py\", \"language\": \"python\", \"kernel_type\": \"script\", \"is_private\": \"true\", \"enable_gpu\": \"true\", \"enable_internet\": \"true\", \"machine_shape\": \"NvidiaTeslaT4\", \"dataset_sources\": [\"$USER_NAME/$SLUG-input\"]}" > "$KERNEL/kernel-metadata.json"
if K datasets status "$USER_NAME/$SLUG-input" >/dev/null 2>&1; then K datasets version -p "$TMP/data" -m "$MD5"; else K datasets create -p "$TMP/data"; fi
for _ in $(seq 60); do K datasets files "$USER_NAME/$SLUG-input" 2>/dev/null | grep -q "verify_$MD5.bin" && break; sleep 5; done
K kernels push -p "$KERNEL" --accelerator NvidiaTeslaT4
