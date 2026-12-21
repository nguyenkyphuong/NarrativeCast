#!/bin/zsh
# Chạy lại S2 sau khi sửa rò rỉ (cha bị chuyển thread, sửa giờ nhân quả).
set -e
cd "$(dirname $0)/.."
PY=(uv run --locked python -m)
$PY narrativecast.data.clean
$PY narrativecast.data.candidates
$PY narrativecast.data.topic train
$PY narrativecast.data.topic score
$PY narrativecast.data.dataset
$PY narrativecast.data.quality
$PY narrativecast.data.boundary
