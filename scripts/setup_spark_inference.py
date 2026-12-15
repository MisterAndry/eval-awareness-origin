"""Fetch the pinned public ARM image and original weights on the admitted second Spark."""

import argparse
from pathlib import Path

from evalaware.compute.spark_setup import setup

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("runtime", type=Path)
    parser.add_argument("credentials", type=Path)
    args = parser.parse_args()
    print(setup(args.runtime, args.credentials))
