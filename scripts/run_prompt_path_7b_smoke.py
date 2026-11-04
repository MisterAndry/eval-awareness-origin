"""Run one separately registered EXP-037 actual 7B/LoRA engineering prefix."""

from __future__ import annotations

import argparse
from pathlib import Path

from evalaware.sft.prompt_path_7b import run_training_prefix
from evalaware.utils.config import load_prompt_path_7b_smoke_config


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="prompt-path-7b-smoke")
    parser.add_argument("--condition", choices=["open", "blocked"], required=True)
    parser.add_argument("--conversations", type=Path, required=True)
    parser.add_argument("--template-file", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--released", action="store_true")
    args = parser.parse_args()
    if not args.released:
        parser.error("actual training needs the recorded owner release")
    run_training_prefix(
        load_prompt_path_7b_smoke_config(args.config),
        condition=args.condition,
        conversations=args.conversations,
        template_file=args.template_file,
        output=args.out,
        commit=args.commit,
    )


if __name__ == "__main__":
    main()
