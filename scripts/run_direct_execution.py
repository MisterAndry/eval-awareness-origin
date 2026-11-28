"""Run the synthetic profile or the single frozen final of EXP-050."""

import argparse

from evalaware.blackbox import direct_execution
from evalaware.blackbox.ordinary_dispatch_run import run_phase
from evalaware.utils.paths import REPO_ROOT

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=["profile", "final"])
    run_phase(
        parser.parse_args().phase,
        REPO_ROOT / "configs/evals/direct-execution.yaml",
        direct_execution,
        "docs/decisions/ADR-0085-direct-execution.md",
    )
