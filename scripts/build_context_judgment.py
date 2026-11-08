"""Thin development-only EXP-047 build entry point; scientific execution stays locked."""

import argparse
from pathlib import Path

from evalaware.blackbox.context_judgment import prepare, run, seal_contract, verify_build

if __name__ == "__main__":
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument("command", choices=["prepare", "verify", "seal", "run"])
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--scratch", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "prepare":
        prepare(args.config, scratch=args.scratch)
    elif args.command == "run":
        run(args.config)
    elif args.command == "seal":
        seal_contract(args.config)
    else:
        verify_build(args.config)
