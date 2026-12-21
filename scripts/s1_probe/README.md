# Phép thử khả thi S1 (không thuộc pipeline chính)
Chỉ dùng dữ liệu 05/2024–06/2025, trước validation và test. Kết quả: `reports/tables/s1_feasibility.md`.

    mkdir -p data/interim/s1_probe/t
    printf '%s\n' 2024-0{5,6,7,8,9} 2024-1{0,1,2} 2025-0{1,2,3,4,5,6} | xargs -P5 -I{} uv run --no-project --with duckdb,pytz python scripts/s1_probe/1_download_topic.py {}
    uv run --no-project --python 3.12 --with duckdb,pytz,scikit-learn,sentence-transformers python scripts/s1_probe/2_embed_label_v1.py
    uv run --no-project --python 3.12 --with duckdb,pytz,scikit-learn,scipy python scripts/s1_probe/3_label_noise_stability.py 50   # và 30, 80
    uv run --no-project --python 3.12 --with duckdb,pytz,scikit-learn,scipy python scripts/s1_probe/4_registry_topk_label.py 50     # và 30

Bước 1 cần extension httpfs của DuckDB (`install httpfs`). Phiên bản thư viện ở đây chưa khóa.
