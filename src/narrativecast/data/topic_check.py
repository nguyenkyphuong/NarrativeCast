"""Bộ phân loại chủ đề có học đúng khái niệm không, hay chỉ bắt từ khóa?

Mọi phép thử chạy trên mẫu eval5 (1.200 bài, nhãn đa số của ba mô hình, không nằm trong nhãn huấn
luyện); mỗi bài được chấm bằng đúng mô hình của kỳ chứa nó. Không phép thử nào dùng để chỉnh bộ lọc.
Ghi reports/tables/s2_topic_check.md.
"""

from __future__ import annotations

import json
import sys
from datetime import UTC, datetime

import numpy as np
import polars as pl
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score
from transformers import AutoTokenizer
from transformers.utils import logging

from narrativecast.config import ROOT, load_config
from narrativecast.data.candidates import AI, CODE, month_epoch
from narrativecast.data.topic import (
    Scorer,
    load_training,
    period_of,
    visible,
)
from narrativecast.data.topic_eval import load_pool

TEXTS = ("own", "parent_text", "root_title")
SEEN = {"own": 1200, "parent_text": 350, "root_title": 200}  # phần bộ lọc đọc, như topic.visible
# Cặp tối thiểu, soạn theo sổ tay trước khi chạy: cùng từ khóa, chỉ khác nghĩa.
# Câu trái là đúng chủ đề, câu phải là ngoài chủ đề.
MINIMAL = [
    ("I use ChatGPT to write most of my Python code now.",
     "I use Python code to call ChatGPT and summarize customer emails."),
    ("Our developers let the LLM fix bugs in our codebase.",
     "Our developers fix bugs in our LLM inference codebase."),
    ("The AI wrote the software and the engineers only review it.",
     "The engineers wrote the AI software that detects tumors in scans."),
    ("Copilot suggests code that has subtle bugs, so I turned it off.",
     "The Copilot button in Windows has subtle bugs, so I turned it off."),
    ("Junior programmers will lose their jobs because AI can code.",
     "Illustrators will lose their jobs because AI can draw, say programmers."),
    ("GPT-4 refactored my whole repository in one afternoon.",
     "I cloned the GPT-4 evaluation repository in one afternoon."),
    ("I learned programming faster by asking an LLM to explain code.",
     "I learned how an LLM works by reading its training code."),
    ("Maintainers are banning AI generated pull requests.",
     "Maintainers merged a pull request adding GPU support to the AI library."),
    ("Is code written by an LLM covered by the GPL?",
     "Is the code of this LLM runtime covered by the GPL?"),
    ("Using AI to write unit tests saves our team hours.",
     "Writing unit tests for our AI chatbot costs our team hours."),
    ("Language models are good at boilerplate code but bad at architecture.",
     "Language models are good at poems but bad at facts, says a software engineer."),
    ("I asked the chatbot to debug my SQL script and it found the error.",
     "I asked the developers to debug the support chatbot and they found the error."),
]  # fmt: skip


def score(df: pl.DataFrame, scorer: Scorer, info: dict) -> np.ndarray:
    """Xác suất của bộ lọc, mỗi bài theo mô hình của kỳ chứa nó."""
    out = np.zeros(len(df))
    for period in sorted(set(df["period"])):
        rows = np.flatnonzero((df["period"] == period).to_numpy())
        out[rows] = scorer.probability(df[rows], period, info[period])
    return out


def tfidf_scores(df: pl.DataFrame, labels: pl.DataFrame) -> np.ndarray:
    """Baseline túi từ: học mọi nhãn đăng trước kỳ, rộng hơn phần nhãn bộ lọc được học."""

    def text(d: pl.DataFrame) -> list[str]:
        return d.select(pl.concat_str(TEXTS, separator=" | ", ignore_nulls=True)).to_series()

    out = np.zeros(len(df))
    for period in sorted(set(df["period"])):
        rows = np.flatnonzero((df["period"] == period).to_numpy())
        past = labels.filter(pl.col("t") < month_epoch(period))
        vec = TfidfVectorizer(ngram_range=(1, 2), min_df=3, sublinear_tf=True)
        fit = LogisticRegression(C=10, max_iter=2000).fit(
            vec.fit_transform(text(past)), past["y"].to_numpy()
        )
        out[rows] = fit.decision_function(vec.transform(text(df[rows])))
    return out


def shuffled(df: pl.DataFrame, seed: int) -> pl.DataFrame:
    rng = np.random.default_rng(seed)

    def mix(s: str) -> str:
        return " ".join(rng.permutation(s.split()))

    # Cắt trước rồi mới xáo, để hai bản chỉ khác nhau ở thứ tự từ.
    return df.with_columns(
        pl.Series(c, [mix(s) for s in df[c].str.slice(0, SEEN[c])]) for c in TEXTS
    )


