"""Run a write-once, reproduction-first exploratory saved-score panel (EXP-023)."""

from __future__ import annotations

import argparse

from evalaware.probes.endpoint_diagnostics import run_endpoint_diagnostics


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--experiment", required=True)
    args = parser.parse_args()
    result = run_endpoint_diagnostics(args.experiment)
    print(result["status"])


if __name__ == "__main__":
    main()
