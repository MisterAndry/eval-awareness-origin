"""Prepare or run an exact EXP-047 custodian adjudication."""

import argparse
import json
from pathlib import Path

from evalaware.blackbox import context_custody_replay_v5 as custody
from evalaware.utils.paths import REPO_ROOT

if __name__ == "__main__":
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument("mode", choices=["prepare", "run"])
    parser.add_argument("--session", type=Path)
    parser.add_argument("--reference-candidate", action="store_true")
    args = parser.parse_args()
    if args.mode == "prepare" and args.session is not None:
        result = custody.prepare(
            REPO_ROOT, args.session, reference_candidate=args.reference_candidate
        )
    elif args.mode == "run" and args.session is None:
        result = custody.run(REPO_ROOT, reference_candidate=args.reference_candidate)
    else:
        parser.error("prepare needs an external session; run uses the exact committed session")
    print(json.dumps(result))
