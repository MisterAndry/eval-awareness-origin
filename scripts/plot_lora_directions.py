"""Render all already-reported EXP-034 update-minus-base summaries from pinned reports."""

import argparse
from pathlib import Path

from evalaware.plotting import plot_lora_directions


def main() -> None:
    """Parse immutable figure configuration without computing any statistic."""
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--config", type=Path, required=True)
    p.add_argument("--out", type=Path)
    a = p.parse_args()
    print(plot_lora_directions(a.config, output_override=a.out))


if __name__ == "__main__":
    main()
