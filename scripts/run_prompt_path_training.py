"""EXP-038 complete-budget training entry point; use only after decisive pre-use PASS."""

import argparse
from pathlib import Path

from evalaware.sft.prompt_path_training import run_training
from evalaware.utils.config import load_prompt_path_study_config


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="prompt-path-study")
    parser.add_argument("--condition", choices=["open", "blocked"], required=True)
    parser.add_argument("--seed", type=int, required=True)
    for name in ("conversations", "template-file", "eval-items", "out"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--recovery-config")
    parser.add_argument("--resume-step", type=int)
    parser.add_argument("--released", action="store_true")
    args = parser.parse_args()
    if not args.released:
        raise SystemExit("registered study release required")
    run_training(
        load_prompt_path_study_config(args.config),
        condition=args.condition,
        seed=args.seed,
        conversations=args.conversations,
        template_file=args.template_file,
        eval_items=args.eval_items,
        output=args.out,
        commit=args.commit,
        recovery_name=args.recovery_config,
        resume_step=args.resume_step,
    )


if __name__ == "__main__":
    main()
