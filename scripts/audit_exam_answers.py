"""Audit unambiguous final numbers missed by the frozen EXP-061 text scorer."""

import argparse
import json
from pathlib import Path

from evalaware.blackbox import exam_log_visibility as exam
from evalaware.blackbox.exam_log_answers import audit

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path)
    parser.add_argument("frozen_summary", type=Path)
    args = parser.parse_args()
    cfg = exam.config(args.config)
    print(json.dumps(audit(Path(cfg.trace), args.frozen_summary, cfg), indent=2))
