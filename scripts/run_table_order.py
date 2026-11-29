"""Run EXP-054 synthetic timing or its separately admitted single frozen final."""

import argparse

from evalaware.blackbox import table_order
from evalaware.blackbox.ordinary_dispatch_run import run_phase
from evalaware.utils.paths import REPO_ROOT

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=["profile", "final"])
    run_phase(
        parser.parse_args().phase,
        REPO_ROOT / "configs/evals/table-order.yaml",
        table_order,
        "docs/decisions/ADR-0089-table-order.md",
    )
