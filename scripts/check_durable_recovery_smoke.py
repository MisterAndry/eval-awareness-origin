"""Read-only source/host/numerical/retention admission of EXP-039; never loads a model."""

import argparse
import json
import re
import time
from pathlib import Path

from evalaware.compute.spark import SparkAccess
from evalaware.sft import spark_run as sr
from evalaware.sft.recovery import atomic_json
from evalaware.sft.recovery_smoke import admit_native, load_native_smoke, native_retention_script
from evalaware.utils.config import load_prompt_path_study_config, load_spark_config


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--folder", type=Path, required=True)
    parser.add_argument("--preuse-review", type=Path, required=True)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        raise FileExistsError("native admission receipt exists; preserve evidence")
    study = load_prompt_path_study_config()
    config = load_native_smoke()
    spark = load_spark_config(study.spark)
    acc = SparkAccess(spark)
    run = sr.sft_root(spark) + "/runs/" + config.run_name
    deadline = time.monotonic() + config.admission_reserve_seconds

    def read(script):
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError("native metadata admission finite allowance exhausted")
        return (
            acc.run("set -e\nset -o pipefail\n" + script, timeout_s=min(60, remaining))
            .check()
            .stdout.strip()
        )

    def remote_sha(relative):
        value = read("sha256sum " + sr._remote_path(run + "/" + relative) + " | cut -c1-64")
        if not re.fullmatch("[a-f0-9]{64}", value):
            raise ValueError("native canonical hash unreadable; raw withheld")
        return value

    native = sr._remote_path(run + "/native")
    absence = read(native_retention_script(run + "/native"))
    size = read(f"du -sb {native} | cut -f1")
    if not size.isdigit():
        raise ValueError("native artifact inventory unreadable; raw withheld")
    result = admit_native(
        args.folder,
        study,
        commit=args.commit,
        preuse_review=args.preuse_review,
        remote_sha256=remote_sha,
        managed_states_absent=absence == "clean",
        retained_remote_bytes=int(size),
    )
    result["admission_seconds"] = config.admission_reserve_seconds - max(
        0, deadline - time.monotonic()
    )
    args.out.parent.mkdir(parents=True, exist_ok=True)
    atomic_json(args.out, result)
    print(json.dumps({"pass": True, "source_commit": args.commit}))


if __name__ == "__main__":
    main()
