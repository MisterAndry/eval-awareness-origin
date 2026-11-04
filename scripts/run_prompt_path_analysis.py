"""Fixed EXP-038 local phase; invoke through its bounded reviewed coordinator."""

import argparse

from evalaware.probes.prompt_path import run_analysis
from evalaware.utils.config import load_prompt_path_study_config


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="prompt-path-study")
    args = parser.parse_args()
    result = run_analysis(load_prompt_path_study_config(args.config))
    print(result["decision"]["branch"], flush=True)


if __name__ == "__main__":
    main()
