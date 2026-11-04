"""Run the reviewed EXP-036 random OLMo CPU smoke; no pretrained model or training command."""

from __future__ import annotations

import argparse
import json
import resource
from pathlib import Path

from evalaware.sft.prompt_path_smoke import run_smoke
from evalaware.utils.config import load_prompt_path_config, load_prompt_path_smoke_config


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="prompt-path-smoke")
    parser.add_argument("--graph-config", default="prompt-path")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        raise FileExistsError("smoke output exists; do not silently repeat")
    config = load_prompt_path_smoke_config(args.config)
    resource.setrlimit(resource.RLIMIT_CPU, (config.max_cpu_seconds, config.max_cpu_seconds))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("x") as stream:
        # Claim the sole attempt before any model work; crashes/cap stops leave this marker.
        stream.write(json.dumps({"status": "started", "config": config.id, "seed": config.seed}))
        stream.flush()
        receipt = run_smoke(config, load_prompt_path_config(args.graph_config))
        stream.seek(0)
        stream.truncate()
        stream.write(json.dumps(receipt, indent=2) + "\n")


if __name__ == "__main__":
    main()
