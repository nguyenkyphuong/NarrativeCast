"""Dựng demo từ dự báo đã lưu thành một tệp HTML tự chứa: demo/index.html (không commit).

Không chạy lại mô hình, không cần GPU hay mạng. Dùng: make demo  (hoặc python demo/build.py [--no-open])
"""

import hashlib
import hmac
import json
import re
import sys
import webbrowser
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import polars as pl
from scipy.stats import nbinom

from narrativecast.config import load_config
from narrativecast.data.download import author_key
from narrativecast.forecast.extra import registry
from narrativecast.narratives.build import pair_key
from narrativecast.narratives.space import DAY, epoch

HERE = Path(__file__).parent
KEY = ["T", "narrative"]
SHOW, TOP, HISTORY = 10, 5, 22  # số dòng tối đa của danh sách; Top-5 như định nghĩa; tuần cũ trên đồ thị
FLOOR = {h: x[0] for h, x in load_config()["forecast"]["floors"].items()}  # số người tối thiểu
CASES = [  # 07_analysis.md §5, máy chọn theo luật ghi trước
    ("Đoán đúng", "2026-04-27", 0,
     "Bốn tuần trước không có xu hướng rõ, tuần đầu sau dự báo còn giảm, rồi mới tăng gấp đôi. "
     "Kéo dài đường tuần gần nhất sẽ đoán sai."),
    ("Báo động giả", "2026-03-02", 1,
     "Narrative lớn, đang ở mức cao. Hệ thống đoán còn lên nữa, nhưng thực tế hạ dần."),
    ("Bỏ sót", "2026-02-02", 356,
     "Từ 5 lên 10 người. Khi số đếm nhỏ như vậy, chênh vài người đã đổi kết quả, "
     "nên một phần là may rủi khi đếm."),
]  # fmt: skip
ROUGH = r"(?i)\b(?:fuck|shit|bullshit|asshole|bitch|cunt|dick|retard)\w*"  # không trích bài có lời tục
# Từ có trong từ này bài trở lên là từ thường, dù trùng với một tên tài khoản nào đó.
COMMON = 40


def day(t: int) -> str:
    return datetime.fromtimestamp(t, UTC).strftime("%Y-%m-%d")


def people(rows: pl.DataFrame, name: str) -> pl.DataFrame:
    return rows.group_by(KEY).agg(pl.col("author").n_unique().alias(name))


WORD = re.compile(r"[A-Za-z0-9_-]{3,}")


def accounts(cfg: dict, posts: list[str], topic: pl.DataFrame) -> set[str]:
    """Từ trong bài trích trùng tên tài khoản đã biết (so bằng mã băm), trừ các từ thường."""
    key = author_key(Path(cfg["paths"]["author_key"]))
    words = {w for x in posts for w in WORD.findall(x)}
    words |= {w.lower() for w in words}
    code = {hmac.new(key, w.encode(), hashlib.sha256).hexdigest()[:16]: w for w in words}
    files = pl.scan_parquet(cfg["paths"]["interim"] / "clean" / "*.parquet").select("author")
    found = files.filter(pl.col("author").is_in(list(code))).unique().collect()["author"]
    found = pl.DataFrame({"w": [code[a].lower() for a in found]}).unique()
    seen = topic.select(w=pl.col("text").str.to_lowercase().str.extract_all(WORD.pattern).list.unique())
    count = seen.lazy().explode("w").filter(pl.col("w").is_in(found["w"].implode())).group_by("w").len()
    common = set(count.filter(pl.col("len") >= COMMON).collect()["w"])
    return set(found["w"]) - common


def shorten(text: str, size: int = 300) -> str:
    text = " ".join(text.split())
    return text if len(text) <= size else text[:size].rsplit(" ", 1)[0] + " …"


def forecasts() -> pl.DataFrame:
    d = pl.read_parquet("data/processed/direction/forecast_v2_test.parquet")
    first = epoch(load_config()["forecast"]["test_first"])
    return d.filter(pl.col("T") >= first).cast({"T": pl.Int64})


def chance(m: np.ndarray, r: np.ndarray, floor: int, rng) -> np.ndarray:
    """Xác suất nổi bật như tệp đăng ký trước: vào Top-5 và có từ `floor` người (mô phỏng độc lập)."""
    draw = rng.negative_binomial(r, r / (r + m), size=(4_000, len(m)))
    fifth = np.sort(draw, axis=1)[:, -TOP][:, None]
    return ((draw >= fifth) & (draw >= floor)).mean(0)


