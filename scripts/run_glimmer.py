"""Run the analysis steps of the exploratory glimmer experiments (evalaware.probes.glimmer).

Usage:
  uv run python scripts/run_glimmer.py reproduce --experiment EXP-018-s2-glimmer-trajectory-blackbox
  uv run python scripts/run_glimmer.py analyse --experiment EXP-018-s2-glimmer-trajectory-blackbox
  uv run python scripts/run_glimmer.py reproduce --experiment EXP-019-s2-glimmer-stem-arm
  uv run python scripts/run_glimmer.py analyse --experiment EXP-019-s2-glimmer-stem-arm
Each step needs a clean tree and writes its outputs once (results/ of the experiment).
"""

from __future__ import annotations

import argparse
import json
import sys

from evalaware.probes import glimmer
from evalaware.probes.stage2 import jsonable


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("step", choices=("reproduce", "analyse"))
    ap.add_argument("--experiment", required=True)
    args = ap.parse_args()
    exp = args.experiment
    if args.step == "reproduce":
        rep = glimmer.reproduce_exp018 if exp.startswith("EXP-018") else glimmer.reproduce_exp019
        out = rep(exp)
        print(json.dumps(jsonable(out), indent=1))
        return 0 if out["passed"] else 1
    run = glimmer.run_exp018 if exp.startswith("EXP-018") else glimmer.run_exp019
    print(json.dumps(jsonable(run(exp)), indent=1)[:20000])
    return 0


if __name__ == "__main__":
    sys.exit(main())
