"""Nhúng văn bản, lưu theo tháng kèm mã băm của mô hình và văn bản.

Mỗi tháng có hai file trong `data/embeddings/<mô hình>/<đơn vị>/`:
- `<tháng>.npy`: ma trận float16 đã chuẩn hóa, dòng i ứng với dòng i của bảng đơn vị tháng đó;
- `<tháng>.json`: mã băm trọng số, mã băm văn bản (theo thứ tự), ngày phát hành, phiên bản thư viện.
Tháng nào có mã băm khớp thì được bỏ qua, nên lệnh chạy lại được khi bị ngắt. Không có bước nào học
từ dữ liệu (không chuẩn hóa theo tập, không giảm chiều), nên vector của tháng m không phụ thuộc
tháng khác.

Chạy: python -m narrativecast.embed.encode [--models qwen --kinds comment]
"""

from __future__ import annotations

import argparse
import fcntl
import hashlib
import json
import time
from contextlib import contextmanager
from datetime import UTC, datetime
from importlib.metadata import version
from pathlib import Path

import numpy as np
import polars as pl

from narrativecast.config import load_config


def file_hash(path: Path) -> str:
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def fetch(repo: str, revision: str) -> Path:
    """Tải mô hình ở đúng revision, bỏ các bản ONNX/OpenVINO/bin không dùng tới."""
    from huggingface_hub import snapshot_download

    skip = ["onnx/*", "openvino/*", "*.bin", "*.h5", "*.msgpack", "*.ot", "*.onnx", "*.pdf"]
    return Path(snapshot_download(repo, revision=revision, ignore_patterns=skip))


def weight_hashes(folder: Path) -> dict[str, str]:
    """SHA-256 của mọi file trọng số (mô hình lớn được chia thành nhiều file)."""
    return {f.name: file_hash(f) for f in sorted(folder.glob("*.safetensors"))}


def spec_hash(spec: dict, max_length: int) -> str:
    """Mã băm của mọi thứ làm đổi vector: trọng số (qua revision), câu dẫn, độ dài cắt."""
    keys = ["repo", "revision", "adapter", "adapter_revision", "prompt", "hypotheses"]
    payload = {k: spec.get(k) for k in keys} | {"max_length": max_length}
    return hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()


def texts_hash(hashes: pl.Series) -> str:
    return hashlib.sha256("\n".join(hashes).encode()).hexdigest()


def is_cached(stem: Path, spec: str, texts: str, n: int) -> bool:
    meta, matrix = stem.with_suffix(".json"), stem.with_suffix(".npy")
    if not (meta.exists() and matrix.exists()):
        return False
    if stem.with_name(f"new_{stem.name}.json").exists():  # lần ghi trước bị ngắt giữa chừng
        return False
    m = json.loads(meta.read_text())
    if m["spec_hash"] != spec or m["texts_hash"] != texts or m["n"] != n:
        return False
    return len(np.load(matrix, mmap_mode="r")) == n


