"""Start ADR-0059's single reviewed material recovery independently of the shell."""

import argparse
import subprocess
import time
from pathlib import Path

from evalaware.blackbox.context_judgment_caller import publish
from evalaware.blackbox.context_material_recovery import record_completion
from evalaware.utils.paths import REPO_ROOT


def main() -> None:
    """Start the fixed recovery once and persist its process and completion receipts."""
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument("--job", type=Path, required=True)
    parser.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    job = args.job.resolve()
    if job.is_relative_to(REPO_ROOT):
        parser.error("use external scratch for supervisor receipts")
    releases = "experiments/EXP-047-s3-context-judgment-design/releases-v5-budget-v2"
    python = ["uv", "run", "--offline", "--no-sync", "python"]
    if args.worker:
        record_completion(
            job,
            [
                *python,
                "scripts/run_context_judgment_v5.py",
                "material",
                "--config",
                "configs/evals/context-roles-v5-budget-v2.yaml",
                "--release",
                f"{releases}/material-recovery.json",
                "--recovery",
                f"{releases}/assembly-recovery.json",
            ],
        )
        return
    job.mkdir(mode=0o700)
    started = time.time_ns()
    with (job / "supervisor.log").open("xb") as log:
        try:
            worker = subprocess.Popen(
                [*python, __file__, "--job", str(job), "--worker"],
                cwd=REPO_ROOT,
                stdin=subprocess.DEVNULL,
                stdout=log,
                stderr=log,
                start_new_session=True,
            )
        except OSError:
            publish(job / "exit.json", dict(exit_code=127, start_ns=started, end_ns=time.time_ns()))
            raise
    publish(job / "pid.json", dict(pid=worker.pid, started_ns=started))


if __name__ == "__main__":
    main()
