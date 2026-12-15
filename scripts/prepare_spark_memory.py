"""Use the reviewed initial exclusive memory boundary once, on Spark-B only."""

import argparse
from pathlib import Path

from evalaware.compute.spark_exclusive import connect, prepare_memory

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path)
    parser.add_argument("credentials", type=Path)
    args = parser.parse_args()
    print(prepare_memory(*connect(args.config, args.credentials)))
