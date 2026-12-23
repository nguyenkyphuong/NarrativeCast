"""Vòng lọc hẹp: bộ phân loại "văn bản có nói về việc dùng AI để làm phần mềm không?".

Cách nói về AI đổi nhanh, nên mô hình được cập nhật theo kỳ: bài của kỳ bắt đầu lúc S được chấm bởi
mô hình chỉ học nhãn của các bài đăng TRƯỚC S (quý 1/2023 là kỳ khởi động, không có origin nào).
Mô hình nền phát hành trước 2023. Vì vậy khâu chọn mẫu không bao giờ dùng thông tin sau origin.

Mỗi bài được chấm bởi ba mô hình ngôn ngữ đã tinh chỉnh và một bộ TF-IDF. Hồi quy logistic học trên
nhãn giữ lại của quá khứ ghép bốn điểm thành xác suất riêng cho từng kỳ, rồi mọi kỳ dùng CHUNG một
ngưỡng xác suất. Xác suất này chỉ để lọc, không được dùng làm đặc trưng dự báo.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import joblib
import numpy as np
import polars as pl
import torch
from scipy.sparse import hstack
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score
from transformers import AutoModelForSequenceClassification, AutoTokenizer

from narrativecast.config import ROOT, load_config
from narrativecast.data.candidates import CODE, EVIDENCE, month_epoch
from narrativecast.seed import seed_everything


def device() -> str:
    if torch.cuda.is_available():
        return "cuda"
    return "mps" if torch.backends.mps.is_available() else "cpu"


def visible(df: pl.DataFrame) -> tuple[list[str], list[str]]:
    """Phần văn bản được đọc: (lời tác giả, tiêu đề thread | bài cha)."""
    context = df.select(
        pl.concat_str(
            pl.col("root_title").str.slice(0, 200),
            pl.col("parent_text").str.slice(0, 350),
            separator=" | ",
        )
    ).to_series()
    return df["own"].str.slice(0, 1200).to_list(), context.to_list()


def encode(tokenizer, df: pl.DataFrame, max_length: int):
    """Cặp (lời tác giả, ngữ cảnh). Phần cắt giống hệt phần người gán nhãn nhìn thấy."""
    return tokenizer(*visible(df), truncation="longest_first", max_length=max_length)


def input_hash(df: pl.DataFrame) -> pl.Series:
    """Mã băm đúng phần văn bản mô hình đọc (sau khi cắt), để biết khi nào phải chấm lại."""
    parts = df.select(
        pl.col("own").str.slice(0, 1200),
        pl.col("root_title").str.slice(0, 200),
        pl.col("parent_text").str.slice(0, 350),
    ).rows()
    digest = [hashlib.sha1("\x1f".join(r).encode()).hexdigest()[:16] for r in parts]
    return pl.Series("h", digest)


def fingerprint(*parts) -> str:
    """Dấu vân tay của mọi thứ quyết định một mô hình: nhãn, văn bản, tham số, mô hình trước."""
    h = hashlib.sha256()
    for part in parts:
        if isinstance(part, pl.DataFrame):
            h.update(part.write_csv().encode())
        else:
            h.update(json.dumps(part, sort_keys=True, default=str).encode())
    return h.hexdigest()[:20]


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
    model = AutoModelForSequenceClassification.from_pretrained(
        **source, num_labels=2, dtype=torch.float32
    ).to(device())
    if params.get("checkpointing"):  # tính lại kích hoạt để đỡ bộ nhớ; kết quả không đổi
        model.gradient_checkpointing_enable({"use_reentrant": False})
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
    cuda = device() == "cuda"  # trên GPU rời: độ chính xác hỗn hợp cho nhanh
    scaler = torch.amp.GradScaler(enabled=cuda)
    model.train()
    for _ in range(epochs):
        for idx, b in batches(enc, rng.permutation(len(df)), size, tokenizer):
            with torch.autocast("cuda", dtype=torch.float16, enabled=cuda):
                logits = model(**b.to(model.device)).logits
            loss = torch.nn.functional.cross_entropy(logits.float(), target[idx].to(model.device))
            scaler.scale(loss).backward()
            scaler.unscale_(opt)
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            scaler.step(opt)
            scaler.update()
            sched.step()
            opt.zero_grad()
    return model, tokenizer


class Tfidf:
    """Hồi quy logistic trên TF-IDF: từ của lời tác giả, từ của ngữ cảnh, cụm ký tự của tác giả."""

    def __init__(self, params: dict):
        word = dict(ngram_range=(1, 2), min_df=3, sublinear_tf=True)
        char = dict(analyzer="char_wb", ngram_range=(3, 5), min_df=5, sublinear_tf=True)
        self.vectors = [
            TfidfVectorizer(**word),
            TfidfVectorizer(**word),
            TfidfVectorizer(**char, max_features=params["max_chars"]),
        ]
        self.model = LogisticRegression(C=params["C"], max_iter=3000)

    def fit(self, df: pl.DataFrame, weight: np.ndarray) -> Tfidf:
        own, context = visible(df)
        x = [v.fit_transform(t) for v, t in zip(self.vectors, (own, context, own), strict=True)]
        self.model.fit(hstack(x).tocsr(), df["y"].to_numpy(), sample_weight=weight)
        return self

    def predict(self, df: pl.DataFrame) -> np.ndarray:
        own, context = visible(df)
        x = [v.transform(t) for v, t in zip(self.vectors, (own, context, own), strict=True)]
        return self.model.decision_function(hstack(x).tocsr())


def predict_tfidf(model: Tfidf, df: pl.DataFrame, size: int = 4_000) -> np.ndarray:
    parts = [df[s : s + size] for s in range(0, len(df), size)]
    if len(parts) < 3:
        return model.predict(df)
    out = joblib.Parallel(n_jobs=-1)(joblib.delayed(model.predict)(d) for d in parts)
    return np.concatenate(out)


def cells(df: pl.LazyFrame | pl.DataFrame, starts: list[int]):
    """Ô tổng thể của mỗi ứng viên: kỳ đăng × chỉ qua vòng từ khóa nhờ nhóm từ TECH hay không."""
    period = pl.sum_horizontal((pl.col("t") >= s).cast(pl.Int32) for s in starts[1:])
    return df.with_columns(period=period, tech_only=~EVIDENCE.str.contains(CODE))


def poststratify(labels: pl.DataFrame, population: pl.DataFrame) -> pl.Series:
    """Chỉnh trọng số để tổng trọng số nhãn trong mỗi ô bằng số ứng viên thật của ô.

    Các đợt gán nhãn có khung mẫu chồng nhau, nên cộng nguyên trọng số làm ô được gán nhiều đợt
    nặng hơn thực tế. Mỗi ô nằm gọn trong một kỳ, nên trọng số không dùng số đếm của kỳ sau.
    """
    key = ["period", "tech_only"]
    total = pl.col("weight").sum().over(key)
    df = labels.join(population, on=key, how="left", maintain_order="left")
    if df["n"].null_count():
        raise ValueError("Có nhãn nằm ngoài mọi ô tổng thể")
    return df.select((pl.col("weight") * pl.col("n") / total).alias("fit_weight")).to_series()


def run_weights() -> None:
    """Tính cột fit_weight của file nhãn; chạy lại mỗi khi đổi nhãn hoặc tập ứng viên."""
    cfg = load_config()
    path = ROOT / cfg["topic"]["labels"]
    starts = [cfg["data"]["start_epoch"], *(month_epoch(m) for m in cfg["topic"]["periods"])]
    parts = [
        cells(pl.scan_parquet(f), starts).select("id", "period", "tech_only").collect()
        for f in sorted((cfg["paths"]["interim"] / "candidates").glob("*.parquet"))
    ]
    every = pl.concat(parts)
    population = every.group_by("period", "tech_only").agg(n=pl.len())
    labels = pl.read_csv(path).join(every, on="id", how="left", maintain_order="left")
    weight = poststratify(labels, population)
    show = labels.group_by("period", "tech_only").agg(pl.len(), pl.col("weight").sum())
    print(show.join(population, on=["period", "tech_only"]).sort("period", "tech_only"))
    pl.read_csv(path).with_columns(weight.round(4)).write_csv(path)


def load_training(cfg: dict) -> pl.DataFrame:
    """Nhãn đã commit (chỉ id, nhãn, trọng số) ghép với văn bản ứng viên trên máy."""
    labels = pl.read_csv(ROOT / cfg["topic"]["labels"])
    texts = (
        pl.scan_parquet(cfg["paths"]["interim"] / "candidates" / "*.parquet")
        .filter(pl.col("id").is_in(labels["id"].implode()))
        .collect()
    )
    df = labels.with_columns(weight="fit_weight").join(texts, on="id").sort("id")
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


def run_train(only: str = "") -> None:
    """Huấn luyện lần lượt từng kỳ (kỳ sau tiếp nối kỳ trước), rồi học cách ghép điểm.

    `only` (tên cách nhau bằng dấu phẩy) chỉ huấn luyện vài thành phần, để chia cho nhiều GPU; khi
    đó phải chạy `topic calibrate` sau khi mọi thành phần xong.

    Mô hình đã có chỉ được dùng lại khi dấu vân tay (nhãn, văn bản, tham số, mô hình kỳ trước)
    khớp; đổi bất cứ thứ gì thì kỳ đó và mọi kỳ sau được huấn luyện lại.
    """
    cfg = load_config()
    params, seed = cfg["topic"], cfg["seed"]
    df = load_training(cfg)
    df = df.with_columns(input_hash(df))
    root = cfg["paths"]["interim"] / "topic_model"
    starts = [cfg["data"]["start_epoch"], *(month_epoch(m) for m in params["periods"])]
    keys = ["y", "weight", "h"]
    shared = {k: params[k] for k in ("batch_size", "update_epochs")}
    chosen = only.split(",") if only else members(params)
    for name, spec in params["models"].items():
        if name not in chosen:
            continue
        spec = shared | spec
        before, prev = None, ""
        for i, month in enumerate(params["periods"]):
            out = root / month / name
            train, held = split_labels(df, starts[i + 1], starts[i], params["replay"], seed)
            fp = fingerprint(train.select(keys), held.select(keys), spec, seed, prev)
            stamp = out / "fingerprint.txt"
            if not stamp.exists() or stamp.read_text() != fp:
                model, tokenizer = fine_tune(train, spec, seed, before)
                model.save_pretrained(out)  # float32: kỳ sau học tiếp từ trọng số đầy đủ
                p = predict(model.half(), tokenizer, held, spec["max_length"])
                tokenizer.save_pretrained(out)
                save_held(out, held, p, fp)
                print(name, month, len(train), len(held), flush=True)
                del model
            before, prev = out, fp
    for i, month in enumerate(params["periods"] if "tfidf" in chosen else []):
        out, spec = root / month / "tfidf", params["tfidf"]
        out.mkdir(parents=True, exist_ok=True)
        past = df.filter((pl.col("t") < starts[i + 1]) & (pl.col("root") % 4 != 0))
        _, held = split_labels(df, starts[i + 1], starts[i], params["replay"], seed)
        # Nhãn quý 1/2023 chiếm phần lớn, nên nhãn mới hơn được nhân trọng số.
        weight = np.where(past["t"].to_numpy() >= starts[1], spec["new_weight"], 1.0)
        fp = fingerprint(past.select(keys), held.select(keys), spec, weight.tolist())
        stamp = out / "fingerprint.txt"
        if not stamp.exists() or stamp.read_text() != fp:
            model = Tfidf(spec).fit(past, weight)
            joblib.dump(model, out / "model.joblib", compress=3)
            save_held(out, held, predict_tfidf(model, held), fp)
            print("tfidf", month, len(past), len(held), flush=True)
    if not only:
        run_calibrate(cfg)


def save_held(out: Path, held: pl.DataFrame, p: np.ndarray, fp: str) -> None:
    held.select("id", "y", "weight", p=pl.Series(p)).write_csv(out / "held.csv")
    (out / "fingerprint.txt").write_text(fp)


def members(params: dict) -> list[str]:
    """Các thành phần của bộ lọc, đúng thứ tự cột điểm."""
    return [*params["models"], "tfidf"]


def run_calibrate(cfg: dict) -> None:
    """Mỗi kỳ học cách ghép điểm riêng, chỉ từ nhãn giữ lại của quá khứ; ngưỡng chung cố định."""
    params, info = cfg["topic"], {}
    names, limit = members(params), params["limit"]
    for month in params["periods"]:
        folder = cfg["paths"]["interim"] / "topic_model" / month
        held = pl.read_csv(folder / names[0] / "held.csv").rename({"p": names[0]})
        for n in names[1:]:
            other = pl.read_csv(folder / n / "held.csv").select("id", pl.col("p").alias(n))
            if set(other["id"]) != set(held["id"]):
                raise ValueError(f"{month}: {n} và {names[0]} không cùng tập nhãn giữ lại")
            held = held.join(other, on="id")
        y, w = held["y"].to_numpy(), held["weight"].to_numpy()
        x = held.select(names).to_numpy()
        fit = fit_stack(y, x, w)
        prob = apply_stack(x, fit)
        kept = prob >= limit
        info[month] = fit | {
            "limit": limit,
            "held_precision": float((y * w)[kept].sum() / w[kept].sum()),
            "held_recall": float((y * w)[kept].sum() / (y * w).sum()),
            "held_ap": float(average_precision_score(y, prob, sample_weight=w)),
            "n_held": len(held),
        }
        print(month, {k: v for k, v in info[month].items() if k.startswith("held")}, flush=True)
    path = cfg["paths"]["interim"] / "topic_model" / "calibration.json"
    path.write_text(json.dumps(info, indent=1))


def fit_stack(y: np.ndarray, x: np.ndarray, w: np.ndarray) -> dict:
    """Hồi quy logistic có trọng số trên các điểm đã chuẩn hóa (trung bình 0, độ lệch chuẩn 1)."""
    mean, sd = x.mean(0), x.std(0)
    fit = LogisticRegression().fit((x - mean) / sd, y, sample_weight=w / w.mean())
    coef = fit.coef_[0] / sd
    return {"coef": coef.tolist(), "bias": float(fit.intercept_[0] - coef @ mean)}


def apply_stack(x: np.ndarray, fit: dict) -> np.ndarray:
    return 1 / (1 + np.exp(-(x @ np.array(fit["coef"]) + fit["bias"])))


def period_of(month: str, periods: list[str]) -> str:
    """Kỳ chấm cho một tháng; các tháng khởi động dùng mô hình đầu tiên."""
    return max((p for p in periods if p <= month), default=periods[0])


def load_model(folder: Path):
    if (folder / "model.joblib").exists():
        return joblib.load(folder / "model.joblib")
    if not (folder / "model.safetensors").exists():
        raise FileNotFoundError(
            f"{folder} chỉ có điểm, không có trọng số (kết quả tải từ Colab). Muốn chấm bài mới "
            "thì xóa data/interim/topic_model rồi chạy lại `topic train`, hoặc scripts/s2_colab.sh."
        )
    model = AutoModelForSequenceClassification.from_pretrained(folder, dtype=torch.float16)
    return model.to(device()), AutoTokenizer.from_pretrained(folder)


class Scorer:
    """Chấm điểm thô bằng mô hình của một kỳ; chỉ giữ mô hình của kỳ đang dùng trong bộ nhớ."""

    def __init__(self, cfg: dict):
        self.params = cfg["topic"]
        self.root = cfg["paths"]["interim"] / "topic_model"
        self.period, self.loaded = "", {}

    def raw(self, df: pl.DataFrame, period: str, name: str) -> np.ndarray:
        if period != self.period:
            self.period, self.loaded = period, {}
        if name not in self.loaded:
            self.loaded[name] = load_model(self.root / period / name)
        if name == "tfidf":
            return predict_tfidf(self.loaded[name], df)
        length = self.params["models"][name]["max_length"]
        return predict(*self.loaded[name], df, length).astype(np.float64)

    def probability(self, df: pl.DataFrame, period: str, fit: dict) -> np.ndarray:
        x = np.column_stack([self.raw(df, period, n) for n in members(self.params)])
        return apply_stack(x, fit)


def run_score(part: str = "0/1") -> None:
    """Chấm mọi file ứng viên. `part` = "i/n" chỉ chấm các tháng thứ i, i+n..., để chia GPU.

    Điểm thô của từng bài được lưu kèm mã băm văn bản và dấu vân tay mô hình; lần chạy sau chỉ chấm
    lại bài có văn bản hoặc mô hình đã đổi. Cách ghép và ngưỡng luôn được áp lại từ đầu.
    """
    cfg = load_config()
    params, root = cfg["topic"], cfg["paths"]["interim"]
    out, cache = root / "topic_scores", root / "topic_raw"
    out.mkdir(exist_ok=True)
    cache.mkdir(exist_ok=True)
    info = json.loads((root / "topic_model" / "calibration.json").read_text())
    names, scorer = members(params), Scorer(cfg)
    index, total = map(int, part.split("/"))
    for f in sorted((root / "candidates").glob("*.parquet"))[index::total]:
        period = period_of(f.stem, params["periods"])
        df = pl.read_parquet(f, columns=["id", "own", "parent_text", "root_title"])
        df = df.with_columns(input_hash(df))
        raw, old_path, fresh = df.select("id", "h"), cache / f.name, 0
        old = pl.read_parquet(old_path) if old_path.exists() else pl.DataFrame()
        for n in names:
            fp = (root / "topic_model" / period / n / "fingerprint.txt").read_text()
            if n in old.columns:
                same = old.filter(pl.col(f"fp_{n}") == fp).select("id", "h", n)
                raw = raw.join(same, on=["id", "h"], how="left", maintain_order="left")
            else:
                raw = raw.with_columns(pl.lit(None, pl.Float64).alias(n))
            value = raw[n].to_numpy(allow_copy=True).copy()
            todo = np.flatnonzero(np.isnan(value))
            if len(todo):
                value[todo] = scorer.raw(df[todo], period, n)
            fresh += len(todo)
            raw = raw.with_columns(pl.Series(n, value), pl.lit(fp).alias(f"fp_{n}"))
        raw.write_parquet(old_path)
        prob = apply_stack(raw.select(names).to_numpy(), info[period])
        if not np.isfinite(prob).all():
            raise ValueError(f"Điểm không hữu hạn ở {f.stem}")
        kept = prob >= info[period]["limit"]
        scores = df.select("id", topic_score=pl.Series(prob), kept=pl.Series(kept))
        scores.write_parquet(out / f.name)
        print("chấm", f.stem, period, len(df), int(kept.sum()), "mới", fresh, flush=True)


if __name__ == "__main__":
    import sys

    from narrativecast.data import topic  # để mô hình TF-IDF được lưu dưới đúng tên mô-đun

    steps = {
        "weights": topic.run_weights,
        "train": topic.run_train,
        "calibrate": lambda: topic.run_calibrate(load_config()),
        "score": topic.run_score,
    }
    steps[sys.argv[1]](*sys.argv[2:])
