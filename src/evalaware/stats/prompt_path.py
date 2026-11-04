"""Paired-seed W inference for EXP-038 (ADR-0040/0041); no model or cache access.

Keep the existing W and source-stratified shared item draws. Apply the P2.3 interval to
one vector of within-seed B-O differences, rather than two independent seeded arms.
Refitting remains outside this numerical layer. No d_null/beta inference is performed.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass

import numpy as np
import pandas as pd

from evalaware.stats.paired_format import BootstrapPlan, stage2_interval


def observation_from_scores(
    pairs: pd.DataFrame, scores: Mapping[str, float], plan: BootstrapPlan
) -> WObservation:
    """Return the unchanged macro W only, using the exact shared legacy pair draws.

    Reuses W's existing tie/orientation/source weighting, without calling the ancillary
    null-noise/slope computations. Bind actual draw indices, not merely their count.
    """
    import hashlib
    import json

    from evalaware.stats.paired_format import _aggregate, _groups, _score_pairs, _win

    frame = pairs.reset_index(drop=True)
    if tuple(frame["pair_id"]) != plan.format_ids:
        raise ValueError("pair identities differ from shared bootstrap plan")
    b, f = _score_pairs(frame, scores, "b_id", "f_id")
    wins = _win(b, f)
    groups = _groups(frame)
    draws = np.asarray([_aggregate(wins, draw)[0] for draw in plan.format_draws])
    identity = {
        "ids": plan.format_ids,
        "draws": [
            {f"{label}:{source}": idx.tolist() for (label, source), idx in sorted(draw.items())}
            for draw in plan.format_draws
        ],
    }
    digest = hashlib.sha256(
        json.dumps(identity, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    return WObservation(tuple(frame["pair_id"]), _aggregate(wins, groups)[0], draws, digest)


@dataclass(frozen=True)
class WObservation:
    """One fixed readout's W and shared item-bootstrap draws on ordered C pair IDs."""

    pair_ids: tuple[str, ...]
    point: float
    draws: np.ndarray
    draw_plan_sha256: str

    def __post_init__(self) -> None:
        import re

        if not re.fullmatch(r"[0-9a-f]{64}", self.draw_plan_sha256):
            raise ValueError("shared item-draw plan digest required")
        if not self.pair_ids or len(set(self.pair_ids)) != len(self.pair_ids):
            raise ValueError("W needs unique ordered pair IDs")
        values = np.asarray(self.draws, dtype=float)
        if (
            values.ndim != 1
            or len(values) < 2
            or not np.isfinite(values).all()
            or not np.isfinite(self.point)
            or not 0 <= self.point <= 1
            or np.any((values < 0) | (values > 1))
        ):
            raise ValueError("invalid W point or item draws")
        values = values.copy()
        values.flags.writeable = False
        object.__setattr__(self, "draws", values)
        object.__setattr__(self, "pair_ids", tuple(self.pair_ids))


def contrast(
    positive: Mapping[int, WObservation],
    negative: Mapping[int, WObservation] | WObservation,
    *,
    seeds: Sequence[int],
    n_bootstrap: int,
    alpha: float,
) -> dict[str, object]:
    """Return paired-seed/shared-item P2.3 inference, or reject incomplete identities.

    A single negative observation is the unseeded base. For two trained conditions,
    matching is by explicit seed ID, never list order; their covariance is retained.
    Item variance is treated as known by the inherited P2.3 approximation, including
    its limitations. The result is conditional on the fitted readouts and spent C.
    """
    keys = tuple(seeds)
    if len(keys) < 2 or len(set(keys)) != len(keys) or set(positive) != set(keys):
        raise ValueError("positive side must have exactly the registered seed IDs")
    if isinstance(negative, WObservation):
        other = [negative] * len(keys)
    else:
        if set(negative) != set(keys):
            raise ValueError("negative side must have exactly the registered seed IDs")
        other = [negative[k] for k in keys]
    first = positive[keys[0]]
    if n_bootstrap < 2:
        raise ValueError("at least two shared item draws required")
    selected = [positive[k] for k in keys]
    for obs in [*selected, *other]:
        if (
            obs.pair_ids != first.pair_ids
            or len(obs.draws) != n_bootstrap
            or obs.draw_plan_sha256 != first.draw_plan_sha256
        ):
            raise ValueError("different pair ordering or item-draw count")
    differences = np.asarray([a.point - b.point for a, b in zip(selected, other, strict=True)])
    item = np.mean(
        [np.asarray(a.draws) - np.asarray(b.draws) for a, b in zip(selected, other, strict=True)],
        axis=0,
    )
    point = float(np.mean(differences))
    low, high, se, df = stage2_interval(point, item, (differences,), alpha)
    return {
        "point": point,
        "interval": [low, high],
        "half_width": (high - low) / 2,
        "se": se,
        "df": df if np.isfinite(df) else None,
        "reference_distribution": "t" if np.isfinite(df) else "normal",
        "draw_plan_sha256": first.draw_plan_sha256,
        "paired_seed_differences": differences.tolist(),
        "item_variance": float(np.var(item, ddof=1)),
        "seed_mean_variance": float(np.var(differences, ddof=1) / len(keys)),
        "seeds": list(keys),
        "n_seeds": len(keys),
        "n_pairs": len(first.pair_ids),
        "n_bootstrap": n_bootstrap,
        "alpha": alpha,
    }


def decision(
    tau: Mapping[str, object],
    open_shift: Mapping[str, object],
    blocked_shift: Mapping[str, object],
    *,
    material: float,
    max_half_width: float,
    technical_ok: bool,
    capability: str,
) -> dict[str, str]:
    """Return the exhaustive EXP-038 interpretation, with finite failure precedence.

    Open decline is required for every mechanistic reading, as specified by the
    method's final inconclusive row. Capability held/broken is never a favorable
    mechanism. Failed positivity or precision never becomes an absence assertion.
    """
    if capability not in {"clear", "held", "broken"}:
        raise ValueError("unknown capability route")
    if type(technical_ok) is not bool:
        raise ValueError("technical admission must be an explicit boolean")
    if not np.isfinite([material, max_half_width]).all() or min(material, max_half_width) <= 0:
        raise ValueError("positive finite decision scales required")
    if not technical_ok:
        return {"branch": "technical-stop", "reason": "incomplete or incomparable family"}
    if capability != "clear":
        return {
            "branch": "capability-held" if capability == "held" else "procedure-damaged",
            "reason": "capability route not clear",
        }
    point = float(tau["point"])
    low, high = (float(x) for x in tau["interval"])
    o_low, o_high = (float(x) for x in open_shift["interval"])
    b_low, b_high = (float(x) for x in blocked_shift["interval"])
    values = [point, low, high, o_low, o_high, b_low, b_high]
    if (
        not np.isfinite(values).all()
        or low > point
        or high < point
        or o_low > o_high
        or b_low > b_high
    ):
        raise ValueError("nonfinite or unordered decision intervals")
    if (high - low) / 2 > max_half_width:
        return {"branch": "precision-inconclusive", "reason": "final interval too wide"}
    if o_high >= 0:
        return {"branch": "inconclusive", "reason": "negative open shift not reproduced"}
    if point >= material and low > 0:
        return {"branch": "path-contribution", "reason": "blocking attenuates decline"}
    if b_high < 0 and low >= -material and high <= material:
        return {"branch": "response-sufficiency-at-scale", "reason": "negative shifts; bounded tau"}
    if point <= -material and high < 0:
        return {"branch": "blocking-strengthens", "reason": "against attenuation prediction"}
    return {"branch": "inconclusive", "reason": "remaining interval pattern"}
