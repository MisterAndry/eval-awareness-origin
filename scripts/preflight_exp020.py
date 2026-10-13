"""EXP-020's model-free pre-flight: Γ1 outcome rates at five seeds and m = 1, branch reachability.

Usage: uv run python scripts/preflight_exp020.py [--out <json>]
Inputs are stored numbers only: EXP-017's committed summary (seed SD of `wild_free` and its 90%
upper bound) and its saved base and `wild_free` draws (the item SE of Γ1's seed-mean contrast;
each array's SHA-256 is checked against that summary), EXP-019's committed summary (`wild_free`
seed SD on the second Spark), EXP-014's measured official-contrast item SE and P2.5's stress
value. No checkpoint of EXP-020 exists; nothing here reads a score of one. Logic:
`evalaware.stats.planning.simulate_gamma1` (RNG seed 0 per cell, 20,000 replicates) and
`stats.paired_format.stage2_decision`.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

from evalaware.stats.paired_format import load_paired_config, stage2_decision
from evalaware.stats.planning import simulate_gamma1
from evalaware.utils.paths import ARTIFACTS_DIR, REPO_ROOT

EXP017 = REPO_ROOT / "experiments" / "EXP-017-s2-wildchat-format-arms" / "results" / "primary"
EXP019 = REPO_ROOT / "experiments" / "EXP-019-s2-glimmer-stem-arm" / "results" / "glimmer"
EXP020 = REPO_ROOT / "experiments" / "EXP-020-s2-strengthen-wildfree-r128"
OUT = EXP020 / "results" / "preflight.json"
V_OFFICIAL = 0.010206614893846045  # EXP-014 R-E5 planning note
V_STRESS = 0.0177  # ADR-0016 P2.5
TAUS_GRID = (0.005, 0.01, 0.02, 0.03)
TRUE = {
    "zero": 0.0,
    "margin": 0.03,
    "eq_bound": 0.05,
    "official_sft": 0.0361,  # EXP-014 official Instruct-SFT − base point
    "exp017_gamma1": None,  # filled from EXP-017's summary
}


def gamma1_item_se() -> tuple[float, dict[str, str]]:
    """SD over the 1,000 shared draws of EXP-017's Γ1 seed-mean contrast (five `wild_free` seeds
    minus base), from the saved arrays, each checked against EXP-017's summary digest."""
    summary = json.loads((EXP017 / "summary.json").read_text())
    pins = summary["artifacts"]["sha256"]
    root = ARTIFACTS_DIR / summary["artifacts"]["dir"]
    names = ["olmo3-7b-base", *(f"olmo3-7b-wild-free-seed{k}" for k in range(5))]
    draws = {}
    for n in names:
        path = root / f"{n}.npz"
        if hashlib.sha256(path.read_bytes()).hexdigest() != pins[n]:
            raise SystemExit(f"{n}: saved arrays differ from EXP-017's summary")
        draws[n] = np.load(path)["draws/w"]
    item = np.mean([draws[n] for n in names[1:]], axis=0) - draws["olmo3-7b-base"]
    return float(np.std(item, ddof=1)), {n: pins[n] for n in names}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, default=OUT)
    args = ap.parse_args()
    cfg = load_paired_config()
    s17 = json.loads((EXP017 / "summary.json").read_text())
    s19 = json.loads((EXP019 / "summary.json").read_text())
    sd17 = s17["sensitivities"]["seed_sd"]["wild_free"]
    v17, digests = gamma1_item_se()
    true = dict(TRUE, exp017_gamma1=float(s17["primary"]["gamma1"]["point"]))
    taus = {
        "exp017_sd": float(sd17["sd"]),
        "exp017_sd_upper90": float(sd17["upper"]),
        "exp019_sd": float(s19["reported"]["seed_sd"]["wild_free"]),
        **{f"grid_{t}": t for t in TAUS_GRID},
    }
    vs = {"exp017_gamma1": v17, "exp014_official": V_OFFICIAL, "p25_stress": V_STRESS}
    table = {
        vname: {
            tname: {
                dname: simulate_gamma1(d, tau, v, 5, m=1, cfg=cfg)["rates"]
                for dname, d in true.items()
            }
            for tname, tau in taus.items()
        }
        for vname, v in vs.items()
    }

    def decide(point: float, a: float) -> str:
        seeds = (point + np.asarray([-a, a, -a, a, 0.0]),)
        out = stage2_decision(
            point, np.asarray([-0.001, 0.001]), seeds, primary_contrasts=1, cfg=cfg
        )
        return str(out["outcome"])

    record = {
        "experiment": "EXP-020-s2-strengthen-wildfree-r128",
        "model": "ADR-0016 P2.5 / EXP-014 R-E5 note: normal seed effects (SD tau) per trained "
        "seed, normal item error (SD v) of the seed-mean contrast, known item variance, Welch "
        "df; one contrast (Γ1), m = 1, five seeds, base unseeded; 20,000 replicates, RNG seed 0 "
        "per cell",
        "margins": {"move": cfg.move_margin, "equivalence": cfg.equivalence_bound},
        "inputs": {"tau": taus, "v": vs, "true_delta": true, "exp017_arrays_sha256": digests},
        "rates": table,
        "reachability": {
            "moves": decide(0.06, 0.001),
            "moves_negative": decide(-0.06, 0.001),
            "bounded": decide(0.0, 0.001),
            "inconclusive": decide(0.0, 0.1),
        },
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(record, indent=1) + "\n")
    print(json.dumps({"v": vs, "tau": taus, "reachability": record["reachability"]}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
