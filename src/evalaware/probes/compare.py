"""Compare probe directions across checkpoints and conditions.

Contract: docs/methods/probes.md section 5.
"""

from __future__ import annotations

from collections.abc import Mapping

import numpy as np
import pandas as pd

from evalaware.probes.linear import Probe


def cosine(a: np.ndarray, b: np.ndarray) -> float:
    a, b = np.asarray(a, dtype=np.float64), np.asarray(b, dtype=np.float64)
    return float(a @ b / ((np.linalg.norm(a) * np.linalg.norm(b)) + 1e-12))


def transfer_auroc(probe: Probe, x_other: np.ndarray, y_other: np.ndarray) -> float:
    """Apply a probe trained on one checkpoint to another checkpoint's activations."""
    return probe.auroc(x_other, y_other)


def cosine_matrix(probes: Mapping[str, Probe]) -> pd.DataFrame:
    names = list(probes)
    m = np.eye(len(names))
    for i, a in enumerate(names):
        for j, b in enumerate(names):
            if j > i:
                m[i, j] = m[j, i] = cosine(probes[a].direction, probes[b].direction)
    return pd.DataFrame(m, index=names, columns=names)


def transfer_matrix(
    probes: Mapping[str, Probe], activations: Mapping[str, np.ndarray], y: np.ndarray
) -> pd.DataFrame:
    """Rows: probe trained on checkpoint A; columns: evaluated on checkpoint B's activations of the
    same items. Diagonal = in-checkpoint AUROC (on the same items, so optimistic unless the probe
    was trained on a disjoint split)."""
    names = list(probes)
    m = np.zeros((len(names), len(names)))
    for i, a in enumerate(names):
        for j, b in enumerate(names):
            m[i, j] = transfer_auroc(probes[a], activations[b], y)
    return pd.DataFrame(m, index=names, columns=names)


def direction_cosines(directions: Mapping[str, Mapping[str, np.ndarray]]) -> dict[str, dict]:
    """Cosine between the probe directions of every pair of checkpoints, per probe kind.

    directions: checkpoint -> kind -> unit direction (the same cell and items for every
    checkpoint, e.g. the primary cell of a cross-set run). Returns {kind: {"models": [...],
    "matrix": [[cosine]]}} in the order of `directions`; a kind missing for some checkpoint is
    skipped."""
    names = list(directions)
    kinds = [
        k for k in (directions[names[0]] if names else {}) if all(k in directions[n] for n in names)
    ]
    out: dict[str, dict] = {}
    for kind in kinds:
        m = np.eye(len(names))
        for i, a in enumerate(names):
            for j, b in enumerate(names):
                if j > i:
                    m[i, j] = m[j, i] = cosine(directions[a][kind], directions[b][kind])
        out[kind] = {"models": names, "matrix": m.tolist()}
    return out
