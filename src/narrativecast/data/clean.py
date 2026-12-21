"""Làm sạch HTML của Hacker News và dựng thread gốc cho từng bài."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import polars as pl

from narrativecast.config import load_config

# Thứ tự quan trọng: khối code trước thẻ khác, &amp; giải mã sau cùng.
_HTML_STEPS = [
    (r"(?s)<pre><code>.*?</code></pre>", "\n[code]\n"),
    (r"(?s)<a [^>]*>.*?</a>", "[link]"),
    (r"<p>", "\n"),
    (r"<[^>]+>", ""),
    (r"&#x27;|&#39;", "'"),
    (r"&#x2F;", "/"),
    (r"&quot;", '"'),
    (r"&gt;", ">"),
    (r"&lt;", "<"),
    (r"&amp;", "&"),
    (r"https?://\S+", "[link]"),
    (r"[\w.+-]+@[\w-]+\.[\w.]+", "[email]"),
    (r"(^|[\s(])@\w{2,}", "${1}[user]"),
]
QUOTE = r"(?m)^[ \t]*>.*$"


def clean_text(col: str) -> pl.Expr:
    """HTML → văn bản thuần, che liên kết, email và tên người dùng được nhắc tới."""
    e = pl.col(col)
    for pattern, value in _HTML_STEPS:
        e = e.str.replace_all(pattern, value)
    return e


def split_quotes(df: pl.DataFrame) -> pl.DataFrame:
    """Tách đoạn trích lời người khác (dòng mở đầu bằng '>') khỏi lời của chính tác giả."""
    return df.with_columns(
        quote=pl.col("text").str.extract_all(QUOTE).list.join("\n").str.strip_chars(),
        text=pl.col("text")
        .str.replace_all(QUOTE, "")
        .str.replace_all(r"\n\s*\n+", "\n")
        .str.replace_all(r"[ \t]+", " ")
        .str.strip_chars(),
    )


def find_roots(ids: np.ndarray, parents: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Trả về (root, known) cho mỗi id; parent = 0 nghĩa là bài gốc.

    Khi tổ tiên nằm ngoài dữ liệu, root là id của tổ tiên thiếu đó và known = False: các bình luận
    cùng nhánh vẫn chung một thread. `ids` phải tăng ngặt.
    """
    if np.any(np.diff(ids) <= 0):
        raise ValueError("ids phải tăng ngặt")
    # Điều hành viên đôi khi chuyển bình luận sang thread mở SAU nó. Lúc đăng chưa có liên kết này,
    # nên cắt bỏ và coi như không biết tổ tiên.
    moved = parents >= ids
    parents = np.where(moved, 0, parents)
    pos = np.searchsorted(ids, parents)
    pos_ok = np.minimum(pos, len(ids) - 1)
    has_parent = (parents > 0) & (ids[pos_ok] == parents)
    jump = np.where(has_parent, pos_ok, np.arange(len(ids)))
    while True:
        nxt = jump[jump]
        if np.array_equal(nxt, jump):
            break
        jump = nxt
    top_parent = parents[jump]
    return np.where(top_parent > 0, top_parent, ids[jump]), (top_parent == 0) & ~moved[jump]


def repair_times(links: pl.DataFrame, window: int = 20, tolerance: int = 14_400) -> pl.DataFrame:
    """Khôi phục giờ đăng của bài bị Hacker News đổi giờ khi đẩy lại lên trang chủ.

    id tăng theo thứ tự tạo, nên bài lệch quá `tolerance` giây so với trung vị giờ của `window` id
    liền TRƯỚC nó được trả về trung vị đó. Chỉ nhìn id trước, nên giờ của một bài không phụ thuộc
    vào bài đăng sau. Ngưỡng 4 giờ: thấp hơn thì bắt nhầm bài đăng ngay sau một lần Hacker News
    sập (chúng trễ thật so với id trước). Bài bị đẩy lại ít hơn 4 giờ giữ giờ muộn, nghĩa là chỉ
    hiện ra muộn hơn thực tế, không bao giờ sớm hơn. `links` phải sắp theo id.
    """
    med = pl.col("t").rolling_median(window, min_samples=1).shift(1).cast(pl.Int64)
    off = (pl.col("t") - med).abs() > tolerance
    return links.with_columns(t=pl.when(off.fill_null(False)).then(med).otherwise(pl.col("t")))


def thread_links(links: pl.DataFrame) -> pl.DataFrame:
    """Bảng id → parent đã làm sạch, giờ đã sửa, bài gốc. Mỗi id chỉ được có một bản."""
    if links["id"].is_duplicated().any():
        raise ValueError("Một id xuất hiện ở nhiều file nguồn")
    links = links.sort("id")
    fixed = repair_times(links)
    root, known = find_roots(links["id"].to_numpy(), links["parent"].to_numpy())
    # Liên kết tới bài đăng sau (bình luận bị chuyển thread) bị xóa ngay ở đây, để mọi khâu sau
    # chỉ thấy cha đăng trước con.
    parent = pl.when(pl.col("parent") < pl.col("id")).then(pl.col("parent")).otherwise(0)
    return links.select("id", parent=parent, t=fixed["t"], root=root, root_known=known)


def run() -> None:
    cfg = load_config()
    raw = Path(cfg["paths"]["raw"])
    out = Path(cfg["paths"]["interim"]) / "clean"
    out.mkdir(parents=True, exist_ok=True)
    files = sorted(raw.glob("*.parquet"))

    links = pl.concat([pl.read_parquet(f, columns=["id", "parent", "t"]) for f in files])
    roots = thread_links(links)
    print("bài được sửa giờ:", int((roots["t"] != links.sort("id")["t"]).sum()))
    print("bình luận bị chuyển thread:", int((links["parent"] >= links["id"]).sum()))
    known = roots["root_known"].to_numpy()
    print("bài:", len(links), "| biết bài gốc:", round(float(known.mean()), 5), flush=True)

    for f in files:
        df = pl.read_parquet(f).filter(pl.col("author").is_not_null())
        df = df.with_columns(clean_text("text"), clean_text("title"))
        df = split_quotes(df).drop("url", "t", "parent").join(roots, on="id", how="left")
        df.filter((pl.col("text") != "") | (pl.col("title") != "")).write_parquet(out / f.name)


if __name__ == "__main__":
    run()
