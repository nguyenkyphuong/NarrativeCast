"""Bộ gán độc lập: chấm lại H1 bằng một phép đo không dùng Qwen ở hai khâu gán (06_design.md §5).

Khâu 1: MiniLM (2021) chọn `m` câu mệnh đề gần bài nhất trong các narrative còn sống tại T.
Khâu 2: cross-encoder NLI họ DeBERTa chấm bài có kéo theo câu không; bài thuộc câu có điểm cao nhất
nếu điểm đạt ngưỡng. Mọi lựa chọn trong `CHOICE` lấy từ nhãn cặp S4 của các mẫu tune (chỉ train).

python -m narrativecast.forecast.second_opinion tune     # so mô hình, m, sàn cosine, ngưỡng
python -m narrativecast.forecast.second_opinion accept   # đo một lần trên mẫu nghiệm thu S4
python -m narrativecast.forecast.second_opinion score train|later   # chấm, chạy lại được
python -m narrativecast.forecast.second_opinion overlap  # độ trùng với bộ gán chính, chỉ train

Phần `later` (bài từ 07/2025) chỉ in tiến độ và số cặp, không in gì về điểm.
"""

from __future__ import annotations

import fcntl
import hashlib
import json
import sys
import time
from functools import cached_property
from pathlib import Path

import numpy as np
import polars as pl

from narrativecast.config import load_config
from narrativecast.embed.encode import Encoder, corpus_window, fetch, make_batches
from narrativecast.forecast import labels
from narrativecast.forecast.extra import AHEAD
from narrativecast.forecast.panel import limit_of, load
from narrativecast.narratives.build import pair_key, texts
from narrativecast.narratives.gate import votes
from narrativecast.narratives.registry import Registry
from narrativecast.narratives.space import DAY, folder

MODELS = {  # đều phát hành trước 07/2025; giấy phép MIT, MIT, Apache-2.0
    "zs_base": (
        "MoritzLaurer/deberta-v3-base-zeroshot-v2.0",
        "8e7e5af5983a0ddb1a5b45a38b129ab69e2258e8",
    ),
    "zs_large": (
        "MoritzLaurer/deberta-v3-large-zeroshot-v2.0",
        "cf44676c28ba7312e5c5f8f8d2c22b3e0c9cdae2",
    ),
    "nli_base": ("cross-encoder/nli-deberta-v3-base", "6c749ce3425cd33b46d187e45b92bbf96ee12ec7"),
}
CHOICE = {"model": "", "premise": "", "m": 0, "floor": 0.0, "limit": 0.0}
TUNE = ["tune2", "tune3", "tune4", "tune5", "tune6"]
ACCEPT = ["accept", "accept2"]
SHARD = 2048  # số cặp mỗi tệp cache
MAX_TOKENS = 512


def work(cfg: dict) -> Path:
    out = Path(cfg["paths"]["interim"]) / "s6" / "second_opinion"
    out.mkdir(parents=True, exist_ok=True)
    return out


def premise(title: str, post: str, kind: str) -> str:
    return f"{title}\n\n{post}" if kind == "title" and title else post


class Nli:
    """Log-odds của "bài kéo theo câu"."""

    def __init__(self, name: str, half: bool = True):
        import torch
        from transformers import AutoModelForSequenceClassification, AutoTokenizer

        self.torch = torch
        path = fetch(*MODELS[name])
        self.tok = AutoTokenizer.from_pretrained(path)
        dtype = torch.float16 if half else torch.float32
        net = AutoModelForSequenceClassification.from_pretrained(path, dtype=dtype)
        self.net = net.to("mps").eval()
        self.yes = {v.lower(): k for k, v in net.config.id2label.items()}["entailment"]

    def __call__(self, premises: list[str], claims: list[str], tokens: int = 8192) -> np.ndarray:
        torch = self.torch
        ids = self.tok(premises, claims, truncation="only_first", max_length=MAX_TOKENS)
        out = np.empty(len(premises))
        for rows in make_batches(np.array([len(x) for x in ids["input_ids"]]), tokens, 64):
            part = {k: [v[i] for i in rows] for k, v in ids.items()}
            batch = self.tok.pad(part, return_tensors="pt", pad_to_multiple_of=32).to("mps")
            with torch.inference_mode():
                z = self.net(**batch).logits.float().cpu()
            rest = [k for k in range(z.shape[1]) if k != self.yes]
            out[rows] = (z[:, self.yes] - torch.logsumexp(z[:, rest], 1)).numpy()
        if not np.isfinite(out).all():
            raise ValueError("điểm NLI hỏng")
        return out


# ---------------------------------------------------------------- mẫu đã có nhãn của S4


def labelled(cfg: dict, names: list[str]) -> pl.DataFrame:
    """Cặp (bài, câu) có nhãn, câu đúng như người chấm đã thấy; `y` là khẳng định (S) hay không."""
    parts = []
    for name in names:
        out = folder(cfg) / f"{name}_match"
        lines = [x for f in sorted(out.glob("batch_*.jsonl")) for x in f.read_text().splitlines()]
        shown = pl.DataFrame([json.loads(x) for x in lines])
        rows = pl.read_parquet(out / "sample.parquet").with_columns(pl.col("i").cast(pl.Int64))
        rows = rows.join(shown, on="i").join(votes(out)[0].select("i", "label"), on="i")
        parts.append(rows.with_columns(sample=pl.lit(name)))
    got = pl.concat(parts).drop_nulls("label")
    if got["t"].max() >= cfg["data"]["dev_end_epoch"]:
        raise ValueError("mẫu có nhãn vượt giai đoạn phát triển")
    got = got.with_columns(y=pl.col("label") == "S")
    return got.unique(["post_id", "claim"], keep="last", maintain_order=True)


def sample_scores(cfg: dict, name: str, kind: str, rows: pl.DataFrame, tag: str) -> np.ndarray:
    """Điểm của một phương án trên mẫu có nhãn, lưu theo cặp."""
    path = work(cfg) / f"sample_{tag}_{name}_{kind}.parquet"
    keys = [pair_key(c, p) for c, p in rows.select("claim", "post_id").iter_rows()]
    if path.exists():
        d = pl.read_parquet(path)
        have = dict(zip(d["pair"], d["odds"], strict=True))
        if set(keys) <= set(have):
            return np.array([have[k] for k in keys])
    text = texts(cfg, set(rows["post_id"]), cfg["data"]["dev_end_epoch"])
    odds = Nli(name)([premise(*text[p], kind) for p in rows["post_id"]], rows["claim"].to_list())
    pl.DataFrame({"pair": keys, "odds": odds}).write_parquet(path)
    return odds
