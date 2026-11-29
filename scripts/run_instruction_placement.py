"""Run EXP-052 synthetic timing or its single frozen scientific final."""

import argparse

from evalaware.blackbox import instruction_placement
from evalaware.blackbox.ordinary_dispatch_run import run_phase
from evalaware.utils.paths import REPO_ROOT

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=["profile", "final"])
    run_phase(
        parser.parse_args().phase,
        REPO_ROOT / "configs/evals/instruction-placement.yaml",
        instruction_placement,
        "docs/decisions/ADR-0087-instruction-placement.md",
    )
