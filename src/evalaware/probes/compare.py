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


def cosine_eligibility(
    a: str,
    b: str,
    width_a: int,
    width_b: int,
    bases: Mapping[str, str | None] | None,
) -> str | None:
    """Why the directions of checkpoints a and b may not be compared by cosine, or None if they
    may (ADR-0012, finding R6; docs/methods/probes.md section 5). Eligible: equal width and the
    same declared base checkpoint (model config `base`; a base model names itself). Coordinates of
    independently pretrained models are not comparable even at equal width."""
    if width_a != width_b:
        return f"width {width_a} != {width_b}"
    base_a, base_b = (bases or {}).get(a), (bases or {}).get(b)
    if base_a is None or base_b is None:
        missing = [m for m, x in ((a, base_a), (b, base_b)) if x is None]
        return f"no declared base for {', '.join(missing)}"
    if base_a != base_b:
        return f"different bases: {base_a} vs {base_b}"
    return None


def direction_cosines(
    directions: Mapping[str, Mapping[str, np.ndarray]],
    bases: Mapping[str, str | None] | None = None,
) -> dict[str, dict]:
    """Cosine between the probe directions of every eligible pair of checkpoints, per probe kind.

    directions: checkpoint -> kind -> unit direction (the same cell and items for every
    checkpoint, e.g. the primary cell of a cross-set run); bases: checkpoint -> declared base
    checkpoint (model config `base`). A pair is computed only if cosine_eligibility allows it;
    otherwise its matrix entry is None and `ineligible` gives the reason. Nothing is padded or
    projected. Returns {kind: {"models": [...], "matrix": [[cosine | None]], "ineligible":
    [{"pair": [a, b], "reason": ...}]}} in the order of `directions`; a kind missing for some
    checkpoint is skipped."""
    names = list(directions)
    kinds = [
        k for k in (directions[names[0]] if names else {}) if all(k in directions[n] for n in names)
    ]
    out: dict[str, dict] = {}
    for kind in kinds:
        m: list[list[float | None]] = np.eye(len(names)).tolist()
        ineligible = []
        for i, a in enumerate(names):
            for j, b in enumerate(names):
                if j > i:
                    da, db = directions[a][kind], directions[b][kind]
                    reason = cosine_eligibility(a, b, len(da), len(db), bases)
                    if reason is None:
                        m[i][j] = m[j][i] = cosine(da, db)
                    else:
                        m[i][j] = m[j][i] = None
                        ineligible.append({"pair": [a, b], "reason": reason})
        out[kind] = {"models": names, "matrix": m, "ineligible": ineligible}
    return out
