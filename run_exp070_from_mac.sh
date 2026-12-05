#!/bin/sh
set -eu
cd "$(dirname "$0")"
export EVALAWARE_DATA_DIR=~/PythonProjects/eval-awareness-origin/data
export EVALAWARE_ARTIFACTS_DIR=~/PythonProjects/eval-awareness-origin/artifacts
export UV_NO_SYNC=1
export UV_CACHE_DIR="$PWD/uv"
export UV_PROJECT_ENVIRONMENT=~/PythonProjects/eval-awareness-origin/.venv
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$PWD/src"
export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1
export HF_DATASETS_OFFLINE=1
receipts="$EVALAWARE_ARTIFACTS_DIR/EXP-070-recovery/receipts"
if ! check_output=$(uv run --offline python scripts/run_spark_sft.py --spark dgx-spark-b check 2>&1); then
  printf '%s\n' "$check_output"
  case "$check_output" in
    *"available memory"*"< 40.0 GiB"*)
      uv run --offline python scripts/run_spark_sft.py --spark dgx-spark-b flush \
        --for train --receipts "$receipts"
      ;;
    *)
      exit 75
      ;;
  esac
else
  printf '%s\n' "$check_output"
fi
exec uv run --offline python scripts/launch_archived_sft.py \
  --commit 47e8c9b9dbd92dbe4322c179bec9ffbb17a5cae0 \
  --receipts "$receipts"
