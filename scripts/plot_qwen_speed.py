"""Render or verify the registered speed figure from the saved results."""

import argparse
from pathlib import Path

from evalaware.blackbox.qwen_speed_plot import plot

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path)
    plot(parser.parse_args().config)
