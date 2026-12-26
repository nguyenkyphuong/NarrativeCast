#!/bin/bash
# Đóng gói bài nộp từ commit hiện tại: mã nguồn (kèm dự báo đã lưu, demo dựng sẵn) và dữ liệu để dựng lại bảng.
set -euo pipefail
cd "$(dirname "$0")/.."
git diff --quiet HEAD || { echo "còn thay đổi chưa commit"; exit 1; }
rm -rf dist && mkdir -p dist/NarrativeCast
git archive HEAD | tar x -C dist/NarrativeCast
cd dist/NarrativeCast
# Tài liệu chuẩn bị thuyết trình và ghi chú làm việc không thuộc bài nộp.
rm -rf reports/hoc reports/slides reports/QA.md docs/HANDOFF.md docs/PLAN.md docs/GRADING_CHECKLIST.md
rm -f docs/10_sua_theo_cham.md docs/external/s10_cham_*.md
perl -pi -e 's/ Slide: \[.*$//' README.md
# Bỏ đường dẫn máy cá nhân còn trong các ghi chú.
{ grep -rlI "$HOME" . || true; } | while read -r f; do perl -pi -e 's|\Q$ENV{HOME}\E/Projects/narrativecast/||g; s|\Q$ENV{HOME}\E|~|g' "$f"; done
mkdir -p data/processed/direction
cp -p ../../data/processed/direction/forecast_v2_{val,test}.parquet data/processed/direction/
cp -p ../../demo/index.html demo/
cd ..
zip -qrX NarrativeCast_MaNguon.zip NarrativeCast
mkdir -p tam/NarrativeCast
(cd .. && tar cf - -T scripts/package_data.txt) | tar xf - -C tam/NarrativeCast
(cd tam && zip -qrX ../NarrativeCast_DuLieu.zip NarrativeCast)
rm -rf tam NarrativeCast
ls -lh
