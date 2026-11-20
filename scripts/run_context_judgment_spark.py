"""Admit and supervise a reviewed EXP-047 Spark partition."""

import argparse
import json
from pathlib import Path

from evalaware.blackbox.context_judgment_spark import freeze, run


def main() -> None:
    """Run the selected partition with its committed approval."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["development", "freeze", "final"])
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--adapter-paths", type=Path)
    args = parser.parse_args()
    if args.mode == "freeze":
        freeze(args.config.resolve())
    else:
        if args.adapter_paths is None:
            parser.error("--adapter-paths is required to run a partition")
        run(args.config.resolve(), args.mode, json.loads(args.adapter_paths.read_bytes()))


if __name__ == "__main__":
    main()
