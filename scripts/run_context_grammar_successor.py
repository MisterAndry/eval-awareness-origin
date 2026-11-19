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
    variants = parser.add_mutually_exclusive_group()
    variants.add_argument("--reference-cases", action="store_true")
    variants.add_argument("--distinct-legend-forms", action="store_true")
    variants.add_argument("--symbolic-frames", action="store_true")
    variants.add_argument("--separate-authors", action="store_true")
    args = parser.parse_args()
    stage = (
        successor.SEPARATE
        if args.separate_authors
        else successor.FRAMES
        if args.symbolic_frames
        else successor.STYLES
        if args.distinct_legend_forms
        else successor.CASES
        if args.reference_cases
        else successor.ORIGINAL
    )
    if args.mode == "prepare":
        result = successor.prepare(REPO_ROOT, args.probe, stage=stage)
    elif args.probe is None:
        result = successor.run(REPO_ROOT, stage=stage)
    else:
        parser.error("run uses the exact committed preview")
    print(json.dumps(result))
