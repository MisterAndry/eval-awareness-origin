"""Run the synthetic EXP-047 single-sequence CUDA gather comparison."""

from pathlib import Path
from sys import argv

from evalaware.blackbox.context_judgment_cuda_gather import run

if __name__ == "__main__":
    _, plan, assets, out, seconds = argv
    run(Path(plan), Path(assets), Path(out), int(seconds))
