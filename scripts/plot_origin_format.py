"""Render all eight already-reported signed origin/format families from pinned reports."""

import argparse
from pathlib import Path

from evalaware.plotting import plot_origin_format


def main() -> None:
    """Parse source/output configuration; never overwrite an existing result."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    print(plot_origin_format(args.config, output_override=args.out))


if __name__ == "__main__":
    main()
