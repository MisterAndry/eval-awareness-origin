"""Capability-degradation controls for a checkpoint or adapter.

Usage:
  uv run python scripts/run_eval.py --model-path <path-or-hf-id> --tasks mmlu,ifeval --limit 200
"""

from __future__ import annotations

import argparse
from pathlib import Path

from evalaware.evals.capability import run_lm_eval


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--model-path", required=True)
    ap.add_argument("--tasks", default="mmlu,ifeval")
    ap.add_argument("--num-fewshot", type=int, default=None)
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--out", type=Path, default=None)
    args = ap.parse_args()
    print(
        run_lm_eval(
            args.model_path,
            args.tasks.split(","),
            num_fewshot=args.num_fewshot,
            limit=args.limit,
            output_json=args.out,
        )
    )


if __name__ == "__main__":
    main()