def make_batches(lengths: np.ndarray, batch_tokens: int, max_batch: int = 512) -> list[np.ndarray]:
    """Xếp theo độ dài rồi cắt lô sao cho số token sau khi đệm không vượt `batch_tokens`."""
    order = np.argsort(-lengths, kind="stable")
    out, start = [], 0
    while start < len(order):
        size = int(max(1, min(max_batch, batch_tokens // max(1, lengths[order[start]]))))
        out.append(order[start : start + size])
        start += size
    return out


class Encoder:
    """Bọc SentenceTransformer: khóa revision, gắn LoRA nếu có, chia lô theo số token."""

    def __init__(self, spec: dict, max_length: int, batch_tokens: int):
        import torch
        from sentence_transformers import SentenceTransformer

        self.torch = torch
        self.device = "cuda" if torch.cuda.is_available() else "mps"
        dtype = torch.float32
        if self.device == "cuda":  # float16 trên mọi GPU để vector không phụ thuộc loại GPU
            if not spec.get("no_float16"):
                dtype = torch.float16
            elif torch.cuda.is_bf16_supported(including_emulation=False):
                dtype = torch.bfloat16
        self.dtype = str(dtype)
        folder = fetch(spec["repo"], spec["revision"])
        self.weights = weight_hashes(folder)
        self.model = SentenceTransformer(
            str(folder), device=self.device, model_kwargs={"dtype": dtype}
        )
        if spec.get("adapter"):
            from peft import PeftModel

            lora = fetch(spec["adapter"], spec["adapter_revision"])
            name = "adapter_model.safetensors"
            self.weights[name] = file_hash(lora / name)
            base = self.model[0].auto_model
            self.model[0].auto_model = PeftModel.from_pretrained(base, str(lora)).merge_and_unload()
        self.model.max_seq_length = max_length
        self.model.eval()
        self.prompt, self.max_length, self.batch_tokens = spec["prompt"], max_length, batch_tokens

    def encode(self, texts: list[str]) -> np.ndarray:
        full = [self.prompt + t for t in texts]
        ids = self.model.tokenizer(full, truncation=True, max_length=self.max_length)["input_ids"]
        lengths = np.array([len(x) for x in ids])
        parts, order = [], []
        for idx in make_batches(lengths, self.batch_tokens):
            vectors = self.model.encode(
                [full[i] for i in idx],
                prompt="",  # câu dẫn đã được ghép ở trên
                batch_size=len(idx),
                normalize_embeddings=True,
                convert_to_tensor=True,
                show_progress_bar=False,
            )
            parts.append(vectors.float())
            order.append(idx)
        stacked = self.torch.cat(parts).cpu().numpy()
        out = np.empty_like(stacked)
        out[np.concatenate(order)] = stacked
        return out.astype(np.float16)


class NliPolarity:
    """Kênh lập trường: xác suất một đơn vị kéo theo từng giả thuyết cố định (zero-shot NLI)."""

    dtype = "torch.float32"

    def __init__(self, spec: dict, max_length: int, batch_tokens: int):
        import torch
        from sentence_transformers import CrossEncoder

        self.device = "cuda" if torch.cuda.is_available() else "mps"
        folder = fetch(spec["repo"], spec["revision"])
        self.weights = weight_hashes(folder)
        self.model = CrossEncoder(str(folder), device=self.device, max_length=min(max_length, 256))
        self.hypotheses, self.batch = spec["hypotheses"], max(8, batch_tokens // 256)

    def encode(self, texts: list[str]) -> np.ndarray:
        columns = []
        for hypothesis in self.hypotheses:
            p = self.model.predict(
                [(t, hypothesis) for t in texts],
                batch_size=self.batch,
                apply_softmax=True,
                show_progress_bar=False,
            )
            columns.append(p[:, 1])  # nhãn của mô hình: contradiction, entailment, neutral
        return np.stack(columns, axis=1).astype(np.float16)


def save_hashes(stem: Path, hashes: pl.Series) -> None:
    """Mã băm từng đơn vị theo đúng thứ tự dòng, để lần sau dùng lại được từng vector."""
    pl.DataFrame({"hash": hashes}).write_parquet(stem.with_suffix(".hashes"))


def known_vectors(stem: Path, spec: str) -> dict[str, np.ndarray]:
    """Vector đã có của một tháng (mã băm → vector); rỗng nếu cache thuộc cấu hình khác."""
    names = stem.with_suffix(".json"), stem.with_suffix(".hashes"), stem.with_suffix(".npy")
    if not all(f.exists() for f in names) or json.loads(names[0].read_text())["spec_hash"] != spec:
        return {}
    meta, hashes = json.loads(names[0].read_text()), pl.read_parquet(names[1])["hash"]
    if texts_hash(hashes) != meta["texts_hash"]:
        raise ValueError(f"danh sách mã băm lệch với vector: {stem}")
    return dict(zip(hashes, np.load(names[2]), strict=True))


def publish(out: Path, month: str) -> None:
    """Đưa bộ ba file `new_<tháng>` vào chỗ thật; gọi lại được nếu lần trước bị ngắt giữa chừng.

    `new_<tháng>.json` được ghi sau cùng, nên có nó nghĩa là cả bộ mới đã đủ trên đĩa. Nó cũng được
    chuyển sau cùng: còn nó thì lần chạy sau biết phải chuyển nốt.
    """
    fresh, stem = out / f"new_{month}", out / month
    if not fresh.with_suffix(".json").exists():
        return
    for kind_of_file in (".npy", ".hashes", ".json"):
        if fresh.with_suffix(kind_of_file).exists():
            fresh.with_suffix(kind_of_file).replace(stem.with_suffix(kind_of_file))


@contextmanager
def month_lock(out: Path, month: str):
    """Không cho hai tiến trình ghi cùng một tháng (các tháng khác nhau vẫn chạy song song được)."""
    folder = out.parent / ".locks"
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / f"{out.name}_{month}").open("w") as f:
        try:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise RuntimeError(f"tiến trình khác đang ghi {out} {month}") from None
        yield


def missing_units(
    units: pl.DataFrame, spec: dict, params: dict, out: Path, extra: Path | None = None
) -> pl.DataFrame:
    """Văn bản chưa có vector, so theo (tháng, mã băm) như `encode_months`: phần cần thuê GPU."""
    mine, parts = spec_hash(spec, params["max_length"]), []
    for (month,), part in units.partition_by("month", as_dict=True, maintain_order=True).items():
        if is_cached(out / month, mine, texts_hash(part["hash"]), len(part)):
            continue
        known = set()
        for source in filter(None, (extra and extra / month, out / month)):
            known |= known_vectors(source, mine).keys()
        parts.append(
            part.filter(~pl.col("hash").is_in(list(known))).unique("hash", maintain_order=True)
        )
    return pl.concat(parts or [units.clear()]).select("month", "text", "hash")


def encode_months(
    units: pl.DataFrame,
    name: str,
    spec: dict,
    params: dict,
    out: Path,
    extra: Path | None = None,
    allow_model: bool = True,
) -> None:
    """Nhúng từng tháng của một bảng đơn vị; chỉ tải mô hình khi có văn bản chưa từng nhúng.

    Vector được dùng lại theo mã băm văn bản, từ cache cũ và từ `extra` (kết quả tải từ Colab về).
    """
    encoder = None
    mine = spec_hash(spec, params["max_length"])
    out.mkdir(parents=True, exist_ok=True)
    for (month,), part in units.partition_by("month", as_dict=True, maintain_order=True).items():
        with month_lock(out, month):
            publish(out, month)  # chuyển nốt nếu lần trước bị ngắt
            texts = texts_hash(part["hash"])
            stem = out / month
            if is_cached(stem, mine, texts, len(part)):
                continue
            start, known, weights = time.time(), {}, None
            for source in filter(None, (extra and extra / month, stem)):
                if found := known_vectors(source, mine):
                    old = json.loads(source.with_suffix(".json").read_text())
                    if weights not in (None, old["weights_sha256"]):
                        raise ValueError(f"hai nguồn vector khác trọng số: {source}")
                    weights, known = old["weights_sha256"], known | found
            todo = part.filter(~pl.col("hash").is_in(list(known))).unique(
                "hash", maintain_order=True
            )
            if len(todo):
                if not allow_model:
                    raise ValueError(f"{name} {month}: còn {len(todo)} văn bản chưa có vector")
                if encoder is None:
                    kind = NliPolarity if spec.get("hypotheses") else Encoder
                    encoder = kind(spec, params["max_length"], params["batch_tokens"])
                if weights not in (None, encoder.weights):
                    raise ValueError(
                        f"vector cũ khác trọng số với mô hình đang chạy: {name} {month}"
                    )
                weights = encoder.weights
                known |= dict(
                    zip(todo["hash"], encoder.encode(todo["text"].to_list()), strict=True)
                )
            matrix = np.stack([known[h] for h in part["hash"]])
            if not np.isfinite(matrix).all():
                raise ValueError(f"vector hỏng: {name} {month}")
            fresh = out / f"new_{month}"
            np.save(fresh.with_suffix(".npy"), matrix)
            save_hashes(fresh, part["hash"])
            meta = {
                "model": name,
                **{k: spec.get(k) for k in ("repo", "revision", "adapter", "adapter_revision")},
                "released": spec["released"],
                "prompt": spec.get("prompt"),
                "hypotheses": spec.get("hypotheses"),
                "weights_sha256": weights,
                "spec_hash": mine,
                "texts_hash": texts,
                "n": len(part),
                "dim": int(matrix.shape[1]),
                "encoded_now": len(todo),
                "device": encoder.device if encoder else None,  # None: mọi vector đều dùng lại
                "dtype": encoder.dtype if encoder else str(matrix.dtype),
                "versions": {
                    p: version(p) for p in ("torch", "transformers", "sentence-transformers")
                },
            }
            draft = out / f"draft_{month}.json"
            draft.write_text(json.dumps(meta, indent=1, ensure_ascii=False))
            draft.replace(fresh.with_suffix(".json"))
            publish(out, month)
            print(f"{name} {month}: {len(part)} trong {time.time() - start:.0f} giây", flush=True)


def load_embeddings(folder: Path, units: pl.DataFrame, spec: dict, max_length: int) -> np.ndarray:
    """Đọc vector theo đúng thứ tự dòng của `units`.

    Báo lỗi nếu cache lệch với văn bản hoặc với cấu hình mô hình hiện tại, và nếu các tháng nằm
    xen kẽ (khi đó ghép theo tháng sẽ làm lệch dòng).
    """
    if not units["month"].is_sorted():
        raise ValueError("bảng đơn vị phải được sắp theo tháng")
    mine, parts = spec_hash(spec, max_length), []
    for (month,), part in units.partition_by("month", as_dict=True, maintain_order=True).items():
        if not is_cached(folder / month, mine, texts_hash(part["hash"]), len(part)):
            raise ValueError(f"cache thiếu hoặc lệch: {folder} {month}")
        parts.append(np.load(folder / f"{month}.npy"))
    if sum(map(len, parts)) != len(units):
        raise ValueError(f"số vector lệch với số đơn vị: {folder}")
    return np.concatenate(parts)


def corpus_embeddings(cfg: dict, role: str = "main") -> tuple[pl.DataFrame, np.ndarray]:
    """Bảng đơn vị và vector của tập chính. `role` là một mục trong `embedding.chosen`."""
    e = cfg["embedding"]
    model, kind = e["chosen"][role].split("/")
    units = pl.read_parquet(Path(cfg["paths"]["processed"]) / "units" / f"{kind}.parquet")
    folder = Path(cfg["paths"]["embeddings"]) / model / kind
    return units, load_embeddings(folder, units, e["models"][model], e["max_length"])


def corpus_window(
    cfg: dict, start: int, end: int, role: str = "main", after_dev: bool = False
) -> tuple[pl.DataFrame, np.ndarray]:
    """Đơn vị và vector (float32) của các bài có start ≤ t < end, tính bằng giây UTC.

    Chỉ đọc những tháng cần từ đĩa. Tại origin T hãy gọi với end = T: không bài nào đăng từ T trở đi
    lọt vào. Bảng trả về cùng thứ tự dòng với ma trận và có sẵn `t, author, root, parent, type` của
    bài (type 1 là bài gốc, 2 là bình luận). Muốn vượt mốc
    phát triển (01/07/2025) phải ghi rõ `after_dev=True`.
    """
    if start >= end:
        raise ValueError("khoảng thời gian rỗng")
    if end > cfg["data"]["dev_end_epoch"] and not after_dev:
        raise ValueError("khoảng thời gian vượt giai đoạn phát triển: cần after_dev=True")
    e = cfg["embedding"]
    model, kind = e["chosen"][role].split("/")
    folder = Path(cfg["paths"]["embeddings"]) / model / kind
    first, last = (datetime.fromtimestamp(s, UTC).strftime("%Y-%m") for s in (start, end - 1))
    table = pl.scan_parquet(Path(cfg["paths"]["processed"]) / "units" / f"{kind}.parquet")
    table = table.filter(pl.col("month").is_between(pl.lit(first), pl.lit(last))).collect()
    meta = pl.scan_parquet(Path(cfg["paths"]["processed"]) / "topic.parquet")
    meta = meta.select("t", "author", "root", "parent", "type", post_id="id").filter(
        pl.col("post_id").is_in(table["post_id"].unique().implode())
    )
    table = table.join(meta.collect(), on="post_id", how="left", maintain_order="left")
    inside = pl.scan_parquet(Path(cfg["paths"]["processed"]) / "topic.parquet")
    inside = inside.filter(pl.col("t").is_between(start, end, closed="left")).select("id").collect()
    if table["t"].null_count() or not inside["id"].is_in(table["post_id"].implode()).all():
        raise ValueError("đơn vị lệch với tập chính: chạy lại narrativecast.embed.units")
    mine, units, parts = spec_hash(e["models"][model], e["max_length"]), [], []
    for (month,), part in table.partition_by("month", as_dict=True, maintain_order=True).items():
        if not is_cached(folder / month, mine, texts_hash(part["hash"]), len(part)):
            raise ValueError(f"cache thiếu hoặc lệch: {folder} {month}")
        inside = part["t"].is_between(start, end, closed="left").to_numpy()
        matrix = np.load(folder / f"{month}.npy", mmap_mode="r")
        units.append(part.filter(inside))
        parts.append(matrix[np.flatnonzero(inside)].astype(np.float32))
    if not parts:
        raise ValueError("không có bài nào trong khoảng thời gian này")
    return pl.concat(units), np.concatenate(parts)


def run() -> None:
    cfg = load_config()
    params = cfg["embedding"]
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", help="mặc định: các phương án trong embedding.chosen")
    ap.add_argument("--kinds", nargs="+")
    ap.add_argument("--units", default=str(cfg["paths"]["processed"] / "units"))
    ap.add_argument("--out", default=str(cfg["paths"]["embeddings"]))
    ap.add_argument("--extra", help="cache khác có thể lấy lại vector, cùng cấu trúc với --out")
    ap.add_argument("--no-model", action="store_true", help="chỉ ghép; thiếu vector thì báo lỗi")
    ap.add_argument("--missing", help="chỉ ghi văn bản chưa có vector vào <thư mục>/<mô hình>/")
    args = ap.parse_args()
    if args.models:
        jobs = [(m, k) for m in args.models for k in args.kinds]
    else:
        jobs = [tuple(v.split("/")) for v in params["chosen"].values()]
    for name, kind in jobs:
        units = pl.read_parquet(Path(args.units) / f"{kind}.parquet")
        extra = Path(args.extra) / name / kind if args.extra else None
        out = Path(args.out) / name / kind
        if args.missing:
            todo = missing_units(units, params["models"][name], params, out, extra)
            folder = Path(args.missing) / name
            folder.mkdir(parents=True, exist_ok=True)
            todo.write_parquet(folder / f"{kind}.parquet")
            print(f"{name}/{kind}: {len(units)} đơn vị, thiếu {len(todo)} văn bản")
            continue
        encode_months(units, name, params["models"][name], params, out, extra, not args.no_model)


if __name__ == "__main__":
    run()
