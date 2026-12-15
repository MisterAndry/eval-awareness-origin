"""Run the synthetic MPS integration smoke."""

import argparse
from pathlib import Path

from evalaware.blackbox.qwen_runtime import smoke

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pin", type=Path)
    smoke(parser.parse_args().pin)