def untruncated(df: pl.DataFrame, cfg: dict) -> np.ndarray:
    """Bài không bị cắt ở mức ký tự lẫn mức token, với mọi tokenizer, trước và sau khi xáo từ."""
    ok = df.select(pl.all_horizontal(pl.col(c).str.len_chars() <= n for c, n in SEEN.items()))
    ok = ok.to_series().to_numpy().copy()
    for spec in cfg["topic"]["models"].values():
        tokenizer = AutoTokenizer.from_pretrained(spec["base"], revision=spec["revision"])
        for d in (df, shuffled(df, cfg["seed"])):
            size = [len(x) for x in tokenizer(*visible(d), truncation=False)["input_ids"]]
            ok &= np.array(size) <= spec["max_length"]
    return ok


def load_sample(cfg: dict) -> pl.DataFrame:
    folder = cfg["paths"]["interim"] / "s2_labels" / cfg["topic"]["eval_sample"]
    df = pl.read_parquet(folder / "sample.parquet").sort("id")
    month = [datetime.fromtimestamp(t, UTC).strftime("%Y-%m") for t in df["t"]]
    return df.with_columns(
        period=pl.Series([period_of(m, cfg["topic"]["periods"]) for m in month])
    ).with_columns(pl.col(c).fill_null("") for c in TEXTS)


def minimal_pairs() -> pl.DataFrame:
    flat = [t for pair in MINIMAL for t in pair]
    return pl.DataFrame({"own": flat, "parent_text": "", "root_title": "", "period": "2025-01"})


def run_score() -> None:
    """Chấm mẫu ở mọi biến thể (cần trọng số mô hình, nên chạy cùng chỗ với bộ lọc)."""
    logging.disable_progress_bar()
    cfg = load_config()
    interim, scorer = cfg["paths"]["interim"], Scorer(cfg)
    info = json.loads((interim / "topic_model" / "calibration.json").read_text())
    df = load_sample(cfg)
    variants = {
        "full": df,
        "shuffled": shuffled(df, cfg["seed"]),
        "alone": df.with_columns(parent_text=pl.lit(""), root_title=pl.lit("")),
        "masked": df.with_columns(pl.col(c).str.replace_all(AI, "it") for c in TEXTS),
    }
    out = df.select("id").with_columns(
        pl.Series(name, score(d, scorer, info)) for name, d in variants.items()
    )
    out.write_parquet(interim / "topic_check.parquet")
    pairs = pl.DataFrame({"p": score(minimal_pairs(), scorer, info)})
    pairs.write_parquet(interim / "topic_check_pairs.parquet")


