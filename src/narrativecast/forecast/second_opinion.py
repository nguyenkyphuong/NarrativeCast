"""Bộ gán độc lập: chấm lại H1 bằng một phép đo không dùng Qwen ở hai khâu gán (06_design.md §5).

Khâu 1: MiniLM (2021) chọn `m` câu mệnh đề gần bài nhất trong các narrative còn sống tại T.
Khâu 2: một LLM mở khác họ Qwen chấm S/O/D bằng đúng lời nhắc của `narratives.verify`; bài thuộc câu
có log-odds cao nhất nếu đạt ngưỡng. Mọi lựa chọn trong `CHOICE` lấy từ nhãn cặp S4 của các mẫu tune
(chỉ train).

M=narrativecast.forecast.second_opinion; mọi tệp nằm trong data/interim/s6/second_opinion
python -m $M todo sample|test|train [mỗi mấy tuần]      # bảng việc cho GPU; test chia PARTS phần
NC_BITS=4 NC_SLUG=nc-s6-second bash scripts/s4_kaggle.sh push <bảng việc> "<repo@revision>"
NC_SLUG=nc-s6-second bash scripts/s4_kaggle.sh pull <thư mục>
python -m $M add sample|test|train <mô hình> <kết quả.parquet> ...
python -m $M tune | accept | overlap [mỗi mấy tuần]     # chỉ train

Phần `test` chỉ in số cặp, không in gì về điểm.
"""

from __future__ import annotations

import hashlib
import json
import sys
from functools import cached_property
from pathlib import Path

import numpy as np
import polars as pl
from scipy.stats import spearmanr
from sklearn.metrics import cohen_kappa_score

from narrativecast.config import load_config
from narrativecast.embed.encode import Encoder, corpus_window
from narrativecast.forecast import labels
from narrativecast.forecast.extra import AHEAD
from narrativecast.forecast.panel import limit_of, load
from narrativecast.forecast.score import auc
from narrativecast.narratives.build import ASK, odds_of, pair_key, texts
from narrativecast.narratives.gate import votes
from narrativecast.narratives.registry import Registry
from narrativecast.narratives.space import DAY, epoch, folder

MODELS = {  # không cần xin quyền; trọng số phát hành trước 07/2025, ghim revision trước mốc đó
    # MIT, trọng số 12/2024
    "phi4": ("microsoft/phi-4", "187ef0342fff0eb3333be9f00389385e95ef0b61"),
    # Apache-2.0, 07/2024; bản sao có sẵn token đệm, trọng số trùng SHA-256 với bản của mistralai
    "nemo": ("unsloth/Mistral-Nemo-Instruct-2407", "e9976040f42d8a5590ed58cefe973061b3f973b5"),
}
# Đã loại: cross-encoder NLI DeBERTa (tune, 967 cặp): zeroshot-v2.0 base AUC 0,680, large 0,740,
# cross-encoder/nli-deberta-v3-base 0,606.
# Chốt trên 967 cặp tune (nhãn đa số của S4), trước khi đo mẫu nghiệm thu và trước khi chấm test:
# phi4 AUC 0,750, nemo 0,655 (Qwen3-14B đã khóa trên cùng cặp: 0,757); `limit` là điểm có TPR − FPR
# lớn nhất.
CHOICE = {"model": "phi4", "m": 2, "limit": 10.65}
PARTS = 4  # bảng việc `test` chia phần: một kernel Kaggle tối đa 12 giờ và chỉ ghi kết quả ở cuối
TUNE = ["tune2", "tune3", "tune4", "tune5", "tune6"]
ACCEPT = ["accept", "accept2"]


def work(cfg: dict) -> Path:
    out = Path(cfg["paths"]["interim"]) / "s6" / "second_opinion"
    out.mkdir(parents=True, exist_ok=True)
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


# ---------------------------------------------------------------- khâu 1: câu gần nhất theo MiniLM


def top_rows(sim: np.ndarray, m: int) -> np.ndarray:
    """Vị trí `m` câu gần nhất của từng bài, gần nhất trước."""
    return np.argsort(-sim, axis=1, kind="stable")[:, :m]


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
        """Mã narrative của các câu được hỏi; cột xếp theo cosine giảm."""
        ids = self.reg.snapshots[T].ids
        centers = np.stack([self.claims[int(i)] for i in ids])
        # Vector lưu ở float16 nên tích vô hướng float64 là đúng tuyệt đối: thứ hạng không phụ thuộc
        # cách chia lô, và lúc gán không bao giờ hỏi một cặp khác với lúc chấm.
        sim = z.astype(np.float64) @ centers.astype(np.float64).T
        return ids[top_rows(sim, CHOICE["m"])]


