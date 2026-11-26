"""Run a single ADR-0083 receipt-economy phase on the local checkpoints."""

import argparse
from pathlib import Path

from evalaware.blackbox.review_information_run import run

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=["profile", "development", "final"])
    parser.add_argument(
        "--config", type=Path, default=Path("configs/evals/review-information.yaml")
    )
    args = parser.parse_args()
    run(args.config, args.phase)
