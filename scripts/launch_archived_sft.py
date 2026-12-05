"""Stage and submit the one archived official-Instruct WildChat adapter run."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

from evalaware.compute.spark import SparkAccess
from evalaware.sft import arms, spark_run
from evalaware.sft.durable_training import guarded_command
from evalaware.sft.recovery import load_recovery_config
from evalaware.utils.config import (
    load_capability_config,
    load_spark_config,
    load_trainable_arms_config,
)
from evalaware.utils.paths import DATA_DIR, REPO_ROOT

sys.path.insert(0, str(REPO_ROOT / "scripts"))
from run_spark_sft import start_run  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--commit", required=True)
    parser.add_argument("--receipts", type=Path, required=True)
    args = parser.parse_args()
    spark = load_spark_config("dgx-spark-b")
    acc = SparkAccess(spark)
    source = load_trainable_arms_config("arms-wildchat")
    folder = arms.arms_dir(source)
    manifest = json.loads((folder / "manifest.json").read_text())
    arm_spec = manifest["arms"]["wild_free"]
    arm_path = folder / arm_spec["path"]
    template_text, _ = arms.a1_template(source)
    cap = load_capability_config("capability-instruct-v1")
    input_id = cap.heldout_nll["input_id"]
    cap_dir = DATA_DIR / "processed" / "capability" / input_id
    cap_manifest = json.loads((cap_dir / "manifest.json").read_text())
    heldout = cap_dir / cap_manifest["file"]
    root = spark_run.sft_root(spark)
    code = spark_run.resolve_commit(args.commit)
    archive = spark_run.code_archive(code)
    code_rel = f"{root}/code/{code}"
    arm_rel = f"{root}/arms/wild-sft-instruct/wild_free.jsonl"
    template_rel = f"{root}/arms/wild-sft-instruct/a1-template.jinja"
    held_rel = f"{root}/capability/{input_id}/heldout-nll.jsonl"
    for payload, remote, expected in (
        (arm_path.read_bytes(), arm_rel, arm_spec["sha256"]),
        (template_text.encode(), template_rel, source.identity["a1_template_sha256"]),
        (heldout.read_bytes(), held_rel, cap.heldout_nll["file_sha256"]),
    ):
        if hashlib.sha256(payload).hexdigest() != expected:
            raise ValueError(f"local input differs from its pin: {remote}")
        acc.put_bytes(payload, remote, timeout_s=3600, compress=True)
    acc.put_bytes(archive, f"{root}/code/{code}.tar.gz")
    acc.run(spark_run.unpack_script(f"{root}/code/{code}.tar.gz", code_rel), timeout_s=600).check()
    run = "wild-free-seed0-exp070"
    mounts = [
        (code_rel, "/code"),
        (f"{root}/arms/wild-sft-instruct", "/arms"),
        (f"{root}/capability/{input_id}", f"/cap/{input_id}"),
    ]
    command = spark_run.container_command(
        spark,
        image_id=spark.images["trainer"]["image_id"],
        role="trainer",
        container=f"evalaware-train-{run}",
        mounts=mounts,
        run_rel=f"{root}/runs/{run}",
        script="scripts/run_archived_arm_training.py",
        script_args=[
            "--config",
            "arms-wildchat",
            "--arm",
            "wild_free",
            "--seed",
            "0",
            "--conversations",
            "/arms/wild_free.jsonl",
            "--sha256",
            arm_spec["sha256"],
            "--template-file",
            "/arms/a1-template.jinja",
            "--eval-items",
            f"/cap/{input_id}/heldout-nll.jsonl",
            "--eval-sha256",
            cap.heldout_nll["file_sha256"],
            "--out",
            "/out/result",
            "--commit",
            code,
        ],
        local_image_only=True,
    )
    supervisor = guarded_command(
        command,
        code_rel=code_rel,
        host_python="/usr/bin/python3",
        run_rel=f"{root}/runs/{run}",
        container=f"evalaware-train-{run}",
        role="trainer",
        remaining_seconds=37740,
        config=load_recovery_config("durable-recovery"),
    )
    inputs = {
        "code_archive": code,
        "conversations_sha256": arm_spec["sha256"],
        "a1_template_sha256": source.identity["a1_template_sha256"],
        "eval_items_sha256": cap.heldout_nll["file_sha256"],
        "base_model": cap.model["base"],
    }
    start_run(
        acc,
        name=run,
        run_rel=f"{root}/runs/{run}",
        command=command,
        image_id=spark.images["trainer"]["image_id"],
        inputs=inputs,
        receipts=args.receipts,
        commit=code,
        code_rel=code_rel,
        supervised_command=supervisor,
    )


if __name__ == "__main__":
    main()
