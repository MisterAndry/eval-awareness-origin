"""EXP-022's pre-flight: Γ2 outcome rates at five new seeds against EXP-020's known `wild_free`,
m = 1, branch reachability, and C5's matched support on base.

Usage: uv run python scripts/preflight_exp022.py [--out <json>]
Inputs are stored numbers only:
- EXP-020's committed summary: the five `wild_free` W values (the reused, known reference) and
  their seed SD with its 90% upper bound;
- EXP-017's committed summary (`wild_bench` seed SD and its bound; Γ2's point) and its saved
  `wild_free`/`wild_bench` draws (the item SE of Γ2's seed-mean contrast; each array's SHA-256 is
  checked against that summary);
- EXP-014's official-contrast item SE and P2.5's stress value;
- base activations only, for C5's matched set (`probes.specificity.matched_directions`).
No EXP-022 checkpoint exists; nothing here reads a score of one. Logic:
`stats.planning.simulate_reused_contrast` (RNG seed 0 per cell, 20,000 replicates) and
`stats.paired_format.stage2_decision`.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

from evalaware.stats.paired_format import load_paired_config, stage2_decision
from evalaware.stats.planning import simulate_reused_contrast
from evalaware.utils.paths import ARTIFACTS_DIR, REPO_ROOT

EXP017 = REPO_ROOT / "experiments" / "EXP-017-s2-wildchat-format-arms" / "results" / "primary"
EXP020 = REPO_ROOT / "experiments" / "EXP-020-s2-strengthen-wildfree-r128" / "results" / "primary"
OUT = REPO_ROOT / "experiments" / "EXP-022-s3-wildbench-r128" / "results" / "preflight.json"
V_OFFICIAL = 0.010206614893846045  # EXP-014 R-E5 planning note
V_STRESS = 0.0177  # ADR-0016 P2.5
TAUS_GRID = (0.005, 0.01, 0.02, 0.03)


def gamma2_item_se() -> tuple[float, dict[str, str]]:
    """SD over the 1,000 shared draws of EXP-017's Γ2 seed-mean contrast (five `wild_bench` minus
    five `wild_free` seeds), from the saved arrays, each checked against EXP-017's summary."""
    summary = json.loads((EXP017 / "summary.json").read_text())
    pins = summary["artifacts"]["sha256"]
    root = ARTIFACTS_DIR / summary["artifacts"]["dir"]
    draws: dict[str, list[np.ndarray]] = {"wild-bench": [], "wild-free": []}
    used = {}
    for arm in draws:
        for k in range(5):
            name = f"olmo3-7b-{arm}-seed{k}"
            path = root / f"{name}.npz"
            if hashlib.sha256(path.read_bytes()).hexdigest() != pins[name]:
                raise SystemExit(f"{name}: saved arrays differ from EXP-017's summary")
            draws[arm].append(np.load(path)["draws/w"])
            used[name] = pins[name]
    item = np.mean(draws["wild-bench"], axis=0) - np.mean(draws["wild-free"], axis=0)
    return float(np.std(item, ddof=1)), used


def main() -> int:
    from evalaware.probes.specificity import MATCH_N, MATCH_WINDOW, matched_directions

    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, default=OUT)
    args = ap.parse_args()
    cfg = load_paired_config()
    s17 = json.loads((EXP017 / "summary.json").read_text())
    s20 = json.loads((EXP020 / "summary.json").read_text())
    free = np.asarray(s20["per_seed_w"]["wild_free"], dtype=float)
    sd20 = s20["sensitivities"]["seed_sd"]["wild_free"]
    sd17 = s17["sensitivities"]["seed_sd"]["wild_bench"]
    v17, digests = gamma2_item_se()
    true = {
        "zero": 0.0,
        "minus_margin": -0.03,
        "minus_eq_bound": -0.05,
        "exp017_gamma2": float(s17["primary"]["gamma2"]["point"]),
        "plus_margin": 0.03,
        "plus_eq_bound": 0.05,
    }
    taus = {
        "exp017_bench_sd": float(sd17["sd"]),
        "exp017_bench_sd_upper90": float(sd17["upper"]),
        "exp020_free_sd": float(sd20["sd"]),
        "exp020_free_sd_upper90": float(sd20["upper"]),
        **{f"grid_{t}": t for t in TAUS_GRID},
    }
    vs = {"exp017_gamma2": v17, "exp014_official": V_OFFICIAL, "p25_stress": V_STRESS}
    table = {
        vname: {
            tname: {
                dname: simulate_reused_contrast(d, tau, v, 5, reference=free, m=1, cfg=cfg)["rates"]
                for dname, d in true.items()
            }
            for tname, tau in taus.items()
        }
        for vname, v in vs.items()
    }

    def decide(point: float, a: float) -> str:
        bench = point + np.asarray([-a, a, -a, a, 0.0])
        ref = np.asarray([-a, a, -a, a, 0.0])
        out = stage2_decision(
            point, np.asarray([-0.001, 0.001]), (bench, ref), primary_contrasts=1, cfg=cfg
        )
        return str(out["outcome"])

    support = matched_directions("EXP-022-s3-wildbench-r128", n=MATCH_N, window=MATCH_WINDOW)
    record = {
        "experiment": "EXP-022-s3-wildbench-r128",
        "model": "P2.5's planning model conditional on the reused arm: normal seed effects (SD "
        "tau) per new wild_bench seed, the five known EXP-020 wild_free W as the reference (its "
        "seed term fixed in every interval), normal item error (SD v) of the seed-mean contrast, "
        "known item variance, Welch df; one contrast (Γ2), m = 1; 20,000 replicates, RNG seed 0 "
        "per cell",
        "margins": {"move": cfg.move_margin, "equivalence": cfg.equivalence_bound},
        "inputs": {
            "reference_wild_free_w": free.tolist(),
            "tau": taus,
            "v": vs,
            "true_delta": true,
            "exp017_arrays_sha256": digests,
        },
        "rates": table,
        "reachability": {
            "moves_negative": decide(-0.06, 0.001),
            "moves_positive": decide(0.06, 0.001),
            "bounded": decide(0.0, 0.001),
            "inconclusive": decide(0.0, 0.1),
        },
        "ceiling": {
            "reference_mean_w": float(free.mean()),
            "gamma2_range": [float(-free.mean()), float(1 - free.mean())],
        },
        "matched_support": support,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(record, indent=1) + "\n")
    print(
        json.dumps({k: record[k] for k in ("reachability", "ceiling", "matched_support")}, indent=1)
    )
    print(json.dumps({"v": vs, "tau": taus}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
