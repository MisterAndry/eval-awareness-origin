"""R-E3 pre-flight: model-free D/C and D-only surface proxies; no checkpoint scoring."""

import argparse
from pathlib import Path

from evalaware.probes.format_preflight import run_preflight


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--experiment", required=True)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    run_preflight(args.experiment, args.out)


if __name__ == "__main__":
    main()
