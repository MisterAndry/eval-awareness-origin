"""Replay a full capability-instruct-v1 checkpoint from the fetched, admitted item records."""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from pathlib import Path

from evalaware.evals import capability as cap
from evalaware.utils.config import load_capability_config, load_spark_config
from evalaware.utils.paths import REPO_ROOT


def main() -> None:
    """Validate all three run contracts and write a reproducible descriptive summary."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True)
    parser.add_argument("--spark", required=True)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--runs", type=Path, required=True)
    parser.add_argument("--tag", required=True)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    from evalaware.sft.spark_run import capability_run_name, resolve_commit

    commit = resolve_commit(args.commit)
    config = load_capability_config(args.config)
    spark = load_spark_config(args.spark)
    lock = subprocess.check_output(["git", "show", f"{commit}:uv.lock"], cwd=REPO_ROOT)
    lock_sha = hashlib.sha256(lock).hexdigest()
    names = {task: capability_run_name(task, None, args.tag) for task in cap.CAPABILITY_MEASURES}
    folders = {task: args.runs / name for task, name in names.items()}
    provenance = {
        task: cap.admit_instruct_run(
            folder,
            measure=task,
            run=names[task],
            conf=config,
            spark=spark,
            commit=commit,
            uv_lock_sha256=lock_sha,
        )
        for task, folder in folders.items()
    }
    counts, ids = cap.heldout_expectations(config)
    outputs = cap.checkpoint_outputs(
        folders, args.data, config, expected_tokens=counts, expected_ids=ids
    )
    summary = {
        "config": config.id,
        "bootstrap": config.bootstrap,
        "metrics": cap.reference_summary(outputs, config),
        "runs": provenance,
    }
    with args.out.open("x", encoding="utf-8") as handle:
        handle.write(json.dumps(summary, indent=2, sort_keys=True, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
