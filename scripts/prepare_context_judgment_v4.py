"""Pin existing local EXP-047 inputs without scientific model access."""

import argparse
import json
from pathlib import Path

from evalaware.blackbox.context_admission_v4 import forecast_from_smoke, prepare_inputs
from evalaware.blackbox.context_procedural_v4 import publish_custody_pointer

if __name__ == "__main__":
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    parser.add_argument(
        "--action", choices=["inputs", "seal", "complete", "forecast"], default="inputs"
    )
    args = parser.parse_args()
    if args.action in {"inputs", "forecast"}:
        if args.output is None:
            parser.error("this action requires an immutable output path")
        result = (
            prepare_inputs(args.config, args.output)
            if args.action == "inputs"
            else forecast_from_smoke(args.config, args.output)
        )
    else:
        if args.output is not None:
            parser.error("custody pointers use configured locations")
        result = publish_custody_pointer(args.config, complete=args.action == "complete")
    print(json.dumps(result))
