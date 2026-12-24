export PYTHONHASHSEED := 0

PY := uv run --locked python -m

.PHONY: data embed embed-eval help setup test lint format check

help:    ## Liệt kê các lệnh
	@grep -E '^[a-z-]+:.*##' $(MAKEFILE_LIST)

setup:   ## Tạo môi trường đúng theo uv.lock
	uv sync --locked

data:    ## Tải và dựng lại toàn bộ dữ liệu S2 (chạy tiếp được nếu bị ngắt; quá lâu thì mới dùng scripts/s2_colab.sh)
	$(PY) narrativecast.data.download
	$(PY) narrativecast.data.clean
	$(PY) narrativecast.data.candidates
	$(PY) narrativecast.data.topic weights
	$(PY) narrativecast.data.topic train
	$(PY) narrativecast.data.topic score
	$(PY) narrativecast.data.dataset
	$(PY) narrativecast.data.quality
	$(PY) narrativecast.data.boundary
	$(PY) narrativecast.data.topic_eval report --if-same

embed:   ## Cắt đơn vị và nhúng toàn bộ tập chính (bỏ qua tháng đã có; quá lâu thì mới dùng scripts/s3_colab.sh)
	$(PY) narrativecast.embed.units
	$(PY) narrativecast.embed.encode

EVAL := data/interim/s3_eval
embed-eval: ## Dựng lại bảng so sánh biểu diễn S3 từ nhãn đã commit
	$(PY) narrativecast.embed.pairs sample
	$(PY) narrativecast.embed.encode --units $(EVAL)/units --out $(EVAL)/emb --models minilm mpnet stance gemma qwen qwen_stance --kinds comment passage sentence opinion
	$(PY) narrativecast.embed.encode --units $(EVAL)/units --out $(EVAL)/emb --models polarity --kinds opinion
	$(PY) narrativecast.embed.encode --units $(EVAL)/units --out $(EVAL)/emb --models qwen4b_stance --kinds comment
	$(PY) narrativecast.embed.evaluate
	$(PY) narrativecast.embed.confirm report
	$(PY) narrativecast.embed.confirm report round2

test:    ## Chạy toàn bộ test
	uv run --locked pytest

lint:    ## Kiểm tra lỗi và định dạng
	uv run --locked ruff check src tests
	uv run --locked ruff format --check src tests

format:  ## Tự sửa định dạng
	uv run --locked ruff check --fix src tests
	uv run --locked ruff format src tests

check: lint test  ## Lint + test
