"""Per-item test scores of a zero-shot cross-set run (ADR-0006; docs/methods/probes.md section 3).

A cross-set summary holds AUROCs and intervals only. The per-item scores behind them are kept so
that paired comparisons that were not planned in the run (for example post − base between two
models on the same test items, `paired_bootstrap_delta` or `delong_test`) can be computed later
without re-fitting anything:

- every cell, every classifier, every baseline: a compressed npz in artifacts/ (gitignored);
- the primary cell of every model plus the subtracted and the strongest surface baseline and the
  semantic baseline: a CSV next to summary.json in results/ (committed, < 500 KB).

Writing scores changes no number of the run: the scores are the arrays the AUROCs were computed
from.
"""

from __future__ import annotations

import csv
import io
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import numpy as np

from evalaware.stats.auroc import delong_test, paired_bootstrap_delta
from evalaware.stats.multiplicity import bh_fdr

MAX_RESULT_BYTES = 500 * 1024  # AGENTS.md section 4: committed results stay under 500 KB


def write_all_scores(
    path: Path,
    ids: Sequence[str],
    y: np.ndarray,
    baselines: Mapping[str, np.ndarray],
    models: Mapping[str, Mapping[str, Mapping[str, np.ndarray]]],
) -> None:
    """Write every per-item score of a run to a compressed npz at path.

    baselines: name -> scores (e.g. "surface/tfidf", "semantic"); models: model -> cell -> kind ->
    scores. Keys in the file: "ids", "y", "baseline/<name>", "model/<model>/<cell>/<kind>" (cell
    keys such as "L14/last_token" keep their slash). Scores are stored as float64, unrounded.
    """
    arrays: dict[str, np.ndarray] = {"ids": np.asarray(ids, dtype=str), "y": np.asarray(y, int)}
    n = len(ids)
    for name, s in baselines.items():
        arrays[f"baseline/{name}"] = _checked(s, n, name)
    for model, cells in models.items():
        for cell, kinds in cells.items():
            for kind, s in kinds.items():
                arrays[f"model/{model}/{cell}/{kind}"] = _checked(s, n, f"{model} {cell} {kind}")
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, **arrays)


def read_all_scores(path: Path) -> dict[str, np.ndarray]:
    """Inverse of write_all_scores: {key: array} with the keys described there."""
    with np.load(path, allow_pickle=False) as z:
        return {k: z[k] for k in z.files}


def primary_csv(ids: Sequence[str], y: np.ndarray, columns: Mapping[str, np.ndarray]) -> str:
    """CSV text with columns id, label, then one column per entry of columns (in order), floats
    with 7 significant digits. Returns the text; raises ValueError on a length mismatch."""
    n = len(ids)
    cols = {name: _checked(s, n, name) for name, s in columns.items()}
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["id", "label", *cols])
    y = np.asarray(y, dtype=int)
    for i in range(n):
        w.writerow([ids[i], int(y[i]), *(f"{cols[c][i]:.7g}" for c in cols)])
    return buf.getvalue()


def read_primary_csv(path: Path) -> tuple[list[str], np.ndarray, dict[str, np.ndarray]]:
    """Inverse of primary_csv: (ids, labels, {column: float scores})."""
    with open(path, newline="") as fh:
        rows = list(csv.reader(fh))
    header, body = rows[0], rows[1:]
    ids = [r[0] for r in body]
    y = np.array([int(r[1]) for r in body], dtype=int)
    cols = {name: np.array([float(r[j]) for r in body]) for j, name in enumerate(header) if j > 1}
    return ids, y, cols


def model_pair_deltas(
    y: np.ndarray,
    first: np.ndarray,
    second: np.ndarray,
    slices: Mapping[str, np.ndarray],
    *,
    n_boot: int,
    seed: int,
) -> dict[str, Any]:
    """AUROC(first) − AUROC(second) of two models' scores on the same test items (post − base).

    Every slice (index arrays into the test set) gets the paired item-bootstrap interval
    (`paired_bootstrap_delta`); the whole test set also gets the DeLong test. Returns {slice:
    {point, low, high}, "delong": {auc_a, auc_b, delta, z, p_value}}.
    """
    y = np.asarray(y, dtype=int)
    out: dict[str, Any] = {
        name: paired_bootstrap_delta(
            y[idx], first[idx], second[idx], n_boot=n_boot, seed=seed
        ).as_dict()
        for name, idx in slices.items()
    }
    d = delong_test(y, first, second)
    out["delong"] = {
        "auc_a": d.auc_a,
        "auc_b": d.auc_b,
        "delta": d.delta,
        "z": d.z,
        "p_value": d.p_value,
    }
    return out


def slice_delong_tests(
    y: np.ndarray,
    first: np.ndarray,
    second: np.ndarray,
    slices: Mapping[str, np.ndarray],
    families: Mapping[str, str],
    alpha: float = 0.05,
) -> dict[str, Any]:
    """DeLong's test of AUROC(first) − AUROC(second) on the slices of each family (post − base per
    source, EXP-012 Next item 3), with Benjamini-Hochberg control within the family.

    families: family name -> key prefix; a slice belongs to the first family whose prefix starts
    its key (e.g. "source_name=" for the plain source slices, "source_matched:" for the
    length-matched ones). Slices outside every family are not tested (their paired intervals are
    in model_pair_deltas). Returns {family: {prefix, alpha, n_rejected, tests: {slice: {delta,
    p_value, p_bh, rejected}}}}.
    """
    y = np.asarray(y, dtype=int)
    member: dict[str, list[str]] = {name: [] for name in families}
    for key in slices:
        family = next((f for f, prefix in families.items() if key.startswith(prefix)), None)
        if family is not None:
            member[family].append(key)
    out: dict[str, Any] = {}
    for family, keys in member.items():
        tests = {}
        for key in keys:
            idx = slices[key]
            d = delong_test(y[idx], first[idx], second[idx])
            tests[key] = {"delta": d.delta, "p_value": d.p_value}
        rejected, adjusted = bh_fdr(np.array([tests[k]["p_value"] for k in keys]), alpha=alpha)
        for k, rej, adj in zip(keys, rejected, adjusted, strict=True):
            tests[k]["p_bh"] = float(adj)
            tests[k]["rejected"] = bool(rej)
        out[family] = {
            "prefix": families[family],
            "alpha": alpha,
            "n_rejected": int(rejected.sum()),
            "tests": tests,
        }
    return out


def _checked(scores: np.ndarray, n: int, name: str) -> np.ndarray:
    s = np.asarray(scores, dtype=np.float64)
    if s.shape != (n,):
        raise ValueError(f"{name}: expected {n} scores, got shape {s.shape}")
    return s
