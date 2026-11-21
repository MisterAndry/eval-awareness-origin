#!/usr/bin/env python3
"""Summarize the digest-verified ADR-0082 synthetic worker receipts."""

import argparse
from pathlib import Path

from evalaware.blackbox.context_judgment_caller import publish
from evalaware.blackbox.context_judgment_cuda_batching import summarize


def main() -> None:
    """Publish the synthetic qualification result without overwriting prior evidence."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    publish(args.output, summarize(args.plan, args.source))


if __name__ == "__main__":
    main()
