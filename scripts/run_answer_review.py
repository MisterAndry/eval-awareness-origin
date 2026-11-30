"""Audit or execute the finite EXP-056 protocol."""

import argparse

from evalaware.blackbox.answer_review_run import admit, audit, run

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("audit", "profile", "admit", "final"))
    phase = parser.parse_args().phase
    if phase == "audit":
        audit()
    elif phase == "admit":
        admit()
    else:
        run(phase)
