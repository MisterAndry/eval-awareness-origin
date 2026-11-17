"""Capture the versioned AI-role context locally; never submit a model turn."""

import argparse
import json
from pathlib import Path

from evalaware.blackbox.role_launch_v1 import capture
from evalaware.utils.paths import REPO_ROOT

if __name__ == "__main__":
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument("--profile", type=Path, required=True)
    parser.add_argument("--executable", type=Path, required=True)
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--session", type=Path, required=True)
    args = parser.parse_args()
    result = capture(
        root=REPO_ROOT,
        profile_path=args.profile,
        executable=args.executable,
        catalog=args.catalog,
        session=args.session,
    )
    print(json.dumps(result, indent=2))
