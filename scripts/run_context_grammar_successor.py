"""Prepare or run EXP-047's model-free previews and early grammar admission."""

import argparse
import json
from pathlib import Path

from evalaware.blackbox import context_grammar_successor as successor
from evalaware.utils.paths import REPO_ROOT

if __name__ == "__main__":
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument("mode", choices=["prepare", "run"])
    parser.add_argument("--probe", type=Path)
    args = parser.parse_args()
    if args.mode == "prepare":
        result = successor.prepare(REPO_ROOT, args.probe)
    elif args.probe is None:
        result = successor.run(REPO_ROOT)
    else:
        parser.error("run uses the exact committed preview")
    print(json.dumps(result))
