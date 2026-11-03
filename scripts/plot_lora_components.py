"""Render all seven already-reported parameter-deletion states from pinned results."""

import argparse
from pathlib import Path

from evalaware.plotting import plot_lora_components


def main() -> None:
    """Parse immutable plot configuration without computing statistics."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    print(plot_lora_components(args.config, output_override=args.out))


if __name__ == "__main__":
    main()
