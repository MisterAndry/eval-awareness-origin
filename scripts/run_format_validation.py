"""R-E4 only: frozen independent validation; never run this in the R-E3 plan session."""

import argparse

from evalaware.probes.format_validation import run_validation


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--experiment", required=True)
    args = parser.parse_args()
    run_validation(args.experiment)


if __name__ == "__main__":
    main()
