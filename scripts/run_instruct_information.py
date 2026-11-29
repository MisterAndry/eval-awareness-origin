"""Pin/preflight, profile, or execute the sole admitted official Instruct final."""

import argparse

from evalaware.blackbox.instruct_information_run import pin, run

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("pin", "profile", "final"))
    args = parser.parse_args()
    pin() if args.phase == "pin" else run(args.phase)
