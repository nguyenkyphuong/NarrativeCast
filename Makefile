export PYTHONHASHSEED := 0

PY := uv run --locked python -m

.PHONY: data embed embed-eval narratives narratives-report forecast semantic direction analysis demo report slides help setup test lint format check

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

narratives: ## Dựng lại kho, câu và điểm S4 (cần GPU: đặt NC_SSH hoặc NC_SESSION; ~1 giờ trên 4x RTX 4090)
	./scripts/s4_full.sh 2026-12-14

TUNE := 2023-07-03 2023-10-02 2024-02-05 2024-06-03 2024-10-07 2025-01-06 2025-03-31 2025-06-02
HOLD := 2023-09-04 2024-04-01 2024-08-05 2024-12-02 2025-05-05
narratives-report: ## Dựng lại bảng và hình S4 từ kho đã chấm (chỉ train)
	$(PY) narrativecast.narratives.compare verified --origins $(HOLD)
	$(PY) narrativecast.narratives.gate report accept2
	$(PY) narrativecast.narratives.compare coverage --origins $(sort $(TUNE) $(HOLD))
	uv run --locked python scripts/s4_candidates.py > reports/tables/s4_candidates.md
	$(PY) narrativecast.narratives.timeline

forecast: ## Nhãn, baseline và bảng S5 trên train rồi validation (~10 phút mỗi phần trên máy M4)
	./scripts/s5_forecast.sh train
	uv run --locked python scripts/s5_horizon.py > reports/tables/s5_horizon.md
	$(PY) narrativecast.forecast.report labels
	$(PY) narrativecast.forecast.report mde
	./scripts/s5_forecast.sh val

semantic: ## Tầng ngữ nghĩa S6 trên train: đặc trưng, λ̂, bảng thử, MDE (~5 phút; cần make forecast trước)
	$(PY) narrativecast.forecast.semantic train
	$(PY) narrativecast.forecast.intensity train
	$(PY) narrativecast.forecast.trial
	$(PY) narrativecast.forecast.final train

direction: ## Mô hình dự báo hướng S6b, bản 2, train rồi validation (~15 phút, cần GPU mps; cần make semantic trước)
	$(PY) narrativecast.direction.run train v2
	$(PY) narrativecast.direction.run val v2
	uv run --locked python scripts/s6b_after.py calibrate train
	uv run --locked python scripts/s6b_after.py calibrate val

analysis: ## Bảng phân tích S7 từ dự báo và lô đọc đã lưu (~1 phút trên CPU; không chạy lại mô hình)
	test -f data/interim/s6b/second_panel.parquet || uv run --locked python scripts/explore/s7_h6_second.py > reports/tables/s7_h6_second.txt
	uv run --locked python scripts/explore/s7_noise.py
	uv run --locked python scripts/s7_power.py
	uv run --locked python scripts/s7_halves.py val
	uv run --locked python scripts/s7_halves.py test
	uv run --locked python scripts/s7_errors.py
	uv run --locked python scripts/s7_level.py
	uv run --locked python scripts/s7_arbiter.py report val
	uv run --locked python scripts/s7_arbiter.py report test
	uv run --locked python scripts/s10_shift_past.py
	uv run --locked python scripts/s7_system.py

demo:    ## Mở demo trong trình duyệt, dựng từ dự báo đã lưu (~10 giây, CPU, không cần mạng)
	uv run --locked --offline python demo/build.py

test:    ## Chạy toàn bộ test
	uv run --locked pytest

lint:    ## Kiểm tra lỗi và định dạng
	uv run --locked ruff check src tests
	uv run --locked ruff format --check src tests

format:  ## Tự sửa định dạng
	uv run --locked ruff check --fix src tests
	uv run --locked ruff format src tests

check: lint test  ## Lint + test

report:  ## Kiểm số rồi dựng PDF báo cáo (cần tectonic: brew install tectonic)
	uv run --locked python scripts/s9_top5.py > reports/tables/s9_top5.md
	uv run --locked python scripts/s9_figures.py
	uv run --locked python scripts/s9_check_numbers.py
	cd reports/paper && tectonic -X compile report.tex && tectonic -X compile report_en.tex && tectonic -X compile aiti.tex

slides:  ## Dựng PDF slide
	cd reports/slides && tectonic -X compile slides.tex

.PHONY: nop
nop: ## bản nộp có mã số và email (cần ba tệp *_nop.tex chỉ có trên máy)
	mkdir -p reports/nop
	cd reports/paper && tectonic -X compile report_nop.tex --outdir ../nop && tectonic -X compile report_en_nop.tex --outdir ../nop
	cd reports/paper && tectonic -X compile aiti.tex --outdir ../nop
	cd reports/slides && tectonic -X compile slides_nop.tex --outdir ../nop

.PHONY: quick reproduce package numbers
numbers:
	uv run --locked python scripts/s9_top5.py > reports/tables/s9_top5.md
	uv run --locked python scripts/s9_figures.py
	uv run --locked python scripts/s9_check_numbers.py

quick: setup test numbers demo  ## MỘT LỆNH, chỉ cần gói mã nguồn: cài đặt, test, vẽ lại hình, kiểm số, mở demo

reproduce: setup test  ## MỘT LỆNH, cần thêm gói dữ liệu: dựng lại các bảng phân tích S7 rồi so với bảng gốc (~5 phút)
	rm -rf logs/tables_goc && mkdir -p logs && cp -R reports/tables logs/tables_goc
	$(MAKE) analysis numbers
	diff -r logs/tables_goc reports/tables && echo "ĐẠT: các bảng phân tích dựng lại giống hệt bảng gốc"

package: ## Đóng gói bài nộp vào dist/
	./scripts/package.sh

hoc: ## Tài liệu cho thành viên nhóm học (không thuộc bài nộp)
	cd reports/hoc && tectonic -X compile tai_lieu_hoc.tex
