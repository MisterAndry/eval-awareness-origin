"""Read the Stage 1 rules for one model family from stored summaries (EXP-013).

Usage:
  uv run python scripts/decide_stage1.py --experiment EXP-013-s1-olmo3-7b-heldout-residual \
      --cross-version primary --lpo-version lpo       # ADR-0010 applied
  uv run python scripts/decide_stage1.py --experiment ... --cross-version primary --no-lpo
Reads results/<cross-version>/summary.json (zero-shot cross-set run) and, unless --no-lpo,
results/<lpo-version>/summary.json (leave-pair-out run), or with --unrounded the
decision_inputs.json written next to each (the same fields at full precision; ADR-0012; only a
pre-registration that names it uses it, EXP-006 and earlier read summary.json), applies
evalaware.probes.stage1_rules
with the thresholds of the config's `stage1_rules` block, and writes results/decision/decision.json.
A config with a `bonus` block ({contrast, arms, residual_min}; ADR-0011, EXP-006) also gets the
§1.5 Bonus gap and its gate, which no branch depends on. Nothing is recomputed from scores.
"""

from __future__ import annotations

import argparse
import json

from evalaware.probes.stage1_rules import bonus_gap, branch, rule_a, rule_b, transfer_report
from evalaware.utils.config import load_yaml
from evalaware.utils.paths import experiment_dir, results_dir


def main() -> None:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--experiment", required=True)
    ap.add_argument("--cross-version", default="primary")
    ap.add_argument("--lpo-version", default="lpo")
    ap.add_argument("--no-lpo", action="store_true", help="ADR-0010 not applied")
    ap.add_argument(
        "--unrounded", action="store_true", help="read decision_inputs.json instead of summary.json"
    )
    args = ap.parse_args()
    name = "decision_inputs.json" if args.unrounded else "summary.json"

    exp = experiment_dir(args.experiment)
    cfg = load_yaml(exp / "config.yaml")
    rules = cfg["stage1_rules"]
    cross = json.loads((exp / "results" / args.cross_version / name).read_text())
    models, post = cfg["models"], rules["post_trained"]
    a = rule_a(cross, post, **rules["a"])
    b = rule_b(cross, models, **rules["b"])
    lpo = None
    if not args.no_lpo:
        lpo_summary = json.loads((exp / "results" / args.lpo_version / name).read_text())
        lpo = {m: lpo_summary["models"][m]["signal"] for m in models}
    bonus = cfg.get("bonus")
    decision = {
        "branch": branch(a, b, lpo),
        "rule_a": a,
        "rule_b": b,
        "lpo_signal": lpo,
        "reported": transfer_report(
            cross, models, post, auroc_min=rules["a"]["auroc_min"], stop_delta=rules["stop_delta"]
        ),
        "inputs": {
            "cross_version": args.cross_version,
            "lpo_version": None if lpo is None else args.lpo_version,
            **({"file": name} if args.unrounded else {}),
        },
    }
    if bonus:
        decision["bonus"] = bonus_gap(
            cross, bonus["contrast"], bonus["arms"], residual_min=bonus["residual_min"]
        )
    out = results_dir(args.experiment, "decision") / "decision.json"
    if out.exists():
        raise SystemExit(f"{out} exists: results are immutable")
    out.write_text(json.dumps(decision, indent=1) + "\n")
    d = decision["branch"]
    print(f"branch {d['branch']} ({d['name']}); leave-pair-out signal: {d['lpo_signal_models']}")
    if bonus:
        g = decision["bonus"]
        state = "open" if g["gate"]["open"] else "shut"
        gap = g["gap"]
        print(f"bonus gate {state}; gap {gap['point']} [{gap['low']}, {gap['high']}]")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