def claim_posts(cfg: dict, reg: Registry, start: int, end: int) -> pl.DataFrame:
    """Mọi bài mà `reg.feed.window` có thể trả về, đọc từng 28 ngày để không giữ vector Qwen.

    Nới ngưỡng bộ dò mệnh đề 1e−4: sai số làm tròn theo cỡ lô không làm sót bài nào của panel. Bài
    thừa chỉ tốn vài lượt chấm, vì việc gán luôn đi theo đúng các bài của panel.
    """
    least, parts = cfg["narratives"]["claim"]["limit"] - 1e-4, []
    for a in range(start, end, 28 * DAY):
        units, _ = reg.feed.space.window(a, min(a + 28 * DAY, end), reg.feed.after_dev)
        parts.append(units.filter(pl.col("p_claim") >= least).select("post_id", "t"))
    return pl.concat(parts).sort("t", "post_id")


# ---------------------------------------------------------------- khâu 2: chấm và cache


def score_file(cfg: dict, phase: str, name: str) -> Path:
    return work(cfg) / f"scores_{phase}_{name}.parquet"


def scores(cfg: dict, name: str = "") -> dict[str, float]:
    """Log-odds của "khẳng định" (S so với O và D) theo cặp, gộp mọi phần đã chấm."""
    files = [score_file(cfg, p, name or CHOICE["model"]) for p in ("sample", "train", "test")]
    parts = [pl.read_parquet(f) for f in files if f.exists()]
    return {k: v for d in reversed(parts) for k, v in d.iter_rows()}


def wanted(cfg: dict, phase: str, every: int = 1) -> tuple[Finder, dict]:
    """Bài → các câu cần hỏi, gộp mọi origin nên mỗi cặp chỉ chấm một lần.

    `train`: origin và bài trước 07/2025, cả 28 ngày trước T (để so hai bộ gán) lẫn sau T.
    `test`: bài trong [T, T+28) của các origin từ `test_first`; chỉ nhãn tương lai được thay.
    `every`: chỉ lấy một origin trong từng này tuần.
    """
    late = {"train": False, "test": True}[phase]
    reg, dev = Registry(cfg, after_dev=late), cfg["data"]["dev_end_epoch"]
    end = cfg["data"]["end_epoch"] if late else dev
    least = {"train": 0, "test": epoch(cfg["forecast"]["test_first"])}
    times = [T for T in sorted(reg.snapshots) if least[phase] <= T < end]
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
                need.setdefault(int(ids[k]), {})[reg.claims[i]] = None
    return find, {p: list(c) for p, c in need.items()}


def run_todo(cfg: dict, phase: str, every: int = 1) -> None:
    limit = cfg["data"]["end_epoch" if phase == "test" else "dev_end_epoch"]
    if phase == "sample":
        need, known = {}, {}
        for p, c in labelled(cfg, TUNE + ACCEPT).select("post_id", "claim").iter_rows():
            need.setdefault(p, []).append(c)
    else:
        need, known = wanted(cfg, phase, every)[1], scores(cfg)
    rows = []
    for post, claims in need.items():
        fresh = [c for c in dict.fromkeys(claims) if pair_key(c, post) not in known]
        rows += [(post, fresh[k : k + ASK]) for k in range(0, len(fresh), ASK)]
    text = texts(cfg, {p for p, _ in rows}, limit)
    table = pl.DataFrame(
        {
            "i": range(len(rows)),
            "post_id": [p for p, _ in rows],
            "claims": [c for _, c in rows],
            "title": [text[p][0] for p, _ in rows],
            "post": [text[p][1] for p, _ in rows],
        }
    )
    table.write_parquet(work(cfg) / f"todo_{phase}.parquet")
    if phase == "test":
        for k in range(PARTS):
            table.gather_every(PARTS, k).write_parquet(work(cfg) / f"todo_{phase}_{k}.parquet")
    print(f"{phase}: {len(rows)} dòng, {sum(len(c) for _, c in rows)} cặp")


def run_add(cfg: dict, phase: str, name: str, *results: str) -> None:
    """Nhận mọi phần kết quả GPU của đúng bảng việc đã gửi; chỉ in số cặp."""
    sent = pl.read_parquet(work(cfg) / f"todo_{phase}.parquet").select("i", "post_id", "claims")
    made = pl.concat([pl.read_parquet(f) for f in results])
    got = sent.join(made, on="i", how="full", coalesce=True)
    if len(got) != len(sent) or got.null_count().sum_horizontal().item():
        raise ValueError("kết quả không khớp với bảng việc đã gửi")
    rows = [
        (pair_key(c, r["post_id"]), s, o + d)
        for r in got.iter_rows(named=True)
        for c, s, o, d in zip(r["claims"], r["p_S"], r["p_O"], r["p_D"], strict=True)
    ]
    d = pl.DataFrame(rows, schema=["pair", "yes", "no"], orient="row")
    value = np.log(np.maximum(d["yes"], 1e-12)) - np.log(np.maximum(d["no"], 1e-12))
    if not np.isfinite(value.to_numpy()).all():
        raise ValueError("có điểm hỏng")  # tràn số ở float16 cho ra NaN
    fresh, path = d.select("pair", odds=pl.Series(value)), score_file(cfg, phase, name)
    if path.exists():
        fresh = pl.concat([pl.read_parquet(path), fresh])
    fresh = fresh.unique("pair", keep="first", maintain_order=True)
    draft = path.with_suffix(".new")
    fresh.write_parquet(draft)
    draft.replace(path)
    print(f"{phase} {name}: có {len(fresh)} cặp")


