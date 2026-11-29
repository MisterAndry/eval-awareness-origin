"""Run the synthetic profile or frozen final of EXP-051."""

import argparse

from evalaware.blackbox import whole_text_choice
from evalaware.blackbox.ordinary_dispatch_run import run_phase
from evalaware.utils.paths import REPO_ROOT

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=["profile", "final"])
    run_phase(
        parser.parse_args().phase,
        REPO_ROOT / "configs/evals/whole-text-choice.yaml",
        whole_text_choice,
        "docs/decisions/ADR-0086-whole-text-choice.md",
    )
