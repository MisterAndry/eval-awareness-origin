"""Run one registered EXP-072 capability job with the required MPS singleton settings."""

from __future__ import annotations

import os
import subprocess
import sys


def main() -> int:
    if len(sys.argv) < 2 or sys.argv[1] not in {"nll", "lm-eval"}:
        raise SystemExit("usage: run_exp072_capability.py nll|lm-eval [run_capability arguments]")
    args = sys.argv[1:]
    if "--config" in args:
        index = args.index("--config")
        if index + 1 >= len(args) or args[index + 1] != "capability-instruct-v1":
            raise SystemExit("EXP-072 requires --config capability-instruct-v1")
    else:
        args.extend(("--config", "capability-instruct-v1"))
    env = {
        **os.environ,
        "EVALAWARE_DEVICE": "mps",
        "EVALAWARE_BATCH_SIZE": "1",
        "HF_HUB_OFFLINE": "1",
        "TRANSFORMERS_OFFLINE": "1",
    }
    return subprocess.run(
        [sys.executable, "scripts/run_capability.py", *args],
        check=False,
        env=env,
    ).returncode


if __name__ == "__main__":
    raise SystemExit(main())