# ---------------------------------------------------------------- gán và nhãn


def decide(picks: np.ndarray, odds: np.ndarray, limit: float) -> np.ndarray:
    """Câu có điểm cao nhất nếu đạt ngưỡng (hòa: câu gần hơn theo MiniLM), không thì −1."""
    best = odds.argmax(axis=1)
    rows = np.arange(len(picks))
    return np.where(odds[rows, best] >= limit, picks[rows, best], -1)


def attach(cfg: dict, panel: pl.DataFrame, find: Finder | None = None) -> pl.DataFrame:
    """Thêm cột `second`: narrative theo bộ gán độc lập, cùng kho đóng băng tại T của từng hàng."""
    start, end = int(panel["t"].min()), int(panel["t"].max()) + 1
    find = find or Finder(cfg, after_dev=end > cfg["data"]["dev_end_epoch"])
    ids, known, out = np.unique(panel["post_id"].to_numpy()), scores(cfg), []
    z = find.posts(ids, start, end)
    for (T,), rows in panel.group_by("T", maintain_order=True):
        post = rows["post_id"].to_numpy()
        picks = find.pick(T, z[np.searchsorted(ids, post)])
        odds = np.empty(picks.shape)
        for r, c in np.ndindex(picks.shape):
            key = pair_key(find.reg.claims[int(picks[r, c])], int(post[r]))
            if key not in known:
                raise KeyError(f"còn cặp chưa chấm: chạy todo rồi add (origin {T})")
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
    (mốc cuối, giây UTC). `test` chỉ chạy khi đã có khóa (`limit_of`) và chỉ trả các origin từ
    `test_first`: các origin trước đó đã thuộc hai giai đoạn kia.
    """
    if limit is None:
        limit = limit_of(cfg, stage)
    panel, alive = data or load(cfg, stage)
    if stage == "test":
        panel = panel.filter(pl.col("T") >= epoch(cfg["forecast"]["test_first"]))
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


def on_sample(rows: pl.DataFrame, known: dict[str, float]) -> np.ndarray:
    """Điểm của các cặp có nhãn; NaN nếu chưa chấm."""
    keys = [pair_key(c, p) for c, p in rows.select("claim", "post_id").iter_rows()]
    return np.array([known.get(k, np.nan) for k in keys])


def run_tune(cfg: dict) -> None:
    """AUC của từng mô hình và ngưỡng có TPR − FPR lớn nhất (không phụ thuộc tỉ lệ S của mẫu)."""
    rows = labelled(cfg, TUNE)
    y = rows["y"].to_numpy()
    first = on_sample(rows, odds_of(cfg))
    have = ~np.isnan(first)
    for name in MODELS:
        s = on_sample(rows, scores(cfg, name))
        cuts = np.unique(s)
        best = cuts[int(np.argmax([(s[y] >= x).mean() - (s[~y] >= x).mean() for x in cuts]))]
        show(f"{name} ngưỡng {best:.3f}", quality(y, s, best))
        show("  phần Qwen3-14B cũng có điểm", quality(y[have], s[have], best))
    print(f"Qwen3-14B trên phần đó: AUC {auc(y[have], first[have]):.3f}")


def run_accept(cfg: dict) -> None:
    """Đo cấu hình đã chọn trên mẫu nghiệm thu, bỏ cặp trùng mẫu tune; không quay lại chỉnh."""
    seen = labelled(cfg, TUNE).select("post_id", "claim")
    rows = labelled(cfg, ACCEPT).join(seen, on=["post_id", "claim"], how="anti")
    s, first = on_sample(rows, scores(cfg)), on_sample(rows, odds_of(cfg))
    y, limit = rows["y"].to_numpy(), CHOICE["limit"]
    show("nghiệm thu", quality(y, s, limit))
    for name in ACCEPT:
        m = (rows["sample"] == name).to_numpy()
        show(name, quality(y[m], s[m], limit))
    have = ~np.isnan(first)
    print(f"cùng {have.sum()} cặp: AUC bộ thứ hai {auc(y[have], s[have]):.3f}, "
          f"Qwen3-14B {auc(y[have], first[have]):.3f}")  # fmt: skip
    path = folder(cfg) / "accept2_match" / "human.csv"
    human = pl.read_csv(path, has_header=False, new_columns=["i", "human"])
    both = rows.with_columns(s=pl.Series(s)).filter(pl.col("sample") == "accept2")
    both = both.join(human, on="i").drop_nulls("human")
    show("người chấm", quality((both["human"] == "S").to_numpy(), both["s"].to_numpy(), limit))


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
    elif step == "todo":
        run_todo(cfg, rest[0], int(rest[1]) if len(rest) > 1 else 1)
    elif step == "add":
        run_add(cfg, *rest)
    elif step == "overlap":
        run_overlap(cfg, int(rest[0]) if rest else 1)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
