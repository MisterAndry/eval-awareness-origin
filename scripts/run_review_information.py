"""Run a single ADR-0083 receipt-economy phase on the local checkpoints."""

import argparse

from evalaware.blackbox.review_information_run import REGISTERED_CONFIG, run

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=["profile", "development", "final"])
    args = parser.parse_args()
    run(REGISTERED_CONFIG, args.phase)
