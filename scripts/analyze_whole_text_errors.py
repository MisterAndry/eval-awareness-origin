"""Replay EXP-051 and describe saved whole/full execution errors without model calls."""

import argparse
import json
from pathlib import Path

from evalaware.blackbox.whole_text_errors import load, run
from evalaware.utils.paths import REPO_ROOT

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    args = parser.parse_args()
    result = run(REPO_ROOT, args.config)
    output = REPO_ROOT / load(args.config).output
    with output.open("x") as f:
        f.write(json.dumps(result, indent=2, allow_nan=False) + "\n")
    print("Exact reproduction passed; descriptive output:", output)
