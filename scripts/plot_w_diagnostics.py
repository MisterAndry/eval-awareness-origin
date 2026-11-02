"""Render a pinned reported-only overview of saved W/context diagnostic quantities."""

import argparse
from pathlib import Path

from evalaware.plotting import plot_diagnostic_overview


def main() -> None:
    """Parse the visual config and optional scratch output; existing outputs are immutable."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    print(plot_diagnostic_overview(args.config, output_override=args.out))


if __name__ == "__main__":
    main()
