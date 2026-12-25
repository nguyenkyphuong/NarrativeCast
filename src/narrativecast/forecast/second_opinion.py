"""Bộ gán độc lập: chấm lại H1 bằng một phép đo không dùng Qwen ở hai khâu gán (06_design.md §5).

Khâu 1: MiniLM (2021) chọn `m` câu mệnh đề gần bài nhất trong các narrative còn sống tại T.
Khâu 2: cross-encoder NLI họ DeBERTa chấm bài có kéo theo câu không; bài thuộc câu có điểm cao nhất
nếu điểm đạt ngưỡng. Mọi lựa chọn trong `CHOICE` lấy từ nhãn cặp S4 của các mẫu tune (chỉ train).

python -m narrativecast.forecast.second_opinion tune     # so mô hình, m, sàn cosine, ngưỡng
python -m narrativecast.forecast.second_opinion accept   # đo một lần trên mẫu nghiệm thu S4
python -m narrativecast.forecast.second_opinion score train|later [mỗi mấy tuần]
python -m narrativecast.forecast.second_opinion overlap [mỗi mấy tuần]   # so hai bộ gán, train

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
from scipy.stats import spearmanr
from sklearn.metrics import cohen_kappa_score

from narrativecast.config import load_config
from narrativecast.embed.encode import Encoder, corpus_window, fetch, make_batches
from narrativecast.forecast import labels
from narrativecast.forecast.extra import AHEAD
from narrativecast.forecast.panel import limit_of, load
from narrativecast.forecast.score import auc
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
# Chốt trên 967 cặp của mẫu tune, trước khi đo mẫu nghiệm thu và trước khi chấm bài sau 06/2025.
# - Mô hình: `zs_large` có AUC cao hơn (0,740 so với 0,680) nhưng chậm khoảng 5 lần tại máy.
# - `limit`: điểm có TPR − FPR lớn nhất. `m`: 2 thay cho 3 vì số cặp tăng gần 1,5 lần.
# - `floor` −1: không có sàn cosine; sàn 0,25 chỉ bớt 1,5% số cặp.
CHOICE = {"model": "zs_base", "premise": "post", "m": 2, "floor": -1.0, "limit": -0.138}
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


# ---------------------------------------------------------------- khâu 1: câu gần nhất theo MiniLM


def top_rows(sim: np.ndarray, m: int, floor: float) -> np.ndarray:
    """Vị trí `m` câu gần nhất của từng bài, −1 nếu dưới sàn."""
    m = min(m, sim.shape[1])
    order = np.argsort(-sim, axis=1, kind="stable")[:, :m]
    return np.where(np.take_along_axis(sim, order, axis=1) >= floor, order, -1)


class Finder:
    """Câu ứng viên của từng bài trong kho đóng băng tại T, theo MiniLM."""

    def __init__(self, cfg: dict, after_dev: bool = False, reg: Registry | None = None):
        self.cfg, self.after_dev = cfg, after_dev
        self.reg = reg or Registry(cfg, after_dev=after_dev)

    @cached_property
    def claims(self) -> dict[int, np.ndarray]:
        text = self.reg.claims
        stamp = hashlib.sha256("\x1f".join(f"{i}:{c}" for i, c in text.items()).encode())
        path = work(self.cfg) / f"claims_minilm_{stamp.hexdigest()[:12]}.npy"
        if not path.exists():
            e = self.cfg["embedding"]
            name = e["chosen"]["leak_check"].split("/")[0]
            enc = Encoder(e["models"][name], e["max_length"], e["batch_tokens"])
            np.save(path, enc.encode(list(text.values())))
        return dict(zip(text, np.load(path).astype(np.float32), strict=True))

    def posts(self, ids: np.ndarray, start: int, end: int) -> np.ndarray:
        """Vector MiniLM đã cache của các bài đăng trong [start, end), theo thứ tự `ids`."""
        units, z = corpus_window(self.cfg, start, end, "leak_check", self.after_dev)
        have = units["post_id"].to_numpy()
        order = np.argsort(have)
        at = order[np.searchsorted(have, ids, sorter=order).clip(0, len(have) - 1)]
        if not np.array_equal(have[at], ids):
            raise ValueError("có bài không có vector MiniLM trong khoảng này")
        return z[at]

    def pick(self, T: int, z: np.ndarray) -> np.ndarray:
        """Mã narrative của các câu được hỏi, −1 nếu không có; cột xếp theo cosine giảm."""
        ids = self.reg.snapshots[T].ids
        centers = np.stack([self.claims[int(i)] for i in ids])
        at = top_rows(z @ centers.T, CHOICE["m"], CHOICE["floor"])
        return np.where(at >= 0, ids[at], -1)


def claim_posts(cfg: dict, reg: Registry, start: int, end: int) -> pl.DataFrame:
    """Đúng tập bài của `reg.feed.window`, đọc từng tháng để không giữ mọi vector Qwen."""
    parts = []
    for a in range(start, end, 28 * DAY):
        batch = reg.feed.window(a, min(a + 28 * DAY, end))
        parts.append(pl.DataFrame({"post_id": batch.id, "t": batch.t}))
    return pl.concat(parts)


# ---------------------------------------------------------------- khâu 2: chấm và cache


def score_dir(cfg: dict) -> Path:
    spec = [*MODELS[CHOICE["model"]], CHOICE["premise"], MAX_TOKENS]
    out = work(cfg) / f"nli_{hashlib.sha256(json.dumps(spec).encode()).hexdigest()[:12]}"
    out.mkdir(exist_ok=True)
    return out


def scores(cfg: dict) -> dict[str, float]:
    files = sorted(score_dir(cfg).glob("part_*.parquet"))
    if not files:
        return {}
    d = pl.concat([pl.read_parquet(f) for f in files])
    return dict(zip(d["pair"], d["odds"], strict=True))


def wanted(cfg: dict, phase: str, every: int = 1) -> pl.DataFrame:
    """Mọi cặp cần hỏi, mỗi cặp một lần dù nhiều origin cùng hỏi, xếp theo thời gian bài.

    `train`: origin và bài trước 07/2025, cả 28 ngày trước T (để so hai bộ gán) lẫn sau T.
    `later`: phần còn lại tới hết dữ liệu; chỉ cần bài sau T vì chỉ nhãn tương lai được thay.
    `every`: chỉ lấy một origin trong từng này tuần (chạy thử); cache dùng chung với bản đầy đủ.
    """
    late = phase == "later"
    reg, dev = Registry(cfg, after_dev=late), cfg["data"]["dev_end_epoch"]
    end = cfg["data"]["end_epoch"] if late else dev
    times = [T for T in sorted(reg.snapshots) if (dev - AHEAD * DAY if late else 0) <= T < end]
    times = times[::every]
    first = times[0] - (0 if late else AHEAD * DAY)
    posts, find = claim_posts(cfg, reg, first, end), Finder(cfg, late, reg)
    t, ids = posts["t"].to_numpy(), posts["post_id"].to_numpy()
    z, need = find.posts(ids, first, end), {}
    for T in times:
        lo = T if late else T - AHEAD * DAY
        a, b = np.searchsorted(t, [lo, min(T + AHEAD * DAY, end)])
        for k, row in zip(range(a, b), find.pick(T, z[a:b]).tolist(), strict=True):
            for i in row:
                if i >= 0:
                    need.setdefault((k, reg.claims[i]), None)
    rows = sorted(need)
    return pl.DataFrame(
        {
            "pair": [pair_key(c, int(ids[k])) for k, c in rows],
            "post_id": [int(ids[k]) for k, _ in rows],
            "claim": [c for _, c in rows],
        }
    )


def run_scores(cfg: dict, phase: str, every: int = 1) -> None:
    """Chấm các cặp chưa có, ghi từng tệp `SHARD` cặp; ngắt lúc nào cũng chạy tiếp được."""
    out = score_dir(cfg)
    with (out / "lock").open("w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        table = wanted(cfg, phase, every)
        todo = table.filter(~pl.col("pair").is_in(list(scores(cfg))))
        print(f"{phase}: {len(table)} cặp, còn {len(todo)}", flush=True)
        if not len(todo):
            return
        nli, start = Nli(CHOICE["model"]), time.time()
        limit = cfg["data"]["end_epoch" if phase == "later" else "dev_end_epoch"]
        for a in range(0, len(todo), SHARD):
            part = todo[a : a + SHARD]
            text = texts(cfg, set(part["post_id"]), limit)
            given = [premise(*text[p], CHOICE["premise"]) for p in part["post_id"]]
            got = part.select("pair", odds=pl.Series(nli(given, part["claim"].to_list())))
            draft = out / "draft.parquet"
            got.write_parquet(draft)
            draft.replace(out / f"part_{part['pair'][0]}.parquet")
            done, spent = a + len(part), time.time() - start
            print(f"{done}/{len(todo)} cặp, {done / spent:.1f} cặp/giây", flush=True)


# ---------------------------------------------------------------- gán và nhãn


def decide(picks: np.ndarray, odds: np.ndarray, limit: float) -> np.ndarray:
    """Câu có điểm cao nhất nếu đạt ngưỡng (hòa: câu gần hơn theo MiniLM), không thì −1."""
    if not picks.shape[1]:
        return np.full(len(picks), -1)
    value = np.where(picks >= 0, odds, -np.inf)
    best = value.argmax(axis=1)
    rows = np.arange(len(picks))
    return np.where(value[rows, best] >= limit, picks[rows, best], -1)


def attach(cfg: dict, panel: pl.DataFrame, find: Finder | None = None) -> pl.DataFrame:
    """Thêm cột `second`: narrative theo bộ gán độc lập, cùng kho đóng băng tại T của từng hàng."""
    start, end = int(panel["t"].min()), int(panel["t"].max()) + 1
    find = find or Finder(cfg, after_dev=end > cfg["data"]["dev_end_epoch"])
    ids, known, out = np.unique(panel["post_id"].to_numpy()), scores(cfg), []
    z = find.posts(ids, start, end)
    for (T,), rows in panel.group_by("T", maintain_order=True):
        post = rows["post_id"].to_numpy()
        picks = find.pick(T, z[np.searchsorted(ids, post)])
        odds = np.full(picks.shape, -np.inf)
        for r, c in np.argwhere(picks >= 0):
            key = pair_key(find.reg.claims[int(picks[r, c])], int(post[r]))
            if key not in known:
                raise KeyError(f"còn cặp chưa chấm: chạy lại bước score (origin {T})")
            odds[r, c] = known[key]
        out.append(rows.with_columns(second=pl.Series(decide(picks, odds, CHOICE["limit"]))))
    return pl.concat(out)


def relabel(panel: pl.DataFrame, alive: pl.DataFrame, h: int, limit: int, rule: dict):
    """(T, narrative, y2): ứng viên theo bộ gán chính trước T, nổi bật theo cột `second` từ T.

    Thay cột `narrative` của riêng các hàng t ≥ T rồi gọi đúng `labels.label`, nên luật nổi bật,
    cách đếm và luật chọn ứng viên là một với nhãn chính.
    """
    if panel["t"].max() >= limit:
        raise ValueError("panel chứa bài sau mốc của giai đoạn")
    ahead = pl.col("t") >= pl.col("T")
    mixed = panel.with_columns(narrative=pl.when(ahead).then("second").otherwise("narrative"))
    views, out = labels.Views(mixed, alive), []
    for T in labels.origins_with_labels(views.times, h, limit):
        v = views.full(T, h)
        got = labels.label(v, h, rule)
        c = got["candidate"]
        out.append(
            pl.DataFrame({"narrative": v.ids[c], "y2": got["y"][c]}).select(
                pl.lit(T, pl.Int64).alias("T"), "narrative", "y2"
            )
        )
    return pl.concat(out)


def labels_from(cfg: dict, stage: str, h: int, data=None, limit: int | None = None):
    """Nhãn chấm lại của một giai đoạn, cùng hàng (T, narrative) với nhãn chính.

    `train`, `val`: đọc panel có sẵn. Giai đoạn khác phải tự đưa `data = (panel, alive)` và `limit`
    (mốc cuối, giây UTC); mã không tự mở tập test.
    """
    if limit is None:
        limit = limit_of(cfg, stage)
    panel, alive = data or load(cfg, stage)
    # Chỉ bài trong [T, T+h) cần bộ gán thứ hai; phần trước T giữ nguyên bộ gán chính.
    panel = panel.filter(pl.col("t") < pl.col("T") + h * DAY)
    ahead = pl.col("t") >= pl.col("T")
    past = panel.filter(~ahead).with_columns(second=pl.col("narrative"))
    both = pl.concat([past, attach(cfg, panel.filter(ahead))]).sort("T", "t", "post_id")
    return relabel(both, alive, h, limit, cfg["forecast"])


# ---------------------------------------------------------------- báo cáo (chỉ train)


def quality(y: np.ndarray, s: np.ndarray, limit: float) -> dict[str, float]:
    q = s >= limit
    return {
        "n": len(y),
        "S": int(y.sum()),
        "auc": auc(y, s),
        "precision": float(y[q].mean()) if q.any() else float("nan"),
        "recall": float(q[y].mean()),
        "fpr": float(q[~y].mean()),
    }


def show(name: str, got: dict) -> None:
    print(
        name,
        "  ".join(f"{k} {v:.3f}" if isinstance(v, float) else f"{k} {v}" for k, v in got.items()),
    )


def run_tune(cfg: dict) -> None:
    """AUC của mọi phương án và ngưỡng có TPR − FPR lớn nhất (không phụ thuộc tỉ lệ S của mẫu)."""
    rows = labelled(cfg, TUNE)
    y = rows["y"].to_numpy()
    for name in MODELS:
        for kind in ("post", "title"):
            s = sample_scores(cfg, name, kind, rows, "tune")
            gain = [(s[y] >= x).mean() - (s[~y] >= x).mean() for x in np.unique(s)]
            best = float(np.unique(s)[int(np.argmax(gain))])
            show(f"{name}/{kind} ngưỡng {best:.3f}", quality(y, s, best))


def run_accept(cfg: dict) -> None:
    """Đo cấu hình đã chọn trên mẫu nghiệm thu, bỏ cặp trùng mẫu tune; không quay lại chỉnh."""
    seen = labelled(cfg, TUNE).select("post_id", "claim")
    rows = labelled(cfg, ACCEPT).join(seen, on=["post_id", "claim"], how="anti")
    s = sample_scores(cfg, CHOICE["model"], CHOICE["premise"], rows, "accept")
    y = rows["y"].to_numpy()
    show("nghiệm thu", quality(y, s, CHOICE["limit"]))
    for name in ACCEPT:
        m = (rows["sample"] == name).to_numpy()
        show(name, quality(y[m], s[m], CHOICE["limit"]))
    path = folder(cfg) / "accept2_match" / "human.csv"
    human = pl.read_csv(path, has_header=False, new_columns=["i", "human"])
    both = rows.with_columns(s=pl.Series(s)).filter(pl.col("sample") == "accept2")
    both = both.join(human, on="i").drop_nulls("human")
    show(
        "người chấm",
        quality((both["human"] == "S").to_numpy(), both["s"].to_numpy(), CHOICE["limit"]),
    )


def run_overlap(cfg: dict, every: int = 1) -> None:
    """Hai bộ gán giống nhau tới đâu trên train, ở mức bài, số tác giả và nhãn h = 28."""
    panel, alive = load(cfg, "train")
    keep = sorted(panel["T"].unique())[::every]
    panel, alive = (d.filter(pl.col("T").is_in(keep)) for d in (panel, alive))
    got = attach(cfg, panel)
    a, b = got["narrative"].to_numpy(), got["second"].to_numpy()
    both = (a >= 0) & (b >= 0)
    print(f"{len(keep)} origin; gán: chính {(a >= 0).mean():.3f}, thứ hai {(b >= 0).mean():.3f}")
    print(f"bài chính đã gán: thứ hai cùng narrative {(a == b)[a >= 0].mean():.3f}; "
          f"trong bài cả hai gán: {(a == b)[both].mean():.3f}")  # fmt: skip
    for part, rows in {
        "28 ngày trước T": got.filter(pl.col("t") < pl.col("T")),
        "28 ngày sau T": got.filter(pl.col("t") >= pl.col("T")),
    }.items():
        table = alive.select("T", "narrative")
        for c in ("narrative", "second"):
            n = rows.filter(pl.col(c) >= 0).group_by("T", narrative=c)
            table = table.join(
                n.agg(pl.col("author").n_unique().alias(f"n_{c}")),
                on=["T", "narrative"],
                how="left",
            )
        table = table.fill_null(0)
        x, z = (np.log1p(table[f"n_{c}"].to_numpy()) for c in ("narrative", "second"))
        inside = [
            spearmanr(g["n_narrative"], g["n_second"]).statistic
            for _, g in table.group_by("T")
            if g["n_narrative"].n_unique() > 1 and g["n_second"].n_unique() > 1
        ]
        print(f"{part}: r(log số tác giả) {np.corrcoef(x, z)[0, 1]:.3f}, "
              f"Spearman trong tuần {np.mean(inside):.3f}, {len(table)} narrative × T")  # fmt: skip
    limit, rule = limit_of(cfg, "train"), cfg["forecast"]
    first = relabel(got.with_columns(second=pl.col("narrative")), alive, rule["main"], limit, rule)
    again = relabel(got, alive, rule["main"], limit, rule)
    y, y2 = first["y2"].to_numpy(), again["y2"].to_numpy()
    print(f"nhãn h = {rule['main']}: {len(y)} ứng viên, dương {y.sum()} và {y2.sum()}, "
          f"cùng dương {(y & y2).sum()}, trùng {(y == y2).mean():.3f}, "
          f"κ {cohen_kappa_score(y, y2):.3f}")  # fmt: skip


def main() -> None:
    cfg, (step, *rest) = load_config(), sys.argv[1:]
    if step == "tune":
        run_tune(cfg)
    elif step == "accept":
        run_accept(cfg)
    elif step == "score":
        run_scores(cfg, rest[0], int(rest[1]) if len(rest) > 1 else 1)
    elif step == "overlap":
        run_overlap(cfg, int(rest[0]) if rest else 1)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
