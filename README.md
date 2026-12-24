# NarrativeCast

Dự đoán narrative có khả năng nổi bật trong tương lai trên mạng xã hội, dựa trên biểu diễn ngữ nghĩa theo thời gian. Đề gốc: [`DE_TAI.txt`](DE_TAI.txt).

> Trạng thái: đã xong dữ liệu và biểu diễn văn bản (S0–S3); tiếp theo là phát hiện narrative (S4). Kế hoạch ở [`docs/PLAN.md`](docs/PLAN.md), quyết định ở [`docs/DECISIONS.md`](docs/DECISIONS.md).

## Cài đặt

Cần [uv](https://docs.astral.sh/uv/) và `make`. uv tự tải Python 3.12.

```bash
make setup   # môi trường đúng theo uv.lock
make data    # tải và lọc dữ liệu (cần GPU, nhiều giờ)
make embed   # nhúng văn bản
make check   # lint + test
```

## Cấu trúc

| Thư mục | Nội dung |
|---|---|
| `src/narrativecast/` | code chính |
| `tests/` | test |
| `configs/` | cấu hình (seed, đường dẫn) |
| `data/`, `logs/` | dữ liệu và log, không commit |
| `reports/` | bảng, hình, báo cáo |
| `docs/` | kế hoạch, quyết định, bàn giao |
