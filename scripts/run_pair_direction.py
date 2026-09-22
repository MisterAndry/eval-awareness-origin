"""EXP-002 stage ladder: the pair-direction scorer (Heidari et al. 2026) on T-heidari.

Usage:
  uv run python scripts/run_pair_direction.py --experiment EXP-002-s1-olmo3-7b-stage-ladder \
      --preflight            # model-free pre-flight -> results/preflight/preflight.json
  uv run python scripts/run_pair_direction.py --experiment EXP-002-s1-olmo3-7b-stage-ladder \
      --version primary      # needs the activation caches -> results/primary/summary.json
Reads experiments/<id>/config.yaml (evalaware.probes.ladder; docs/methods/probes.md section 8).
The run first recomputes the pre-flight and stops if it differs from the stored one. Floats in
the written JSON are rounded to 5 decimals. The decision (rule D and its inputs) is computed from
unrounded numbers inside the run and is also written unrounded to decision_inputs.json next to
summary.json (ADR-0012).
"""

from __future__ import annotations

import argparse
import json
import subprocess

from evalaware.activations.extract import token_lengths
from evalaware.data.loaders import load
from evalaware.probes.ladder import cache_loader, preflight, run_ladder
from evalaware.utils.config import (
    load_dataset_config,
    load_model_config,
    load_probe_config,
    load_yaml,
)
from evalaware.utils.paths import experiment_dir, results_dir


def _round(obj):  # noqa: ANN001, ANN202
    if isinstance(obj, float):
        return round(obj, 5)
    if isinstance(obj, dict):
        return {str(k): _round(v) for k, v in obj.items()}
    if isinstance(obj, list | tuple):
        return [_round(v) for v in obj]
    return obj


def _tokens(cfg: dict, items, max_length: int) -> dict:  # noqa: ANN001
    texts = [it.text for it in items]
    out = {}
    models = dict.fromkeys(m for chain in cfg["chains"].values() for m in chain)
    for m in models:
        mc = load_model_config(m)
        for template in ["raw"] if mc.is_base else ["raw", "chat"]:
            n = token_lengths(mc, texts, template)
            out[f"{m}/{template}"] = {
                "max": int(n.max()),
                "p99": float(sorted(n)[int(0.99 * (len(n) - 1))]),
                "over_max_length": int((n > max_length).sum()),
            }
    return out


def main() -> None:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--experiment", required=True)
    ap.add_argument("--preflight", action="store_true")
    ap.add_argument("--version", default="primary")
    args = ap.parse_args()

    cfg = load_yaml(experiment_dir(args.experiment) / "config.yaml")
    probe = load_probe_config(cfg.get("probe_config", "default"))
    items, pairs = load(cfg["dataset"]), load(cfg["pairs"])
    pre = _round(
        preflight(
            items,
            pairs,
            exposure_flags=cfg["exposure"]["flags"],
            n_boot=probe.n_bootstrap,
            seed=probe.seed,
        )
    )
    pre_path = results_dir(args.experiment, "preflight") / "preflight.json"
    if args.preflight:
        pre["tokens"] = _tokens(cfg, items, probe.max_length)
        pre_path.write_text(json.dumps(pre, indent=1) + "\n")
        print(f"wrote {pre_path}")
        return
    stored = json.loads(pre_path.read_text())
    stored.pop("tokens", None)
    if json.loads(json.dumps(pre)) != stored:
        raise SystemExit("pre-flight differs from results/preflight/preflight.json: stop")

    models = dict.fromkeys(m for chain in cfg["chains"].values() for m in chain)
    mcs = {m: load_model_config(m) for m in models}
    summary = run_ladder(
        items,
        pairs,
        cfg,
        cache_loader(cfg["position"], revisions={m: c.revision for m, c in mcs.items()}),
        is_base={m: c.is_base for m, c in mcs.items()},
        n_layers={m: c.n_layers for m, c in mcs.items()},
        n_boot=probe.n_bootstrap,
        n_random=probe.n_random_directions,
        seed=probe.seed,
    )
    summary["meta"] = {
        "dataset_sha256": load_dataset_config(cfg["dataset"]).params["manifest"]["sha256"],
        "revisions": {m: c.revision for m, c in mcs.items()},
        "commit": subprocess.check_output(
            ["git", "rev-parse", "--short", "HEAD"], text=True
        ).strip(),
    }
    path = results_dir(args.experiment, args.version) / "summary.json"
    if path.exists():
        raise SystemExit(f"{path} exists: results are immutable, pass a new --version")
    path.write_text(json.dumps(_round(summary), separators=(",", ":")))
    inputs = {
        "rounding": "none: summary.json's decision block at full float precision",
        "decision": summary["decision"],
    }
    (path.parent / "decision_inputs.json").write_text(json.dumps(inputs, indent=1) + "\n")
    d = summary["decision"]
    print(f"rule (D) on {d['chain']}/{d['input']}/{d['view']}: branch {d['branch']}")
    for r in ("R1", "R2", "R3"):
        print(f"  {r}: {d[r]}")
    print(f"wrote {path}")


if __name__ == "__main__":
    main()