def record(d: pl.DataFrame, p: dict) -> dict:
    """Danh sách Top-5 của hệ thống và của đối thủ trúng mấy trên năm; xác suất có sát không."""
    out = {}
    for h in (7, 14, 28):
        g, hit = d.filter((pl.col("h") == h) & (pl.col("label") >= 0)), {}
        for name in ("đủ", "giữ nguyên", "trộn"):
            hits = []
            for _, x in g.filter(pl.col("model") == name).group_by("T"):
                x = x.sort("narrative")
                c, m = x["count"].to_numpy(), x["m"].to_numpy()
                top = np.argsort(-m, kind="stable")[:TOP]
                hits.append((c[top] >= max(np.sort(c)[-TOP], FLOOR[h])).sum())
            hit[name] = round(float(np.mean(hits)), 2)
        said, true = [], []
        for (T,), x in g.filter(pl.col("model") == "đủ").group_by("T"):
            c = x.sort("narrative")["count"].to_numpy()
            said += p[T, h].tolist()
            true += (c >= max(np.sort(c)[-TOP], FLOOR[h])).tolist()
        said, true, bins = np.array(said), np.array(true), []
        for a, b in ((0.05, 0.3), (0.3, 0.6), (0.6, 0.9), (0.9, 1.01)):
            z = (said >= a) & (said < b)
            bins.append([round(float(said[z].mean()), 2), round(float(true[z].mean()), 2), int(z.sum())])
        out[h] = {"weeks": len(hits), "hit": hit, "bins": bins}
    return out


