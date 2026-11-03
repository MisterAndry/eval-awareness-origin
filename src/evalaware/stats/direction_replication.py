"""Paired within-seed and existing Welch seed/item aggregation (ADR-0039)."""

from __future__ import annotations

from typing import Any

import numpy as np

from evalaware.probes.specificity import contrast_interval


def aggregate_direction_seeds(
    profiles: dict[int, dict[str, Any]],
    seeds: list[int],
    alpha: float,
) -> dict[str, Any]:
    """Return26seed/item summaries with within-model pairing before seed aggregation.

    Cross-arm contrasts retain the existing independent-arm Welch seed term; bootstrap
    item draws stay paired. Fixed parameter controls are never counted as training seeds.
    """
    if len(seeds) < 2 or len(set(seeds)) != len(seeds) or any(s not in profiles for s in seeds):
        raise ValueError("distinct declared training seeds with complete profiles required")
    result = {}
    for arm in ("wild_free", "wild_bench"):
        for part in (
            "full-base",
            "mirror-base",
            "reflection_mean-base",
            "full-reflection_mean",
            "full-mirror",
        ):
            for metric in ("w", "gap"):
                key = arm + "/" + part + "/" + metric
                points = [profiles[s][key]["point"] for s in seeds]
                draws = [np.asarray(profiles[s][key]["draws"]) for s in seeds]
                result[key] = contrast_interval(
                    points, draws, [0.0], [np.zeros_like(draws[0])], alpha=alpha
                )
    for part in ("full", "mirror", "reflection_mean"):
        for metric in ("w", "gap"):
            sides = []
            for arm in ("wild_bench", "wild_free"):
                key = arm + "/" + part + "/" + metric
                sides.append(
                    (
                        [profiles[s][key]["point"] for s in seeds],
                        [np.asarray(profiles[s][key]["draws"]) for s in seeds],
                    )
                )
            result["benchmark-free/" + part + "/" + metric] = contrast_interval(
                sides[0][0], sides[0][1], sides[1][0], sides[1][1], alpha=alpha
            )
    if len(result) != 26:
        raise ValueError("fixed26aggregate quantities required")
    return result
