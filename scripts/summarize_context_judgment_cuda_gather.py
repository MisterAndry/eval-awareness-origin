"""Save safe aggregate results for the EXP-047 paired CUDA gather diagnostic."""

from pathlib import Path
from sys import argv

from evalaware.blackbox.context_judgment_caller import publish
from evalaware.blackbox.context_judgment_cuda_gather_report import summarize

if __name__ == "__main__":
    _, plan, source, prior, out, *earlier = argv
    publish(Path(out), summarize(Path(plan), Path(source), Path(prior), [Path(p) for p in earlier]))
