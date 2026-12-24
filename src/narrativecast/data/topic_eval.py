"""Đo bộ lọc chủ đề trên giai đoạn phát triển (sau kỳ gán nhãn huấn luyện, trước 07/2025).

`sample` rút 400 bài được giữ và 800 bài ứng viên bị loại, trộn lẫn để người gán không biết
bài thuộc nhóm nào. `report` tính precision, recall và khoảng tin cậy từ nhãn cuối cùng.
"""

from __future__ import annotations

import hashlib
import itertools
import sys

import numpy as np
import polars as pl

from narrativecast.config import ROOT, load_config
from narrativecast.data.candidates import month_epoch
from narrativecast.data.labeling import RATERS, gather, majority, write_batches
from narrativecast.data.quality import markdown

N_KEPT, N_DROPPED = 400, 800


def load_pool(cfg: dict) -> pl.LazyFrame:
    """Ứng viên của giai đoạn phát triển chưa từng được dùng làm nhãn huấn luyện.

    Cùng một tổng thể cho cả rút mẫu lẫn trọng số khi suy ra recall.
    """
    interim, topic = cfg["paths"]["interim"], cfg["topic"]
    scores = pl.scan_parquet(interim / "topic_scores" / "*.parquet")
    start = month_epoch(topic["periods"][0])
    pool = (
        pl.scan_parquet(interim / "candidates" / "*.parquet")
        .filter(pl.col("t").is_between(start, cfg["data"]["dev_end_epoch"], closed="left"))
        .join(scores, on="id", how="left")
    )
    if n := pool.select(pl.col("kept").null_count()).collect().item():
        raise ValueError(f"{n} ứng viên chưa có điểm: chạy lại `topic score` trước khi đánh giá")
    return pool.filter(~pl.col("id").is_in(known_labels(cfg)["id"].implode()))


def known_labels(cfg: dict) -> pl.DataFrame:
    """Mọi bài đã gán nhãn trước mẫu hiện tại (huấn luyện và các mẫu kiểm tra cũ): id, y."""
    files = [cfg["topic"]["labels"], *cfg["topic"]["eval_old"]]
    return pl.concat([pl.read_csv(ROOT / f).select("id", "y") for f in files]).unique("id")


def decision_stamp(pool: pl.DataFrame) -> str:
    """Dấu vân tay của mọi bài và quyết định giữ/loại trong tổng thể rút mẫu.

    Dùng giờ đăng theo thứ tự id thay cho id, để máy thuê (chỉ có số thứ tự) ra cùng kết quả.
    """
    rows = pool.sort("id").select(pl.col("t").cast(pl.Int64), pl.col("kept").cast(pl.Int8))
    return hashlib.sha256(rows.write_csv().encode()).hexdigest()


def wilson(k: float, n: float, z: float = 1.96) -> tuple[float, float]:
    """Khoảng tin cậy Wilson 95% cho một tỉ lệ."""
    p, d = k / n, 1 + z * z / n
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    mid = (p + z * z / (2 * n)) / d
    return mid - half, mid + half


def recall_interval(
    kept: np.ndarray, dropped: np.ndarray, n_kept: int, n_dropped: int, seed: int
) -> tuple[float, float, float]:
    """Recall trong tập ứng viên, suy từ hai mẫu phân tầng; khoảng tin cậy bằng bootstrap."""
    rng = np.random.default_rng(seed)

    def value(a: np.ndarray, b: np.ndarray) -> float:
        found, missed = a.mean() * n_kept, b.mean() * n_dropped
        return found / (found + missed)

    boot = [
        value(rng.choice(kept, len(kept)), rng.choice(dropped, len(dropped))) for _ in range(4000)
    ]
    return value(kept, dropped), *np.quantile(boot, [0.025, 0.975])


def run_sample(seed: int) -> None:
    cfg = load_config()
    name = cfg["topic"]["eval_sample"]
    pool = load_pool(cfg)
    ids = pool.select("id", "t", "kept").collect().sort("id")
    pick = pl.concat(
        [
            ids.filter(pl.col("kept")).sample(N_KEPT, seed=seed),
            ids.filter(~pl.col("kept")).sample(N_DROPPED, seed=seed),
        ]
    )
    rows = pool.filter(pl.col("id").is_in(pick["id"].implode())).collect().sort("id")
    folder = cfg["paths"]["interim"] / "s2_labels" / name
    write_batches(rows, folder, 50, seed)
    (folder / "stamp.txt").write_text(decision_stamp(ids) + "\n")
    print(ids.group_by("kept").len())


def cohen_kappa(a: np.ndarray, b: np.ndarray) -> float:
    chance = a.mean() * b.mean() + (1 - a.mean()) * (1 - b.mean())
    return float(((a == b).mean() - chance) / (1 - chance))


