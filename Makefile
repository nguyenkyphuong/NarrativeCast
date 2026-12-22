export PYTHONHASHSEED := 0

PY := uv run --locked python -m

.PHONY: data help setup test lint format check

help:    ## Liệt kê các lệnh
	@grep -E '^[a-z]+:.*##' $(MAKEFILE_LIST)

setup:   ## Tạo môi trường đúng theo uv.lock
	uv sync --locked

data:    ## Tải và dựng lại toàn bộ dữ liệu S2 (chạy tiếp được nếu bị ngắt)
	$(PY) narrativecast.data.download
	$(PY) narrativecast.data.clean
	$(PY) narrativecast.data.candidates
	$(PY) narrativecast.data.topic train
	$(PY) narrativecast.data.topic score
	$(PY) narrativecast.data.dataset
	$(PY) narrativecast.data.quality
	$(PY) narrativecast.data.boundary
	$(PY) narrativecast.data.topic_eval report

test:    ## Chạy toàn bộ test
	uv run --locked pytest

lint:    ## Kiểm tra lỗi và định dạng
	uv run --locked ruff check src tests
	uv run --locked ruff format --check src tests

format:  ## Tự sửa định dạng
	uv run --locked ruff check --fix src tests
	uv run --locked ruff format src tests

check: lint test  ## Lint + test
