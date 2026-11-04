"""Audit pinned prompt-path input boundaries; no training/model-scoring command."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from evalaware.sft.prompt_path import audit_inputs
from evalaware.utils.config import load_prompt_path_config


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="prompt-path")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        raise FileExistsError("admission receipt already exists")
    receipt = audit_inputs(load_prompt_path_config(args.config))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("x") as stream:
        stream.write(json.dumps(receipt, indent=2) + "\n")


if __name__ == "__main__":
    main()
