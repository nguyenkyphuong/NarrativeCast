export PYTHONHASHSEED := 0

.PHONY: help setup test lint format check

help:    ## Liệt kê các lệnh
	@grep -E '^[a-z]+:.*##' $(MAKEFILE_LIST)

setup:   ## Tạo môi trường đúng theo uv.lock
	uv sync --locked

test:    ## Chạy toàn bộ test
	uv run --locked pytest

lint:    ## Kiểm tra lỗi và định dạng
	uv run --locked ruff check src tests
	uv run --locked ruff format --check src tests

format:  ## Tự sửa định dạng
	uv run --locked ruff check --fix src tests
	uv run --locked ruff format src tests

check: lint test  ## Lint + test
