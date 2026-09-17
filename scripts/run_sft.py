"""Launch one SFT run with the frozen recipe.

Usage: uv run python scripts/run_sft.py --condition curated --seed 0 [--cloud] [--lora-r 128]
Local runs are for debugging only (AGENTS.md section 10); measured runs use --cloud (Modal).
"""

from __future__ import annotations

import argparse

from evalaware.sft.train import run_sft
from evalaware.utils.config import load_sft_condition, load_sft_recipe
from evalaware.utils.paths import ARTIFACTS_DIR


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--condition", required=True)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--lora-r", type=int, default=None, help="rank sweep only; record in README")
    ap.add_argument("--cloud", action="store_true", help="run on Modal")
    args = ap.parse_args()

    recipe = load_sft_recipe()
    condition = load_sft_condition(args.condition)
    if args.cloud:
        from evalaware.sft.modal_app import build_app

        app, train_remote = build_app()
        with app.run():
            print(train_remote.remote(condition.id, args.seed, args.lora_r))
        return
    out = ARTIFACTS_DIR / "sft" / f"{condition.id}-seed{args.seed}"
    print(run_sft(recipe, condition, args.seed, out, lora_r=args.lora_r))


if __name__ == "__main__":
    main()
