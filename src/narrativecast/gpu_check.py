"""Phép thử nhỏ cho đường chạy GPU: không phải một bước của pipeline, không sinh kết quả nghiên cứu.

    python -m narrativecast.gpu_check sample   # trên máy: rút mẫu, chỉ giữ id và text
    python -m narrativecast.gpu_check run      # trên máy hoặc Colab: embedding, có checkpoint

Cũng là khuôn mẫu cho các bước GPU sau này: ghi file .tmp rồi đổi tên (bản đồng bộ không bao giờ lấy
phải file dở), checkpoint nằm trong `checkpoints/`, tên có dấu vân tay của dữ liệu và mô hình.
"""

from __future__ import annotations

import argparse
import hashlib
import time

import numpy as np
import polars as pl

from narrativecast.config import load_config
from narrativecast.device import half_on_gpu, pick_device, write_run_info
from narrativecast.seed import seed_everything


def sample(cfg: dict, rows: int) -> None:
    """Rút mẫu từ giai đoạn phát triển (không đụng tới validation/test)."""
    folder = cfg["paths"]["interim"] / "gpu_check" / "input"
    folder.mkdir(parents=True, exist_ok=True)
    df = pl.read_parquet(cfg["paths"]["processed"] / "topic.parquet", columns=["id", "t", "text"])
    t = pl.col("t")
    if df.schema["t"].is_temporal():
        t = t.dt.epoch("s")
    df = df.filter(t < cfg["data"]["dev_end_epoch"], pl.col("text").str.len_chars() > 0)
    df = df.sample(min(rows, len(df)), seed=cfg["seed"]).sort("id").select("id", "text")
    df.write_parquet(folder / "sample.parquet")
    print(f"{len(df)} văn bản -> {folder / 'sample.parquet'}")


def run(cfg: dict, part_size: int, pause: float, output: str) -> None:
    from sentence_transformers import SentenceTransformer

    root = cfg["paths"]["interim"] / "gpu_check"
    out = root / output
    parts = out / "checkpoints"
    parts.mkdir(parents=True, exist_ok=True)
    seed_everything(cfg["seed"])
    texts = pl.read_parquet(root / "input" / "sample.parquet")["text"].to_list()
    spec = cfg["topic"]["models"]["small"]
    key = "\x1f".join([spec["base"], spec["revision"], str(part_size), *texts])
    fp = hashlib.sha256(key.encode()).hexdigest()[:12]

    device = pick_device()
    model = SentenceTransformer(spec["base"], revision=spec["revision"], device=device)
    model.max_seq_length = spec["max_length"]
    half_on_gpu(model)
    started, files, reused = time.time(), [], 0
    for i, s in enumerate(range(0, len(texts), part_size)):
        path = parts / f"{fp}-{i:04d}.npy"
        files.append(path)
        if path.exists():
            reused += 1
            print(f"phần {i}: dùng lại checkpoint", flush=True)
            continue
        vec = model.encode(texts[s : s + part_size], batch_size=64, normalize_embeddings=True)
        tmp = path.with_suffix(".tmp")
        with tmp.open("wb") as f:
            np.save(f, vec.astype(np.float32))
        tmp.replace(path)
        print(f"phần {i}: xong {len(vec)} văn bản", flush=True)
        time.sleep(pause)
    full = np.concatenate([np.load(f) for f in files])
    assert full.shape[0] == len(texts) and np.isfinite(full).all()
    tmp = out / "embeddings.tmp"
    with tmp.open("wb") as f:
        np.save(f, full)
    tmp.replace(out / "embeddings.npy")
    info = write_run_info(
        out / "run_info.json",
        cfg["seed"],
        device,
        model=spec["base"],
        revision=spec["revision"],
        shape=list(full.shape),
        parts=len(files),
        parts_reused=reused,
        seconds=round(time.time() - started, 1),
    )
    print(info)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=["sample", "run"])
    p.add_argument("--rows", type=int, default=2000)
    p.add_argument("--part-size", type=int, default=250)
    p.add_argument(
        "--pause", type=float, default=0, help="nghỉ sau mỗi phần, để thử ngắt giữa chừng"
    )
    p.add_argument("--output", default="output", help="tên thư mục kết quả, để so các thiết bị")
    a = p.parse_args()
    cfg = load_config()
    if a.action == "sample":
        sample(cfg, a.rows)
    else:
        run(cfg, a.part_size, a.pause, a.output)


if __name__ == "__main__":
    main()
