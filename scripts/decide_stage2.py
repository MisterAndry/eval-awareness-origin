"""Report step of a Stage 2 primary measurement (evalaware.probes.stage2.decide_stage2).

Usage: uv run python scripts/decide_stage2.py --experiment EXP-NNN-s2-slug
Needs run_stage2's committed summary and every checkpoint's fetched capability runs
(scripts/run_spark_sft.py capability ... --tag <the config's tag>; fetch to
artifacts/<capability.root>/<run name>/ with --lm-eval). Writes results/primary/capability.json
and decision.json once; refuses a dirty tree or existing outputs.
"""

from __future__ import annotations

import argparse
import json

from evalaware.probes.stage2 import decide_stage2


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--experiment", required=True)
    args = ap.parse_args()
    print(json.dumps(decide_stage2(args.experiment), indent=1))


if __name__ == "__main__":
    main()
