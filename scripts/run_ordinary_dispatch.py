"""Run one registered local phase of EXP-049."""

import argparse

from evalaware.blackbox.ordinary_dispatch_run import run

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=["profile", "final"])
    run(parser.parse_args().phase)
