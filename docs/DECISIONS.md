# DECISIONS — nhật ký quyết định (phục vụ báo cáo và vấn đáp)
Định dạng: `YYYY-MM-DD | Giai đoạn | Quyết định | Lý do | Phương án đã loại`


2026-12-21 | S0 | Quản lý môi trường bằng uv: `pyproject.toml` + `uv.lock` (commit), cài bằng `uv sync --locked` | Khóa phiên bản và hash của mọi gói, kể cả gói gián tiếp; `--locked` báo lỗi nếu lock lệch với pyproject. Nguồn: https://docs.astral.sh/uv/concepts/projects/sync/ | pip + requirements.txt (không tự khóa gói gián tiếp); conda (chưa cần gói ngoài PyPI)
2026-12-21 | S0 | Python 3.12 (`==3.12.*`) | Thử `uv pip compile --only-binary :all:` với torch, sentence-transformers, bertopic, umap-learn, hdbscan, lightgbm, xgboost, river, streamlit: 3.11–3.14 đều phân giải được, nên chọn bản giữa, tránh cả bản cũ lẫn bản quá mới. Đây là phép thử tương thích, KHÔNG phải lựa chọn phương pháp | 3.11 (kéo theo numpy/scikit-learn cũ hơn); 3.13, 3.14 (dùng được, nhưng không có lợi ích cần đến)
2026-12-21 | S0 | Chỉ cài numpy, pyyaml, pytest, ruff; thư viện ML thêm bằng `uv add` khi S1+ chọn xong | Tránh áp sẵn phương pháp trước tổng quan tài liệu; môi trường nhẹ | Cài sẵn cả bộ ML
2026-12-21 | S0 | Seed và đường dẫn đặt ở `configs/default.yaml`; `seed_everything` trả về Generator để truyền tường minh; Makefile đặt PYTHONHASHSEED=0 | Một nơi duy nhất cho cấu hình, chạy lại được | Hydra (thừa ở quy mô này); hằng số rải trong code
2026-12-21 | S0 | Sửa `scripts/ask_agy.sh`: mở rộng mảng rỗng an toàn | bash 3.2 mặc định của macOS báo "unbound variable" khi không đặt AGY_MODEL | Yêu cầu cài bash mới
