"""Vòng lọc hẹp: bộ phân loại "văn bản có nói về việc dùng AI để làm phần mềm không?".

Mô hình nền phát hành năm 2021 và chỉ học nhãn của bài đăng trước origin train đầu tiên
(04/2023), nên quyết định chọn mẫu không bao giờ dùng thông tin sau origin. Chỉ lọc chủ đề; xác suất
của nó không được dùng làm đặc trưng dự báo.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import polars as pl
import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

from narrativecast.config import ROOT, load_config
from narrativecast.seed import seed_everything


def device() -> str:
    return "mps" if torch.backends.mps.is_available() else "cpu"


def encode(tokenizer, df: pl.DataFrame, max_length: int):
    """Cặp (lời tác giả, ngữ cảnh). Phần cắt giống hệt phần người gán nhãn nhìn thấy."""
    own = df["own"].str.slice(0, 1200).to_list()
    context = df.select(
        pl.concat_str(
            pl.col("root_title").str.slice(0, 200),
            pl.col("parent_text").str.slice(0, 350),
            separator=" | ",
        )
    ).to_series()
    return tokenizer(own, context.to_list(), truncation="longest_first", max_length=max_length)


def batches(enc, order: np.ndarray, size: int, tokenizer):
    for s in range(0, len(order), size):
        idx = order[s : s + size]
        part = {k: [enc[k][i] for i in idx] for k in ("input_ids", "attention_mask")}
        yield idx, tokenizer.pad(part, return_tensors="pt", pad_to_multiple_of=32)


def predict(model, tokenizer, df: pl.DataFrame, max_length: int, size: int = 128) -> np.ndarray:
    """Điểm logit đúng chủ đề; xếp theo độ dài để ít phần đệm."""
    model.eval()
    out = np.empty(len(df), dtype=np.float32)
    for s in range(0, len(df), 20_000):
        enc = encode(tokenizer, df[s : s + 20_000], max_length)
        order = np.argsort([len(x) for x in enc["input_ids"]], kind="stable")
        with torch.inference_mode():
            for idx, b in batches(enc, order, size, tokenizer):
                logits = model(**b.to(model.device)).logits.float()
                out[s + idx] = (logits[:, 1] - logits[:, 0]).cpu().numpy()
    return out


def fine_tune(df: pl.DataFrame, y: np.ndarray, params: dict, seed: int):
    """Tinh chỉnh mô hình nền trên nhãn đã cho; trả về (model, tokenizer)."""
    rng = seed_everything(seed)
    torch.manual_seed(seed)
    tokenizer = AutoTokenizer.from_pretrained(params["base"], revision=params["revision"])
    model = AutoModelForSequenceClassification.from_pretrained(
        params["base"], revision=params["revision"], num_labels=2
    ).to(device())
    enc = encode(tokenizer, df, params["max_length"])
    size, epochs = params["batch_size"], params["epochs"]
    steps = epochs * int(np.ceil(len(df) / size))
    opt = torch.optim.AdamW(model.parameters(), lr=params["lr"], weight_decay=0.01)
    warm = max(1, steps // 10)
    sched = torch.optim.lr_scheduler.LambdaLR(
        opt, lambda i: min((i + 1) / warm, max(0.0, (steps - i) / (steps - warm)))
    )
    target = torch.tensor(y, dtype=torch.long)
    model.train()
    for _ in range(epochs):
        for idx, b in batches(enc, rng.permutation(len(df)), size, tokenizer):
            loss = torch.nn.functional.cross_entropy(
                model(**b.to(model.device)).logits, target[idx].to(model.device)
            )
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step()
            sched.step()
            opt.zero_grad()
    return model, tokenizer


def load_training(cfg: dict) -> pl.DataFrame:
    """Nhãn đã commit (chỉ id, nhãn, trọng số) ghép với văn bản ứng viên trên máy."""
    labels = pl.read_csv(ROOT / cfg["topic"]["labels"])
    texts = (
        pl.scan_parquet(cfg["paths"]["interim"] / "candidates" / "*.parquet")
        .filter(pl.col("id").is_in(labels["id"].implode()))
        .collect()
    )
    df = labels.join(texts, on="id").sort("id")
    if len(df) != len(labels):
        raise ValueError(f"Thiếu {len(labels) - len(df)} bài đã gán nhãn trong tập ứng viên")
    return df


def run_train() -> None:
    cfg = load_config()
    params = cfg["topic"]
    df = load_training(cfg)
    if df["t"].max() >= params["label_end_epoch"]:
        raise ValueError("Nhãn huấn luyện phải đăng trước origin train đầu tiên")
    held = (df["root"] % 10 == 0).to_numpy()  # tách theo thread để không lộ ngữ cảnh chung
    train, test = df.filter(~held), df.filter(held)
    model, tokenizer = fine_tune(train, train["y"].to_numpy(), params, cfg["seed"])
    p = predict(model.half(), tokenizer, test, params["max_length"])
    info = pick_threshold(
        test["y"].to_numpy(), p, test["weight"].to_numpy(), params["target_precision"]
    )
    info |= {"n_train": len(train), "n_held": len(test)}
    out = cfg["paths"]["interim"] / "topic_model"
    model.float().save_pretrained(out)
    tokenizer.save_pretrained(out)
    (out / "train_info.json").write_text(json.dumps(info))
    test.select("id", "y", "weight", p=pl.Series(p)).write_csv(out / "held.csv")
    print(info, flush=True)


def pick_threshold(y: np.ndarray, p: np.ndarray, w: np.ndarray, target: float) -> dict:
    """Ngưỡng thấp nhất mà từ đó precision có trọng số đạt `target` (lấy recall cao nhất)."""
    order = np.argsort(-p, kind="stable")
    hit, all_ = np.cumsum((y * w)[order]), np.cumsum(w[order])
    precision, recall = hit / all_, hit / (y * w).sum()
    ap = float(np.sum(np.diff(recall, prepend=0) * precision))
    # Bỏ vài điểm đầu, nơi precision ước lượng từ quá ít bài.
    ok = np.flatnonzero((precision >= target) & (np.arange(len(p)) >= min(50, len(p) - 1)))
    if not len(ok):
        raise ValueError("Không ngưỡng nào đạt precision yêu cầu")
    i = ok[-1]
    return {
        "threshold": float(p[order][i]),
        "held_precision": float(precision[i]),
        "held_recall": float(recall[i]),
        "held_ap": ap,
    }


def load_threshold(cfg: dict) -> float:
    return json.loads((cfg["paths"]["interim"] / "topic_model" / "train_info.json").read_text())[
        "threshold"
    ]


def run_score() -> None:
    """Chấm mọi file ứng viên; bỏ qua file đã chấm."""
    cfg = load_config()
    root = Path(cfg["paths"]["interim"])
    out = root / "topic_scores"
    out.mkdir(exist_ok=True)
    tokenizer = AutoTokenizer.from_pretrained(root / "topic_model")
    model = AutoModelForSequenceClassification.from_pretrained(root / "topic_model")
    model = model.to(device()).half()
    for f in sorted((root / "candidates").glob("*.parquet")):
        if (out / f.name).exists():
            continue
        df = pl.read_parquet(f, columns=["id", "own", "parent_text", "root_title"])
        p = predict(model, tokenizer, df, cfg["topic"]["max_length"])
        df.select("id", topic_score=pl.Series(p)).write_parquet(out / f.name)
        print(f.stem, len(df), flush=True)


if __name__ == "__main__":
    import sys

    {"train": run_train, "score": run_score}[sys.argv[1]]()
