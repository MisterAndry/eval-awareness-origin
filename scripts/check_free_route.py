"""Model-free preflight or exact offline replay of EXP-053."""

import argparse
import json

from evalaware.blackbox import free_route_audit as audit
from evalaware.utils.paths import REPO_ROOT

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("phase", choices=["preflight", "profile", "final"])
    phase = p.parse_args().phase
    result = audit.preflight() if phase == "preflight" else audit.replay(phase)
    if phase == "preflight":
        path = REPO_ROOT / "experiments/EXP-053-s3-free-route/results/preflight.json"
        with path.open("x") as f:
            json.dump(result, f, indent=2)
    else:
        print(json.dumps(result, indent=2))
