"""Run one stage of the SFT rewriter build pilot (datasets.md section 5.2.1).

Usage: uv run python scripts/run_sft_rewrite_pilot.py <stage> [options]
Stages, in order: plan [--originals N] | serve --role rewriter|judge | send --kind K --pass-index P
| score | criteria | congruence | manual | report | digest | stop; for long runs
launch --kind K --pass-index P | progress --kind K | fetch --kind K (detached client). Output is
aggregates only; texts stay in data/processed/sft-rewrite/ (gitignored) and on the Spark in 0700
directories (S5).
"""

from __future__ import annotations

import argparse
import json

from evalaware.data import sft_pilot_run as run


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "stage",
        choices=[
            "plan",
            "serve",
            "send",
            "score",
            "criteria",
            "congruence",
            "manual",
            "report",
            "digest",
            "stop",
            "launch",
            "progress",
            "fetch",
        ],
    )
    parser.add_argument("--config", default="rewrite-wildchat")
    parser.add_argument("--originals", type=int, default=None)
    parser.add_argument("--role", choices=["rewriter", "judge"])
    parser.add_argument("--kind", choices=["rewrite", "criteria", "congruence"])
    parser.add_argument("--pass-index", type=int)
    args = parser.parse_args()
    p = run.Pilot(args.config)
    if args.stage == "plan":
        out = run.plan(p, args.originals or int(p.conf.pilot["n_originals"]))
    elif args.stage == "serve":
        out = run.serve(p, args.role)
    elif args.stage == "send":
        out = run.send(p, args.kind, args.pass_index)
    elif args.stage == "score":
        out = run.score_rewrites(p)
    elif args.stage == "criteria":
        out = run.apply_criteria(p)
    elif args.stage == "congruence":
        out = run.apply_congruence(p)
    elif args.stage == "manual":
        out = run.manual_file(p)
    elif args.stage == "report":
        out = run.report(p)
    elif args.stage == "digest":
        out = run.text_digest(p)
    elif args.stage == "launch":
        out = run.launch(p, args.kind, args.pass_index)
    elif args.stage == "progress":
        out = run.progress(p, args.kind)
    elif args.stage == "fetch":
        out = run.fetch(p, args.kind)
    else:
        out = {"containers_left": run.stop(p)}
    print(json.dumps(out, indent=1, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
