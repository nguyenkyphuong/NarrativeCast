"""Vòng lọc hẹp: bộ phân loại "văn bản có nói về việc dùng AI để làm phần mềm không?".

Cách nói về AI đổi nhanh, nên mô hình được cập nhật theo kỳ: bài của kỳ bắt đầu lúc S được chấm bởi
mô hình chỉ học nhãn của các bài đăng TRƯỚC S (quý 1/2023 là kỳ khởi động, không có origin nào).
Mô hình nền phát hành năm 2021. Vì vậy khâu chọn mẫu không bao giờ dùng thông tin sau origin.

Hai tầng: MiniLM chấm mọi ứng viên; bài nào chưa bị loại hẳn thì DistilRoBERTa chấm thêm. Tổng hai
điểm được hiệu chuẩn thành xác suất riêng cho từng kỳ, rồi mọi kỳ dùng CHUNG một ngưỡng xác suất, để
mức lọc không nhảy bậc giữa các kỳ. Xác suất này chỉ để lọc, không được dùng làm đặc trưng dự báo.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import polars as pl
import torch
from sklearn.linear_model import LogisticRegression
from transformers import AutoModelForSequenceClassification, AutoTokenizer

from narrativecast.config import ROOT, load_config
from narrativecast.data.candidates import month_epoch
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


def fine_tune(df: pl.DataFrame, params: dict, seed: int, start: Path | None = None):
    """Tinh chỉnh trên cột y, từ mô hình nền hoặc từ mô hình kỳ trước (`start`)."""
    rng = seed_everything(seed)
    torch.manual_seed(seed)
    source = {"pretrained_model_name_or_path": params["base"], "revision": params["revision"]}
    if start is not None:
        source = {"pretrained_model_name_or_path": start}
    tokenizer = AutoTokenizer.from_pretrained(**source)
    model = AutoModelForSequenceClassification.from_pretrained(**source, num_labels=2)
    model = model.to(device())
    enc = encode(tokenizer, df, params["max_length"])
    size = params["batch_size"]
    epochs, lr = params["epochs"], params["lr"]
    if start is not None:
        epochs, lr = params["update_epochs"], params["update_lr"]
    steps = epochs * int(np.ceil(len(df) / size))
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=0.01)
    warm = max(1, steps // 10)
    sched = torch.optim.lr_scheduler.LambdaLR(
        opt, lambda i: min((i + 1) / warm, max(0.0, (steps - i) / (steps - warm)))
    )
    target = torch.tensor(df["y"].to_numpy(), dtype=torch.long)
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


def split_labels(df: pl.DataFrame, start: int, previous: int, replay: int, seed: int):
    """Chia nhãn cho mô hình của kỳ bắt đầu lúc `start`, chỉ từ các bài đăng trước đó.

    Trả về (train, held). Nhãn mới thuộc kỳ liền trước [previous, start); train thêm tối đa
    `replay` lần nhãn cũ để không quên. Mỗi thread luôn nằm ở cùng một phía qua mọi kỳ. `held` gồm
    nhãn giữ lại của 24 tháng gần nhất, đủ nhiều để đặt ngưỡng mà vẫn sát cách nói hiện tại.
    """
    past = df.filter(pl.col("t") < start)
    is_held = pl.col("root") % 4 == 0
    recent = past.filter(pl.col("t") >= previous)
    old = past.filter((pl.col("t") < previous) & ~is_held)
    fresh = recent.filter(~is_held)
    old = old.sample(min(len(old), replay * len(fresh)), seed=seed)
    held = past.filter(is_held & (pl.col("t") >= start - 730 * 86_400))
    return pl.concat([fresh, old]).sort("id"), held


def run_train() -> None:
    """Huấn luyện lần lượt từng kỳ (kỳ sau tiếp nối kỳ trước), rồi hiệu chuẩn."""
    cfg = load_config()
    params, seed = cfg["topic"], cfg["seed"]
    df = load_training(cfg)
    root = cfg["paths"]["interim"] / "topic_model"
    starts = [cfg["data"]["start_epoch"], *(month_epoch(m) for m in params["periods"])]
    for name, spec in params["models"].items():
        spec = params | spec
        before = None
        for i, month in enumerate(params["periods"]):
            out = root / month / name
            if not (out / "held.csv").exists():
                train, held = split_labels(df, starts[i + 1], starts[i], params["replay"], seed)
                model, tokenizer = fine_tune(train, spec, seed, before)
                p = predict(model.half(), tokenizer, held, spec["max_length"])
                model.float().save_pretrained(out)
                tokenizer.save_pretrained(out)
                held.select("id", "y", "weight", p=pl.Series(p)).write_csv(out / "held.csv")
                print(name, month, len(train), len(held), flush=True)
            before = out
    run_calibrate(cfg)


def run_calibrate(cfg: dict) -> None:
    """Ngưỡng xác suất chung lấy ở kỳ đầu; mỗi kỳ có đường hiệu chuẩn riêng từ nhãn quá khứ."""
    params = cfg["topic"]
    limit, info = None, {}
    for month in params["periods"]:
        folder = cfg["paths"]["interim"] / "topic_model" / month
        small, big = (pl.read_csv(folder / m / "held.csv") for m in params["models"])
        held = small.join(big.select("id", big="p"), on="id")
        y, w = held["y"].to_numpy(), held["weight"].to_numpy()
        total = (held["p"] + held["big"]).to_numpy()
        first = calibrate(y, held["p"].to_numpy(), w)
        # Chỉ hiệu chuẩn tổng điểm trên các bài thật sự tới được tầng hai.
        passed = apply_calibration(held["p"].to_numpy(), first) >= params["min_first"]
        both = calibrate(y[passed], total[passed], w[passed])
        prob = np.where(passed, apply_calibration(total, both), 0.0)
        if limit is None:
            limit = pick_threshold(y, prob, w, params["target_precision"])["threshold"]
        kept = prob >= limit
        info[month] = {
            "small": first,
            "sum": both,
            "limit": limit,
            "held_precision": float((y * w)[kept].sum() / w[kept].sum()),
            "held_recall": float((y * w)[kept].sum() / (y * w).sum()),
            "held_ap": pick_threshold(y, prob, w, 0.0)["held_ap"],
            "n_held": len(held),
        }
        print(month, {k: v for k, v in info[month].items() if k.startswith("held")}, flush=True)
    path = cfg["paths"]["interim"] / "topic_model" / "calibration.json"
    path.write_text(json.dumps(info, indent=1))


def calibrate(y: np.ndarray, score: np.ndarray, w: np.ndarray) -> list[float]:
    """Hiệu chuẩn Platt có trọng số: xác suất = sigmoid(a * score + b)."""
    fit = LogisticRegression().fit(score[:, None], y, sample_weight=w / w.mean())
    return [float(fit.coef_[0, 0]), float(fit.intercept_[0])]


def apply_calibration(score: np.ndarray, ab: list[float]) -> np.ndarray:
    return 1 / (1 + np.exp(-(ab[0] * score + ab[1])))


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


def period_of(month: str, periods: list[str]) -> str:
    """Kỳ chấm cho một tháng; các tháng khởi động dùng mô hình đầu tiên."""
    return max((p for p in periods if p <= month), default=periods[0])


def load_model(folder: Path):
    model = AutoModelForSequenceClassification.from_pretrained(folder).to(device()).half()
    return model, AutoTokenizer.from_pretrained(folder)


def run_score() -> None:
    """Chấm mọi file ứng viên; bỏ qua file đã chấm đúng các bài đó."""
    cfg = load_config()
    params, root = cfg["topic"], cfg["paths"]["interim"]
    out = root / "topic_scores"
    out.mkdir(exist_ok=True)
    info = json.loads((root / "topic_model" / "calibration.json").read_text())
    loaded, models = None, {}
    for f in sorted((root / "candidates").glob("*.parquet")):
        period = period_of(f.stem, params["periods"])
        cal = info[period]
        df = pl.read_parquet(f, columns=["id", "own", "parent_text", "root_title"])
        done = out / f.name
        if done.exists() and pl.read_parquet(done, columns=["id"])["id"].equals(df["id"]):
            continue
        if loaded != period:
            names = params["models"]
            models = {n: load_model(root / "topic_model" / period / n) for n in names}
            loaded = period
        score = predict(*models["small"], df, params["models"]["small"]["max_length"])
        passed = np.flatnonzero(apply_calibration(score, cal["small"]) >= params["min_first"])
        big = predict(*models["big"], df[passed], params["models"]["big"]["max_length"], 64)
        prob = np.zeros(len(df))
        prob[passed] = apply_calibration(score[passed] + big, cal["sum"])
        kept = prob >= cal["limit"]
        df.select("id", topic_score=pl.Series(prob), kept=pl.Series(kept)).write_parquet(done)
        print(f.stem, period, len(df), len(passed), int(kept.sum()), flush=True)


if __name__ == "__main__":
    import sys

    {"train": run_train, "score": run_score}[sys.argv[1]]()