def run_report() -> None:
    cfg = load_config()
    seed, interim = cfg["seed"], cfg["paths"]["interim"]
    truth = pl.read_csv(ROOT / cfg["topic"]["eval_labels"]).select("id", "y")
    df = load_sample(cfg).join(truth, on="id").sort("id")
    done = pl.read_parquet(interim / "topic_check.parquet").sort("id")
    if not done["id"].equals(df["id"]):
        raise ValueError("Điểm biến thể không cùng mẫu với nhãn: chạy lại bước score")
    size = dict(load_pool(cfg).select("kept").collect().group_by("kept").len().iter_rows())
    y, kept = df["y"].to_numpy(), df["kept"].to_numpy().astype(bool)
    # Mẫu phân tầng theo quyết định của bộ lọc nên phải nhân trọng số về tổng thể ứng viên.
    w = np.where(kept, size[True] / kept.sum(), size[False] / (~kept).sum())

    labels = load_training(cfg)
    full = done["full"].to_numpy()
    agree = ((full >= cfg["topic"]["limit"]) == kept).mean()
    seen = {p: set(labels.filter(pl.col("t") < month_epoch(p))["root"]) for p in set(df["period"])}
    new_thread = np.array([r not in seen[p] for r, p in df.select("root", "period").iter_rows()])
    own_both = df.select(pl.col("own").str.contains(AI) & pl.col("own").str.contains(CODE))
    own_both = own_both.to_series().to_numpy()

    variants = {
        "Bộ lọc, văn bản nguyên vẹn": full,
        "Bộ lọc, xáo trộn thứ tự từ": done["shuffled"].to_numpy(),
        "Bộ lọc, bỏ bài cha và tiêu đề": done["alone"].to_numpy(),
        "Bộ lọc, che tên AI": done["masked"].to_numpy(),
        "TF-IDF + hồi quy logistic (cùng nhãn)": tfidf_scores(df, labels),
        "Luật từ khóa: lời tác giả có cả từ AI và từ lập trình": own_both.astype(float),
    }
    rng = np.random.default_rng(seed)
    a, b = np.flatnonzero(kept), np.flatnonzero(~kept)
    draws = [np.r_[rng.choice(a, len(a)), rng.choice(b, len(b))] for _ in range(1000)]

    def cell(s: np.ndarray, metric, mask: np.ndarray) -> str:
        def value(d: np.ndarray) -> float:
            d = d[mask[d]]
            return metric(y[d], s[d], sample_weight=w[d])

        lo, hi = np.quantile([value(d) for d in draws], [0.025, 0.975])
        return f"{value(np.arange(len(y))):.3f} ({lo:.3f}–{hi:.3f})".replace(".", ",")

    every = np.ones(len(y), bool)
    lines = [
        "# S2 — Bộ phân loại học khái niệm hay chỉ bắt từ khóa?",
        "",
        "Sinh bởi `python -m narrativecast.data.topic_check report`. 1.200 bài eval5, "
        "nhân về tập ứng viên, KTC 95% bootstrap phân tầng. "
        f"Chấm lại khớp quyết định đã lưu: {agree:.1%} số bài.",
        "",
        "| Cách chấm | AUC | AP | AUC, bài có đủ cả hai nhóm từ khóa |",
        "|---|---|---|---|",
    ]
    for name, s in variants.items():
        lines.append(
            f"| {name} | {cell(s, roc_auc_score, every)} "
            f"| {cell(s, average_precision_score, every)} | {cell(s, roc_auc_score, own_both)} |"
        )
    short = untruncated(df, cfg)
    lines += [
        "",
        f"Chỉ {short.sum()} bài không bị cắt, nơi hai bản chắc chắn cùng bộ từ: AP nguyên vẹn "
        f"{cell(full, average_precision_score, short)}, xáo thứ tự từ "
        f"{cell(variants['Bộ lọc, xáo trộn thứ tự từ'], average_precision_score, short)}.",
    ]
    simple = variants["TF-IDF + hồi quy logistic (cùng nhãn)"]
    for label, metric in {"AUC": roc_auc_score, "AP": average_precision_score}.items():
        gap = [
            metric(y[d], full[d], sample_weight=w[d]) - metric(y[d], simple[d], sample_weight=w[d])
            for d in draws
        ]
        lo, hi = np.quantile(gap, [0.025, 0.975])
        lines += ["", f"Bộ lọc trừ TF-IDF, {label}: KTC 95% ghép cặp {lo:+.3f} đến {hi:+.3f}."]
    base = (y * w).sum() / w.sum()
    lines += ["", f"Tỉ lệ đúng chủ đề trong tập ứng viên (AP của đoán bừa): {base:.3f}.", ""]
    lines += ["| Nhóm bài | Số bài | Precision | Recall | AUC |", "|---|---|---|---|---|"]
    groups = {"Thread chưa có trong nhãn quá khứ": new_thread, "Thread đã có": ~new_thread}
    groups |= {p: (df["period"] == p).to_numpy() for p in sorted(set(df["period"]))}
    for name, m in groups.items():
        if m.sum() < 20:  # quá ít bài để ước lượng
            lines.append(f"| {name} | {m.sum()} | – | – | – |")
            continue
        recall = (y * w)[m & kept].sum() / (y * w)[m].sum()
        auc = roc_auc_score(y[m], full[m], sample_weight=w[m])
        lines.append(
            f"| {name} | {m.sum()} | {y[m & kept].mean():.2f} ({(m & kept).sum()} bài) "
            f"| {recall:.2f} | {auc:.2f} |"
        )
    n = df["own"].str.len_chars().to_numpy()
    lines += ["", "| Bài đúng chủ đề | Số bài | Độ dài trung vị | Lời tác giả có từ AI |"]
    lines += ["|---|---|---|---|"]
    says = df["own"].str.contains(AI).to_numpy()
    for name, m in {"được giữ": kept & (y == 1), "bị bỏ sót": ~kept & (y == 1)}.items():
        lines.append(f"| {name} | {m.sum()} | {np.median(n[m]):.0f} ký tự | {says[m].mean():.0%} |")

    p = pl.read_parquet(interim / "topic_check_pairs.parquet")["p"].to_numpy().reshape(-1, 2)
    toy = minimal_pairs()
    q = tfidf_scores(toy, labels).reshape(-1, 2)
    lines += [
        "",
        f"Cặp tối thiểu ({len(p)} cặp câu tự soạn, cùng từ khóa, khác nghĩa; "
        f"mô hình kỳ 01/2025): bộ lọc cho câu đúng chủ đề điểm cao hơn ở "
        f"{(p[:, 0] > p[:, 1]).sum()}/{len(p)} cặp, "
        f"TF-IDF {(q[:, 0] > q[:, 1]).sum()}/{len(p)}.",
        "",
        "| Đúng chủ đề | Xác suất | Ngoài chủ đề | Xác suất |",
        "|---|---|---|---|",
        *(f"| {u} | {i:.2f} | {v} | {j:.2f} |" for (u, v), (i, j) in zip(MINIMAL, p, strict=True)),
    ]
    text = "\n".join(lines) + "\n"
    (cfg["paths"]["tables"] / "s2_topic_check.md").write_text(text, "utf-8")
    print(text)


if __name__ == "__main__":
    {"score": run_score, "report": run_report}[sys.argv[1]]()
