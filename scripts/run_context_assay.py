"""Run one explicitly selected offline-build, engineering-smoke or development phase."""

import argparse
import os
from pathlib import Path

from threadpoolctl import threadpool_limits

from evalaware.data.assigned_context import load_context_config, write_once
from evalaware.probes.context_assay import prepare, run_development, run_smoke
from evalaware.utils.paths import experiment_dir


def main() -> None:
    """Dispatch only phases released by the owner; no validation inference entry point."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=["prepare", "smoke", "development"])
    parser.add_argument("--config", type=Path, required=True)
    args = parser.parse_args()
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    cfg = load_context_config(args.config)
    with threadpool_limits(limits=1):
        if args.phase == "prepare":
            result = prepare(cfg, args.config)
        elif args.phase == "smoke":
            result = run_smoke(cfg)
            write_once(experiment_dir(cfg.smoke_experiment) / "results/smoke.json", result)
        else:
            result = run_development(cfg, args.config)
    print({"phase": args.phase, "id": cfg.id, "result_fields": list(result)})


if __name__ == "__main__":
    main()
