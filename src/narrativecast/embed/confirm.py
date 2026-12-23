"""Vòng xác nhận S3: so các phương án vào chung kết trên bài neo mới.

  build   lấy bài đứng đầu của mỗi phương án cho từng bài neo, ghi lô cho người gán
  challenge thêm đối thủ trên cùng bài neo
  second  ghi lô cho người gán thứ hai (sau khi Codex gán xong)
  merge   gộp nhãn thành configs/embedding_confirm.csv (chỉ có id và nhãn)
  mixed, mixed_report  gán lại trộn lẫn để kiểm tra lệch giữa các lượt gán
  gemini  độ khớp của Gemini (bên gán thứ ba) trên 5 lô trộn đầu, ghi configs/embedding_gemini.csv
  cosine  tỉ lệ S của bài đứng đầu theo tứ phân vị cosine
  report  tính S@1 − O@1 kèm KTC bootstrap theo bài neo, ghi bảng

Thêm `round2` (vd. `confirm build round2`) để làm trên tập sau khi nới bộ lọc: 15.000 bài rút lại,
300 bài neo chưa dùng ở vòng nào (cấu hình ở embedding.eval.round2). `pool round2` rút bài.

Mọi bài đứng đầu đều được gán nhãn nên phép đo không phụ thuộc cách gộp cặp.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import polars as pl
from sklearn.metrics import cohen_kappa_score

from narrativecast.config import ROOT, load_config
from narrativecast.embed.pairs import (
    COLUMNS,
    PAIRS,
    System,
    folder,
    majority,
    pick_anchors,
    read_rater,
    sample_posts,
    write_batches,
)
from narrativecast.embed.units import build_units

CONFIRM = ROOT / "configs" / "embedding_confirm.csv"
POSTS2 = ROOT / "configs" / "embedding_posts2.csv"
GEMINI = ROOT / "configs" / "embedding_gemini.csv"
NEW = 100_000  # số thứ tự của các cặp thêm cho đối thủ bắt đầu từ đây


def second_round(cfg: dict) -> dict:
    """Cấu hình của vòng 2: thư mục riêng, danh sách phương án riêng."""
    e = cfg["embedding"]
    return cfg | {"embedding": e | {"eval": e["eval"] | e["eval"]["round2"]}}


def raters(cfg: dict) -> tuple[str, str]:
    """Bên gán mọi cặp, và bên chỉ gán lại các cặp mà bên đầu không cho là D."""
    return tuple(cfg["embedding"]["eval"]["raters"])


def labels_file(cfg: dict) -> Path:
    name = "embedding_confirm2.csv" if "folder" in cfg["embedding"]["eval"] else CONFIRM.name
    return ROOT / "configs" / name


def run_pool(cfg: dict) -> None:
    """Rút bài của vòng 2 từ tập chính hiện tại; danh sách id được khóa ở lần chạy đầu."""
    ev, out = cfg["embedding"]["eval"], folder(cfg)
    if "folder" not in ev:
        raise ValueError("pool chỉ dùng cho round2; vòng đầu dùng `pairs sample`")
    posts = pl.read_parquet(Path(cfg["paths"]["processed"]) / "topic.parquet")
    if POSTS2.exists():
        ids = pl.read_csv(POSTS2)["id"]
        month = pl.from_epoch("t").dt.strftime("%Y-%m").alias("month")
        posts = posts.filter(pl.col("id").is_in(ids.implode())).with_columns(month)
        if len(posts) != len(ids):
            raise ValueError("tập chính đã đổi: thiếu bài của vòng 2")
    else:
        posts = sample_posts(posts, ev["posts"], ev["max_chars"], cfg["seed"] + 10)
        posts.select("id").write_csv(POSTS2)
    posts = posts.select(*COLUMNS, "month").sort("t", "id")
    (out / "units").mkdir(parents=True, exist_ok=True)
    posts.write_parquet(out / "posts.parquet")
    vocabulary = json.loads((Path(cfg["paths"]["interim"]) / "vocabulary.json").read_text())
    units = build_units(posts, vocabulary)
    for kind in ("comment", "passage"):
        part = units.filter(pl.col("kind") == kind)
        part.write_parquet(out / "units" / f"{kind}.parquet")
        print(kind, len(part))


def nearest(cfg: dict, name: str, posts: pl.DataFrame, anchors: list[int]) -> list[tuple]:
    """Bài đứng đầu của một phương án cho từng bài neo, khác tác giả và khác thread."""
    ids = posts["id"].to_list()
    author, root = posts["author"].to_numpy(), posts["root"].to_numpy()
    system, rows = System(cfg, *name.split("/"), ids), []
    for i in anchors:
        allowed = (author != author[i]) & (root != root[i])
        j = int(np.where(allowed, system.against_all(i), -np.inf).argmax())
        rows.append((ids[i], ids[j], name))
    return rows


def run_build(cfg: dict) -> None:
    ev, base = cfg["embedding"]["eval"], folder(cfg)
    posts = pl.read_parquet(base / "posts.parquet")
    used = set(pl.read_csv(PAIRS)["a"])
    if "folder" in ev:  # vòng 2: bỏ cả bài neo của vòng xác nhận đầu
        used |= set(pl.read_csv(CONFIRM)["a"])
    rng = np.random.default_rng(cfg["seed"] + 1)
    anchors = pick_anchors(posts, ev["confirm_anchors"], rng, exclude=used)
    rows = [r for name in ev["finalists"] for r in nearest(cfg, name, posts, anchors)]
    top = pl.DataFrame(rows, schema=["a", "b", "system"], orient="row")
    pairs = top.group_by("a", "b", maintain_order=True).agg(pl.col("system").str.join(" "))
    pairs = pairs.sample(fraction=1, shuffle=True, seed=cfg["seed"]).with_row_index("i")
    out = base / "confirm"
    out.mkdir(exist_ok=True)
    pairs.write_parquet(out / "pairs.parquet")
    write_batches(pairs, posts, out, 30)
    print("bài neo:", len(anchors), "| cặp:", len(pairs))


def run_challenge(cfg: dict) -> None:
    """Thêm đối thủ trên đúng các bài neo cũ: cặp đã có nhãn thì dùng lại, cặp mới thì ghi lô."""
    where = folder(cfg) / "confirm"
    old = pl.read_parquet(where / "pairs.parquet").filter(pl.col("i") < NEW)
    posts = pl.read_parquet(folder(cfg) / "posts.parquet")
    at = {p: k for k, p in enumerate(posts["id"])}
    anchors = sorted(at[a] for a in old["a"].unique())
    names = cfg["embedding"]["eval"]["challengers"]
    known = pl.element().is_in(names)  # bỏ dấu vết của lần chạy trước
    clean = pl.col("system").str.split(" ").list.eval(pl.element().filter(~known))
    old = old.with_columns(system=clean.list.join(" "))
    rows = [r for name in names for r in nearest(cfg, name, posts, anchors)]
    top = pl.DataFrame(rows, schema=["a", "b", "new"], orient="row")
    top = top.group_by("a", "b", maintain_order=True).agg(pl.col("new").str.join(" "))
    both = pl.concat_str("system", "new", separator=" ", ignore_nulls=True)
    kept = old.join(top, on=["a", "b"], how="left").with_columns(system=both).drop("new")
    fresh = top.join(old, on=["a", "b"], how="anti").rename({"new": "system"})
    fresh = fresh.sample(fraction=1, shuffle=True, seed=cfg["seed"])
    fresh = fresh.with_row_index("i", offset=NEW).select(kept.columns)
    pl.concat([kept, fresh]).write_parquet(where / "pairs.parquet")
    write_batches(fresh, posts, where, 30, prefix="batch_new")
    print("cặp mới cần gán:", len(fresh), "| dùng lại:", len(top) - len(fresh))


def run_second(cfg: dict) -> None:
    """Lô cho người gán thứ hai: chỉ các cặp bên đầu không cho là D.

    S và O cần đủ hai phiếu mới được tính, nên cặp đã bị một bên cho là D không thể đổi điểm.
    """
    where, first = folder(cfg) / "confirm", raters(cfg)[0]
    pairs = pl.read_parquet(where / "pairs.parquet").join(read_rater(where, first), on="i")
    out = where / "second"
    out.mkdir(exist_ok=True)
    posts = pl.read_parquet(folder(cfg) / "posts.parquet")
    todo = pairs.filter(pl.col(first) != "D")
    for prefix, part in (
        ("batch", todo.filter(pl.col("i") < NEW)),
        ("batch_new", todo.filter(pl.col("i") >= NEW)),
    ):
        write_batches(part, posts, out, 60, prefix=prefix)
    print("cần gán lần hai:", len(todo), "/", len(pairs))


def merge(cfg: dict) -> pl.DataFrame:
    pairs = pl.read_parquet(folder(cfg) / "confirm" / "pairs.parquet")
    names = raters(cfg)
    for rater, where in zip(names, ("confirm", "confirm/second"), strict=True):
        pairs = pairs.join(read_rater(folder(cfg) / where, rater), on="i", how="left")
    if pairs.filter(pl.col(names[0]).is_null()).height:
        raise ValueError(f"còn cặp chưa có phiếu của {names[0]}")
    if pairs.filter(pl.col(names[1]).is_null() & (pl.col(names[0]) != "D")).height:
        raise ValueError(f"còn cặp chưa có phiếu của {names[1]}")
    votes = pairs.select(list(names)).iter_rows()
    label = pl.Series([majority(list(v)) for v in votes], dtype=pl.String)
    return pairs.with_columns(label=label).sort("i")


def outcomes(pairs: pl.DataFrame, systems: list[str]) -> dict[str, pl.DataFrame]:
    """Với mỗi phương án: nhãn của bài đứng đầu theo từng bài neo (null khi không có đa số)."""
    long = pairs.with_columns(pl.col("system").str.split(" ")).explode("system")
    top = {s: long.filter(pl.col("system") == s).sort("a").select("a", "label") for s in systems}
    anchors = pairs["a"].unique().sort()
    for s, t in top.items():
        if not t["a"].equals(anchors):
            raise ValueError(f"{s}: không có đúng một cặp cho mỗi bài neo")
    return top


def net_score(label: pl.Series) -> np.ndarray:
    """+1 cùng mệnh đề, −1 trái lập trường, 0 còn lại (kể cả lẫn và không có đa số)."""
    return (
        (label == "S").fill_null(False).cast(int) - (label == "O").fill_null(False).cast(int)
    ).to_numpy()


MIXED = ("qwen4b_stance/comment", "qwen_stance/comment")


def run_mixed(cfg: dict) -> None:
    """Kiểm tra lệch giữa các lượt gán: trộn cặp của hai phương án rồi gán lại từ đầu."""
    where = folder(cfg) / "confirm"
    pairs = pl.read_parquet(where / "pairs.parquet")
    mine = pl.col("system").str.split(" ").list.eval(pl.element().is_in(MIXED)).list.any()
    pairs = pairs.filter(mine).sample(fraction=1, shuffle=True, seed=cfg["seed"] + 2)
    out = where / "mixed"
    out.mkdir(exist_ok=True)
    write_batches(pairs, pl.read_parquet(folder(cfg) / "posts.parquet"), out, 30)
    print("cặp trộn:", len(pairs))


def run_mixed_report(cfg: dict) -> None:
    where = folder(cfg) / "confirm"
    pairs = pl.read_csv(CONFIRM).with_columns(pl.col("i").cast(pl.UInt32))
    pairs = pairs.rename({"label": "first"}).join(
        read_rater(where / "mixed", "codex").rename({"codex": "label"}), on="i"
    )
    top = outcomes(pairs, list(MIXED))
    a, b = (net_score(top[s]["label"]) for s in MIXED)
    n = len(a)
    w = np.random.default_rng(cfg["seed"]).multinomial(n, np.full(n, 1 / n), size=10_000) / n
    lo, hi = np.quantile(w @ (a - b), [0.025, 0.975])
    print(
        f"{n} bài neo; lượt trộn: {a.mean():.3f} so với {b.mean():.3f}; "
        f"chênh {(a - b).mean():.3f} (KTC {lo:.3f} đến {hi:.3f})"
    )
    print("Codex khớp với chính nó:", round((pairs["codex"] == pairs["label"]).mean(), 3))


def run_merge(cfg: dict) -> None:
    merge(cfg).write_csv(labels_file(cfg))


def run_report(cfg: dict) -> None:
    pairs = pl.read_csv(labels_file(cfg))
    ev = cfg["embedding"]["eval"]
    systems = ev["finalists"] + ev["challengers"]
    top = outcomes(pairs, systems)
    net = {s: net_score(t["label"]) for s, t in top.items()}
    n = len(next(iter(net.values())))
    rng = np.random.default_rng(cfg["seed"])
    w = rng.multinomial(n, np.full(n, 1 / n), size=10_000) / n
    order = sorted(systems, key=lambda s: -net[s].mean())

    def f(v: float) -> str:
        return f"{v:.3f}".replace(".", ",")

    lines = [
        "# S3 — Vòng xác nhận trên bài neo mới"
        + (", tập sau khi nới bộ lọc" if "folder" in ev else ""),
        "",
        f"Sinh bởi `python -m narrativecast.embed.confirm report`. {n} bài neo mới "
        f"(04/2023–06/2025), {len(pairs)} cặp. S và O chỉ được tính khi cả Codex và "
        "Claude cùng gán; mọi cặp khác được 0 điểm.",
        "",
        "Bài đứng đầu của mỗi phương án (khác tác giả, khác thread) được gán: cùng mệnh đề (S), "
        "trái lập trường (O). KTC 95% bootstrap ghép cặp theo bài neo.",
        "",
        "| Phương án | S@1 | O@1 | S@1 − O@1 (KTC 95%) | Dòng đầu hơn (KTC 95%) |",
        "|---|---|---|---|---|",
    ]
    for s in order:
        share = {c: (top[s]["label"] == c).fill_null(False).mean() for c in "SO"}
        lo, hi = np.quantile(w @ net[s], [0.025, 0.975])
        dlo, dhi = np.quantile(w @ (net[order[0]] - net[s]), [0.025, 0.975])
        lines.append(
            f"| {s} | {f(share['S'])} | {f(share['O'])} | {f(net[s].mean())} ({f(lo)}–{f(hi)}) "
            f"| {f(net[order[0]].mean() - net[s].mean())} ({f(dlo)} đến {f(dhi)}) |"
        )
    out = cfg["paths"]["tables"] / ("s3_confirm2.md" if "folder" in ev else "s3_confirm.md")
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[2:]))


def run_gemini(cfg: dict) -> None:
    where = folder(cfg) / "confirm" / "mixed" / "gemini"
    if where.exists():
        read_rater(where, "agy").rename({"agy": "gemini"}).sort("i").write_csv(GEMINI)
    pairs = pl.read_csv(CONFIRM).join(pl.read_csv(GEMINI), on="i")
    same = (pairs["codex"] == pairs["gemini"]).mean()
    kappa = cohen_kappa_score(pairs["codex"].to_list(), pairs["gemini"].to_list())
    print(f"Codex–Gemini: {len(pairs)} cặp, khớp {same:.3f}, kappa {kappa:.3f}")
    both = pairs.drop_nulls("label")
    print(f"Cặp Codex và Claude đồng ý: {len(both)}, Gemini theo ", end="")
    print(f"{(both['label'] == both['gemini']).mean():.3f}")


def run_cosine(cfg: dict) -> None:
    ids = pl.read_parquet(folder(cfg) / "posts.parquet")["id"].to_list()
    at = {post: k for k, post in enumerate(ids)}
    rng = np.random.default_rng(cfg["seed"])
    i, j = rng.integers(0, len(ids), (2, 200_000))
    i, j = i[i != j], j[i != j]
    long = pl.read_csv(CONFIRM).with_columns(pl.col("system").str.split(" ")).explode("system")
    for name in MIXED:
        system, top = System(cfg, *name.split("/"), ids), long.filter(pl.col("system") == name)
        cos = [system.unit_scores(at[a], at[b]).max() for a, b in top.select("a", "b").iter_rows()]
        same = (top["label"] == "S").fill_null(False).to_numpy()
        edges = np.quantile(cos, [0, 0.25, 0.5, 0.75, 1])
        group = np.digitize(cos, edges[1:-1])
        print(
            name,
            "| trung vị cặp ngẫu nhiên",
            round(np.median((system.x[i] * system.x[j]).sum(1)), 3),
        )
        for k in range(4):
            print(f"  {edges[k]:.2f}–{edges[k + 1]:.2f}: S = {same[group == k].mean():.2f}")


if __name__ == "__main__":
    steps = {
        "pool": run_pool,
        "build": run_build,
        "challenge": run_challenge,
        "second": run_second,
        "merge": run_merge,
        "report": run_report,
        "gemini": run_gemini,
        "cosine": run_cosine,
        "mixed": run_mixed,
        "mixed_report": run_mixed_report,
    }
    config = load_config()
    if "round2" in sys.argv[2:]:
        config = second_round(config)
    steps[sys.argv[1]](config)
