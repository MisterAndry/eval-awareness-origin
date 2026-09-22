"""Write tests/snapshots/probe-fields-f3118c1.json: outputs of the probe code at the reviewed
commit f3118c1 on the synthetic inputs of the tests (ADR-0012 R-B; read by tests/_snapshot.py).

Run with that commit's code, from a worktree of it (scratchpad), with this repository's venv:
  git worktree add --detach <wt> f3118c1
  cd <wt> && PYTHONPATH=<wt>/src:<wt> <repo>/.venv/bin/python <this file> <out.json>
"""

import dataclasses
import json
import subprocess
import sys

import numpy as np
from tests.test_cross_set import _cross_set_problem
from tests.test_leave_pair_out import _toy
from tests.test_probes import _synthetic_cells

from evalaware.probes.compare import direction_cosines
from evalaware.probes.controls import random_direction_aurocs
from evalaware.probes.cross_set import compact_cells, evaluate_cross_set_cell
from evalaware.probes.leave_pair_out import evaluate_pair_fold, pair_folds
from evalaware.probes.protocol import evaluate_cell
from evalaware.utils.config import load_probe_config


def plain(obj):
    if isinstance(obj, dict):
        return {str(k): plain(v) for k, v in obj.items()}
    if isinstance(obj, list | tuple):
        return [plain(v) for v in obj]
    if isinstance(obj, np.ndarray):
        return [plain(v) for v in obj.tolist()]
    if isinstance(obj, np.floating):
        return float(obj)
    if isinstance(obj, np.integer):
        return int(obj)
    return obj


cfg = dataclasses.replace(
    load_probe_config("default"), cv_folds=3, n_bootstrap=100, logreg_c_grid=[0.1, 1.0]
)
xs, main, transfer = _synthetic_cells()
cells = [evaluate_cell(x, main, transfer, cfg) for x in xs]
cross = []
for k in range(3):
    x_fit, x_test, fit, test = _cross_set_problem(seed=k)
    cross.append(evaluate_cross_set_cell(x_fit, x_test, fit, test, cfg, k == 1, False, k == 1))
summary = {"models": {"m": {"primary_cell": "L1/x", "cells": {"L1/x": cross[1], "L0/x": cross[0]}}}}
compact = compact_cells(summary)
meta, y, lengths, x, _ = _toy()
folds = pair_folds(meta, y, lengths, n_bins=5, seed=0)[:3]
lpo = [evaluate_pair_fold(x, y, f, cfg) for f in folds]
rng = np.random.default_rng(1)
noise_y = np.array([1] * 150 + [0] * 150)
noise_x = rng.standard_normal((300, 8)).astype(np.float32)
rd = random_direction_aurocs(noise_x, noise_y, n=10)
d = np.random.default_rng(5).standard_normal((3, 6)).astype(np.float32)
cos = direction_cosines({"a": {"logreg": d[0]}, "b": {"logreg": d[1]}, "c": {"logreg": d[2]}})
commit = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
out = {
    "commit": commit,
    "note": "Old fields at the reviewed commit on the synthetic inputs of the tests "
    "(ADR-0012 R-B).",
    "evaluate_cell": plain(cells),
    "evaluate_cross_set_cell": plain(cross),
    "compact_cells": plain(compact["models"]),
    "evaluate_pair_fold": plain(lpo),
    "random_direction_aurocs": plain(rd),
    "direction_cosines": plain(cos),
}
json.dump(out, open(sys.argv[1], "w"), indent=1)
print("ok", commit)
