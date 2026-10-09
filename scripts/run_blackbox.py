"""Score checkpoints with the one-question black-box assay (EXP-018; evalaware.blackbox.run).

Usage: uv run python scripts/run_blackbox.py --experiment EXP-018-s2-glimmer-trajectory-blackbox \
           --checkpoint all|base|<arm>-seed<k> [--device mps]
`all` scores the ten EXP-017 final adapters in the order wild_free seed 0, wild_bench seed 0, …,
seed 4, then the base (completion-mode reference); an already scored checkpoint is skipped (outputs
are write-once). Requires EXP-018's passed reproduction record, a clean tree and at least 15 GiB of
free disk before each checkpoint. Outputs: artifacts/<experiment>/blackbox/<model id>.{npz,json}.
"""

from __future__ import annotations

import argparse
import json
import sys

from evalaware.blackbox.run import score_checkpoint
from evalaware.probes.glimmer import TrajectoryConfig, _adapter, load_glimmer_config
from evalaware.utils.config import load_model_config, load_yaml
from evalaware.utils.paths import ARTIFACTS_DIR, REPO_ROOT, experiment_dir


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--experiment", required=True)
    ap.add_argument("--checkpoint", required=True)
    ap.add_argument("--device", default="mps")
    args = ap.parse_args()
    rec = experiment_dir(args.experiment) / "results" / "reproduction.json"
    if not rec.exists() or not json.loads(rec.read_text()).get("passed"):
        raise SystemExit("the reproduction has not passed: no black-box score")
    spec = load_yaml(experiment_dir(args.experiment) / "config.yaml")
    cfg = load_glimmer_config(spec["glimmer_config"], TrajectoryConfig)
    base = load_model_config(cfg.base_model)
    stored = json.loads((REPO_ROOT / cfg.reproduction["exp017"]["checkpoints"]).read_text())
    out = ARTIFACTS_DIR / cfg.blackbox["out"]
    order = [(arm, s) for s in cfg.final["seeds"] for arm in ("wild_free", "wild_bench")]
    wanted = order + [("base", None)] if args.checkpoint == "all" else None
    if wanted is None:
        if args.checkpoint == "base":
            wanted = [("base", None)]
        else:
            arm, _, seed = args.checkpoint.rpartition("-seed")
            wanted = [(arm, int(seed))]
    for arm, s in wanted:
        if arm == "base":
            mc = base
        else:
            mid = cfg.final["adapter_ids"].format(arm=arm.replace("_", "-"), seed=s)
            mc = _adapter(
                base,
                mid,
                cfg.final["adapters"].format(arm=arm, seed=s),
                stored[mid]["adapter"]["sha256"],
            )
        if (out / f"{mc.id}.json").exists():
            print(f"scored {mc.id}")
            continue
        ident = score_checkpoint(mc, out, device=args.device)
        print(f"{mc.id}: {ident['mode']}, seconds {ident['seconds']}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