def run_collect() -> None:
    """Gộp nhãn của ba bên gán mù; nhãn cuối theo đa số. Chỉ ghi id và nhãn."""
    cfg = load_config()
    folder = cfg["paths"]["interim"] / "s2_labels" / cfg["topic"]["eval_sample"]
    df = pl.read_parquet(folder / "sample.parquet").select("i", "id", pl.col("kept").cast(pl.Int8))
    df = df.join(gather(folder), on="i", maintain_order="left")
    if len(df) != N_KEPT + N_DROPPED:
        raise ValueError(f"Mẫu có {len(df)} bài, cần {N_KEPT + N_DROPPED}")
    df = df.with_columns(majority(df))
    df.drop("i").sort("id").write_csv(ROOT / cfg["topic"]["eval_labels"])
    stamp = (folder / "stamp.txt").read_text()  # ghi lúc rút mẫu, không phải lúc thu nhãn
    (ROOT / cfg["topic"]["eval_stamp"]).write_text(stamp)


def eval_matches(cfg: dict, lab: pl.DataFrame, pool: pl.DataFrame) -> bool:
    """Mẫu kiểm tra đã commit có đúng là mẫu của bộ lọc hiện tại không."""
    both = lab.join(pool, on="id", how="left", maintain_order="left")
    now = both.select(pl.col("kept_right").cast(pl.Int8))
    same = now["kept_right"].equals(lab["kept"].cast(pl.Int8), check_names=False)
    return same and (ROOT / cfg["topic"]["eval_stamp"]).read_text().strip() == decision_stamp(pool)


def run_report(strict: bool = True) -> None:
    """Bảng precision, recall và mức đồng thuận từ nhãn đã commit.

    `strict=False` (trong `make data`): bộ lọc vừa huấn luyện lại có thể lệch vài quyết định so với
    bản đã đo; khi đó giữ nguyên bảng cũ và nói rõ, vì mẫu cũ không đo được bộ lọc mới.
    """
    cfg = load_config()
    lab = pl.read_csv(ROOT / cfg["topic"]["eval_labels"])
    pool = load_pool(cfg).select("id", "t", "kept").collect()
    if not eval_matches(cfg, lab, pool):
        text = "Mẫu đánh giá được rút từ một bộ lọc khác bộ lọc hiện tại: rút mẫu mới"
        if strict:
            raise ValueError(text)
        print(f"BỎ QUA BÁO CÁO. {text}. s2_topic_filter.md vẫn là số của bản đã đo.")
        return
    n = dict(pool.group_by("kept").len().iter_rows())
    kept, dropped = lab.filter(pl.col("kept") == 1), lab.filter(pl.col("kept") == 0)
    k, m = kept["y"].to_numpy(), dropped["y"].to_numpy()
    lo, hi = wilson(k.sum(), len(k))
    r, rlo, rhi = recall_interval(k, m, n[True], n[False], cfg["seed"])
    rows = [
        (
            f"**Precision** ({len(k)} bài được giữ, nhãn đa số)",
            f"{k.mean():.3f}",
            f"{lo:.3f}–{hi:.3f}",
        ),
        (f"Recall trong tập ứng viên ({len(m)} bài bị loại)", f"{r:.3f}", f"{rlo:.3f}–{rhi:.3f}"),
    ]
    for rater in RATERS:
        p = kept[rater].to_numpy()
        lo, hi = wilson(p.sum(), len(p))
        rows.append(
            (
                f"Precision nếu chỉ theo {rater} ({len(p)} bài)",
                f"{p.mean():.3f}",
                f"{lo:.3f}–{hi:.3f}",
            )
        )
    for a, b in itertools.combinations(RATERS, 2):
        kappa = cohen_kappa(lab[a].to_numpy(), lab[b].to_numpy())
        rows.append((f"Kappa {a}–{b} ({len(lab)} bài)", f"{kappa:.3f}", ""))
    text = "# S2 — Chất lượng bộ lọc chủ đề\n\nSinh tự động bởi `narrativecast.data.topic_eval`. "
    text += (
        "Mẫu mới của giai đoạn 04/2023–06/2025, không trùng nhãn huấn luyện. Ba mô hình ngôn ngữ "
    )
    text += "(Claude, Gemini, Codex) gán độc lập, không biết bài nào được giữ.\n\n"
    text += markdown(rows, ["Đại lượng", "Giá trị", "KTC 95%"])
    (cfg["paths"]["tables"] / "s2_topic_filter.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    if sys.argv[1] == "sample":
        run_sample(int(sys.argv[2]))
    elif sys.argv[1] == "collect":
        run_collect()
    else:
        run_report(strict="--if-same" not in sys.argv)