def main() -> None:
    cfg = load_config()
    vi = json.loads((HERE / "claims_vi.json").read_text())
    d, rng = forecasts(), np.random.default_rng(cfg["seed"])
    full = d.filter(pl.col("model") == "đủ").sort("h", *KEY)
    end = cfg["data"]["end_epoch"]
    rows = pl.read_parquet(cfg["paths"]["processed"] / "forecast/panel_test.parquet")
    rows = rows.filter(pl.col("narrative") >= 0)

    # Lịch sử tuần: mỗi tuần đếm bằng kho của chính tuần đó, nên không có gì từ tương lai.
    weekly = rows.filter(pl.col("t").is_between(pl.col("T") - 7 * DAY, pl.col("T"), closed="left"))
    weekly = {(T, i): n for T, i, n in people(weekly, "n").iter_rows()}
    mine = rows.filter(pl.col("T") >= full["T"].min())
    slot = (pl.col("t") - pl.col("T")).floordiv(7 * DAY)
    near = mine.with_columns(w=slot).group_by(*KEY, "w").agg(pl.col("author").n_unique())
    near = {(T, i, w): n for T, i, w, n in near.iter_rows()}
    before = {
        h: {(T, i): n for T, i, n in people(
            mine.filter(pl.col("t").is_between(pl.col("T") - h * DAY, pl.col("T"), closed="left")), "n"
        ).iter_rows()} for h in (7, 14, 28)
    }  # fmt: skip

    early, days = {}, {}  # số thật của dự báo đăng ký trước; lượt đủ 28 ngày thay lượt sơ bộ
    made = [pl.read_parquet(f) for f in Path("data/registered").glob("outcomes_*.parquet")]
    for x in sorted(made, key=lambda x: x["days"].max()):
        early |= {(T, i): c for T, i, c in x.select(*KEY, "c").iter_rows()}
        days |= dict(x.select("T", "days").unique().iter_rows())

    p, table, shown = {}, {}, set()
    for (h, T), g in full.group_by("h", "T", maintain_order=True):
        m, r = g["m"].to_numpy(), g["r"].to_numpy()
        p[T, h] = chance(m, r, FLOOR[h], rng)
        lo, hi = (nbinom.ppf(q, r, r / (r + m)).astype(int) for q in (0.1, 0.9))
        ids, ripe = g["narrative"].to_numpy(), T + h * DAY <= end
        part = not ripe and h == 28 and (T, int(ids[0])) in early
        c = g["count"].to_numpy() if ripe else np.array([early.get((T, int(i)), -1) for i in ids])
        have = ripe or part
        rank = (c[None] > c[:, None]).sum(1) + 1
        keep = set(np.argsort(-m, kind="stable")[:SHOW].tolist())
        if have:
            keep |= set(np.argsort(-c, kind="stable")[:TOP].tolist())
        keep |= {k for k, i in enumerate(ids) if any(T == epoch(x) and i == j for _, x, j, _ in CASES)}
        side = g.select("p0", "p1", "p2").to_numpy()
        out = []
        for k in sorted(keep, key=lambda k: -m[k]):
            i = int(ids[k])
            shown.add((T, i))
            out.append([
                i, before[h].get((T, i), 0), round(float(m[k]), 1), int(lo[k]), int(hi[k]),
                round(float(p[T, h][k]), 3),
                None if np.isnan(side[k]).any() else [round(float(x), 3) for x in side[k]],
                int(c[k]) if have else None, int(rank[k]) if have else None,
            ])  # fmt: skip
        lack = 28 - days[T] if part else 0
        state = "chưa" if not have else "sơ bộ" if lack else "đủ"
        table.setdefault(T, {})[h] = {"rows": out, "state": state, "lack": lack, "late": part}

    alive = pl.read_parquet(cfg["paths"]["processed"] / "forecast/alive_test.parquet")
    start = dict(alive.group_by("narrative").agg(pl.col("T").min()).iter_rows())
    history = {}  # trước khi narrative có trong kho thì để trống, không vẽ thành số 0
    for T, i in shown:
        old = [weekly.get((T - 7 * DAY * w, i), 0) for w in range(HISTORY + 3, 3, -1)]
        times = [T - 7 * DAY * w for w in range(HISTORY + 3, 3, -1)]
        old = [n if t >= start[i] else None for n, t in zip(old, times, strict=True)]
        ahead = [near.get((T, i, w), 0) if T + 7 * DAY * (w + 1) <= end else None for w in range(4)]
        history.setdefault(T, {})[i] = [old, [near.get((T, i, w), 0) for w in range(-4, 0)], ahead]

    # Bài bằng chứng: bài được hai mô hình kiểm chấm chắc nhất, mỗi tác giả một bài.
    reg = registry(cfg, True)
    topic = pl.read_parquet(cfg["paths"]["processed"] / "topic.parquet", columns=["id", "t", "text"])
    text = dict(topic.select("id", "text").iter_rows())
    want = pl.DataFrame(sorted(shown), schema=KEY, orient="row")
    posts, index, proof = [], {}, {}
    for (T, i), g in mine.join(want, on=KEY).group_by(KEY):
        keys = [pair_key(reg.claims[i], x) for x in g["post_id"].to_list()]
        g = g.with_columns(
            s=pl.Series([reg.odds[k] + reg.second.get(k, 0) for k in keys]),
            size=pl.Series([len(text[x]) for x in g["post_id"].to_list()]),
        ).sort("s", descending=True)
        rough = g["post_id"].map_elements(lambda x: bool(re.search(ROUGH, text[x])), pl.Boolean)
        g = g.filter(pl.col("size").is_between(60, 1500) & ~rough)
        parts = []
        for a, b, size in ((-28, 0, 3), (0, 7, 2), (7, 14, 1), (14, 28, 2)):
            inside = pl.col("t").is_between(T + a * DAY, T + b * DAY, closed="left")
            best = g.filter(inside).unique("author", keep="first", maintain_order=True).head(size)
            for x, t in best.select("post_id", "t").iter_rows():
                if x not in index:
                    index[x] = len(posts)
                    posts.append([day(t), text[x]])
                parts.append([index[x], 0 if a < 0 else 1])
        proof.setdefault(T, {})[i] = parts

    # Bài có từ trùng tên tài khoản thì bỏ hẳn, thay vì che từng từ.
    names = accounts(cfg, [x for _, x in posts], topic)
    named = {k for k, (_, x) in enumerate(posts) if {w.lower() for w in WORD.findall(x)} & names}
    proof = {T: {i: [q for q in v if q[0] not in named] for i, v in g.items()} for T, g in proof.items()}
    posts = [["", ""] if k in named else [t, shorten(x)] for k, (t, x) in enumerate(posts)]

    claims = {i: [vi.get(str(i), reg.claims[i]), reg.claims[i]] for _, i in shown}
    if missing := [i for i in claims if str(i) not in vi]:
        print("CẢNH BÁO: narrative chưa có bản dịch:", missing)
    data = {
        "weeks": [[T, day(T)] for T in sorted(table)],
        "table": table, "history": history, "claims": claims, "posts": posts, "proof": proof,
        "floor": FLOOR,
        "stop": end,
        "cases": [[a, epoch(b), c, e] for a, b, c, e in CASES],
        "record": record(d, p),
    }  # fmt: skip
    blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    page = (HERE / "template.html").read_text().replace("/*DATA*/null", blob)
    out = HERE / "index.html"
    out.write_text(page)
    print(f"{out}: {len(page) / 1e6:.1f} MB, {len(table)} tuần, {len(claims)} narrative, "
          f"{len(posts)} bài trích, bỏ {len(named)} bài có thể nhắc tên tài khoản")  # fmt: skip


def fresh() -> bool:
    """Tệp đã dựng còn mới hơn mọi đầu vào thì chỉ cần mở."""
    out = HERE / "index.html"
    uses = [HERE / "template.html", HERE / "claims_vi.json", Path(__file__),
            Path("data/processed/direction/forecast_v2_test.parquet"),
            Path("data/processed/forecast/panel_test.parquet"),
            *Path("data/registered").glob("outcomes_so_bo_*.parquet")]  # fmt: skip
    return out.exists() and all(out.stat().st_mtime > f.stat().st_mtime for f in uses)


if __name__ == "__main__":
    if (HERE / "index.html").exists() and not Path("data/processed/topic.parquet").exists():
        print("Không có dữ liệu bài đăng: mở trang demo đã dựng sẵn.")
    elif not fresh():
        main()
    if "--no-open" not in sys.argv:
        webbrowser.open((HERE / "index.html").as_uri())
