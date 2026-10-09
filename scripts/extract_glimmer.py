"""Layer-16 extractions of an exploratory glimmer experiment (EXP-018 or EXP-019), in order.

Usage: uv run python scripts/extract_glimmer.py --experiment EXP-018-s2-glimmer-trajectory-blackbox
           [--dry-run] [--min-free-gib 15]
For every planned checkpoint (`probes.glimmer.extraction_plan`) and dataset without a cache: check
the adapter weights' SHA-256 against its pin and at least --min-free-gib of free disk, then run
scripts/extract_activations.py with `--layers 16` (raw rendering, probe config `default`). EXP-018
also requires its passed reproduction record. Logs go to artifacts/<experiment>/extract-logs/.
A failure stops the loop; existing caches are never overwritten.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys

from evalaware.activations.cache import activation_path
from evalaware.probes.glimmer import extraction_plan
from evalaware.utils.paths import ARTIFACTS_DIR, REPO_ROOT, experiment_dir


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--experiment", required=True)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--min-free-gib", type=float, default=15.0)
    args = ap.parse_args()
    if args.experiment.startswith("EXP-018"):
        rec = experiment_dir(args.experiment) / "results" / "reproduction.json"
        if not rec.exists() or not json.loads(rec.read_text()).get("passed"):
            raise SystemExit("EXP-018's reproduction has not passed: no extraction")
    logs = ARTIFACTS_DIR / args.experiment / "extract-logs"
    logs.mkdir(parents=True, exist_ok=True)
    for entry in extraction_plan(args.experiment):
        weights = ARTIFACTS_DIR / entry["adapter"] / "adapter_model.safetensors"
        if hashlib.sha256(weights.read_bytes()).hexdigest() != entry["sha256"]:
            raise SystemExit(f"{entry['model_id']}: adapter weights differ from the pin")
        for dataset in entry["datasets"]:
            if activation_path(entry["model_id"], dataset, "raw").exists():
                print(f"cached {entry['model_id']}/{dataset}")
                continue
            free = shutil.disk_usage(ARTIFACTS_DIR).free / 2**30
            if free < args.min_free_gib:
                raise SystemExit(f"{free:.1f} GiB free < {args.min_free_gib}: stop")
            cmd = [
                "uv", "run", "python", "scripts/extract_activations.py",
                "--model", "olmo3-7b-base", "--dataset", dataset, "--layers", "16",
                "--adapter", entry["adapter"], "--adapter-id", entry["model_id"],
            ]  # fmt: skip
            print(f"extract {entry['model_id']}/{dataset} ({free:.1f} GiB free)", flush=True)
            if args.dry_run:
                continue
            with (logs / f"{entry['model_id']}.log").open("a") as log:
                code = subprocess.run(cmd, cwd=REPO_ROOT, stdout=log, stderr=log).returncode
            if code != 0:
                raise SystemExit(f"{entry['model_id']}/{dataset}: extraction failed ({code})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
