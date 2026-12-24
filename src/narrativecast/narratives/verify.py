"""Bộ kiểm khi gán: một mô hình mở, đóng băng, đọc bài cùng câu mệnh đề và cho điểm S / O / D.

Mô hình phải phát hành trước 07/2025 (trước validation và test), cùng lập luận với embedding: nó
không thể biết chuyện xảy ra sau đó. Điểm lấy thẳng từ logit của ba chữ cái, không sinh văn bản,
nên chạy lại cho cùng kết quả.

Chạy (GPU): python -m narrativecast.narratives.verify <cặp> <ra> <repo> <revision>
Bảng cặp cần cột `i, claim, title, post`.
"""

from __future__ import annotations

import sys
import time

import numpy as np
import polars as pl

PROMPT = """You judge whether the author of a Hacker News comment asserts a given claim.

Labels:
S = the author asserts the claim or clearly supports it. Same wording, tool or example is not \
required; the comment may also say other things.
O = the author asserts the opposite or clearly rejects the claim.
D = anything else: same topic but a different point, only a question, or only mentions it.

Judge what the author asserts, not shared keywords. Text the author quotes is not the author's \
own view. If unsure between S and D, choose D.

Claim: {claim}

Thread title (context only): {title}
Comment: {post}

Answer with one letter: S, O or D."""


def score(pairs: pl.DataFrame, repo: str, revision: str, tokens: int = 24_000) -> pl.DataFrame:
    """Xác suất S, O, D của từng cặp, theo đúng thứ tự dòng."""
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    tok = AutoTokenizer.from_pretrained(repo, revision=revision, padding_side="left")
    model = AutoModelForCausalLM.from_pretrained(repo, revision=revision, dtype=torch.float16)
    model = model.to("cuda" if torch.cuda.is_available() else "mps").eval()
    letters = [tok.encode(x, add_special_tokens=False)[0] for x in "SOD"]
    texts = [
        tok.apply_chat_template(
            [
                {
                    "role": "user",
                    "content": PROMPT.format(
                        claim=r["claim"], title=r["title"] or "", post=r["post"][:2500]
                    ),
                }
            ],
            tokenize=False,
            add_generation_prompt=True,
            enable_thinking=False,
        )
        for r in pairs.iter_rows(named=True)
    ]
    length = np.array([len(x) for x in tok(texts)["input_ids"]])
    order, out, at, start = np.argsort(-length, kind="stable"), np.zeros((len(texts), 3)), 0, 0
    start = time.time()
    while at < len(order):
        size = max(1, tokens // int(length[order[at]]))
        rows = order[at : at + size]
        batch = tok([texts[r] for r in rows], return_tensors="pt", padding=True).to(model.device)
        with torch.no_grad():
            logit = model(**batch, logits_to_keep=1).logits[:, -1, letters].float()
        out[rows] = logit.softmax(-1).cpu().numpy()
        at += size
    print(f"{repo}: {len(texts) / (time.time() - start):.1f} cặp/giây", flush=True)
    return pairs.select("i").with_columns(
        **{f"p_{x}": pl.Series(out[:, k]) for k, x in enumerate("SOD")}
    )


if __name__ == "__main__":
    source, target, repo, revision = sys.argv[1:5]
    score(pl.read_parquet(source), repo, revision).write_parquet(target)
