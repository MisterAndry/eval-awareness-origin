"""Run EXP-053 synthetic timing or its separately admitted single frozen final."""

import argparse

from evalaware.blackbox import free_route
from evalaware.blackbox.ordinary_dispatch_run import run_phase
from evalaware.utils.paths import REPO_ROOT

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=["profile", "final"])
    run_phase(
        parser.parse_args().phase,
        REPO_ROOT / "configs/evals/free-route.yaml",
        free_route,
        "docs/decisions/ADR-0088-free-route.md",
    )
