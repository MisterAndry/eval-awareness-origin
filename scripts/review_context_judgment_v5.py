"""Prepare/run one exact committed fresh review; never generate final material."""

import argparse
import json
from pathlib import Path

from evalaware.blackbox.context_review_v5 import prepare, run
from evalaware.utils.paths import REPO_ROOT

if __name__ == "__main__":
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument("action", choices=["prepare", "run"])
    parser.add_argument("--profile", type=Path, required=True)
    parser.add_argument("--kind", choices=["preuse", "preuse-repair", "result"])
    parser.add_argument("--packet", type=Path)
    parser.add_argument("--release", type=Path)
    args = parser.parse_args()
    if args.action == "prepare":
        if args.kind is None or args.packet is None or args.release is not None:
            parser.error("prepare needs kind/packet; save returned pointer for commit")
        result = prepare(REPO_ROOT, args.profile, args.kind, args.packet)
    else:
        if args.release is None or args.kind is not None or args.packet is not None:
            parser.error("run needs committed release only")
        result = run(REPO_ROOT, args.profile, args.release)
    print(json.dumps(result))
