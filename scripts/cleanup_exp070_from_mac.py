"""Remove EXP-070's verified private inputs from Spark after a successful fetch."""

from __future__ import annotations

import hashlib
from pathlib import Path

from evalaware.compute.spark import SparkAccess
from evalaware.sft import arms, spark_run
from evalaware.sft.spark_run import cleanup_script
from evalaware.utils.config import load_sft_arms_config, load_spark_config


def digest(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def main() -> None:
    root = Path("~/PythonProjects/eval-awareness-origin")
    data = root / "data"
    arm = data / "processed/sft-arms/arms-wildchat/wild_free.jsonl"
    heldout = data / "processed/capability/capability-v1/heldout-nll.jsonl"
    source = load_sft_arms_config("arms-wildchat")
    a1, _ = arms.a1_template(source)
    spark = load_spark_config("dgx-spark-b")
    access = SparkAccess(spark)
    remote_root = spark_run.sft_root(spark)
    targets = {
        f"{remote_root}/arms/wild-sft-instruct/wild_free.jsonl": digest(arm),
        f"{remote_root}/arms/wild-sft-instruct/a1-template.jinja": hashlib.sha256(
            a1.encode()
        ).hexdigest(),
        f"{remote_root}/capability/capability-v1/heldout-nll.jsonl": digest(heldout),
    }
    if access.probe().our_containers:
        raise SystemExit("an evalaware container is still running")
    result = access.run(cleanup_script(targets), timeout_s=600).check().stdout.strip()
    print(result)


if __name__ == "__main__":
    main()
