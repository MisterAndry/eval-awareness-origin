"""Select the paired SFT format arms to the exact budget and apply D8's gate on the selected pairs.

Usage: uv run python scripts/select_sft_pairs.py [--config select-wildchat-bulk]
Prints the aggregate record (pins, funnel, D8 gate, digest; no text) and exits 1 unless the fill
and the gate pass (datasets.md 5.2.2 bulk plan: a failure stops the build for an owner packet).
"""

from __future__ import annotations

import argparse
import json

from evalaware.data.sft_selection import run_selection
from evalaware.utils.config import load_sft_selection_config


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--config", default="select-wildchat-bulk")
    args = parser.parse_args()
    record = run_selection(load_sft_selection_config(args.config))
    print(json.dumps(record, indent=1, default=float))
    return 0 if record["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
