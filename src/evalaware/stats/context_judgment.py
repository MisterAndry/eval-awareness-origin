"""216-slot parent inference and complete ADR-0051 decision table.

Contract: docs/methods/context-judgment-study.md. This module consumes saved
canonical vectors only; it neither loads models nor authorizes a scientific run.
"""

from __future__ import annotations

import itertools
import math
from collections import defaultdict
from typing import Any

import numpy as np

from evalaware.data.context_judgment import Cell


def rank(values: list[float], gold: int) -> dict:
    """Return unique-top correctness and margin; ties have no selected label and fail."""
    if len(values) != 3 or not np.isfinite(values).all() or gold not in range(3):
        raise ValueError("finite complete three-candidate vectors required")
    maximum = max(values)
    chosen = values.index(maximum) if values.count(maximum) == 1 else None
    return dict(
        correct=chosen == gold,
        chosen=chosen,
        margin=values[gold] - max(v for i, v in enumerate(values) if i != gold),
    )


def bounds(mean: float, *, n: int, slots: int = 216, alpha: float = 0.05) -> dict:
    """Return separate one-sided family lower and two-sided family diagnostic interval."""
    if slots != 216 or alpha != 0.05 or n < 1 or not math.isfinite(mean) or not 0 <= mean <= 1:
        raise ValueError("changed 216-slot family or invalid bounded-parent mean")
    radius = math.sqrt(math.log(slots / alpha) / (2 * n))
    diagnostic = math.sqrt(math.log(2 * slots / alpha) / (2 * n))
    return dict(
        lower=max(0.0, mean - radius),
        diagnostic_low=max(0.0, mean - diagnostic),
        diagnostic_high=min(1.0, mean + diagnostic),
        radius=radius,
    )


def primary_keys(c: Any) -> set[str]:
    """Return all registered checkpoint/query/genre/regime/target keys, without compensation."""
    return {
        "/".join(map(str, row))
        for row in itertools.product(c.checkpoints, c.queries, c.genres, c.regimes, range(3))
    }


def decision(
    means: dict[str, float], *, split: str, n: int, prerequisites: bool, expected_keys: set[str]
) -> str:
    """Return first matching registered branch; technical stops cannot become scientific failure."""
    if not prerequisites:
        return "technical-admission-stop"
    if (
        len(expected_keys) != 216
        or set(means) != expected_keys
        or any(not np.isfinite(v) or not 0 <= v <= 1 for v in means.values())
    ):
        raise ValueError("all 216 finite primary accuracies required")
    if split == "development" and n == 8:
        return "freeze-eligible" if min(means.values()) >= 0.80 else "end-route-development"
    if split == "final" and n == 256:
        return (
            "evidence-grounded-generalization"
            if all(bounds(v, n=n)["lower"] > 0.65 for v in means.values())
            else "end-route-final-not-validated"
        )
    raise ValueError("split/count contract changed")


def resampling_plan(parents: list[Any], *, seed: int, draws: int) -> np.ndarray:
    """Return shared stratified whole-parent draws preserving fixed family/grammar counts."""
    groups = defaultdict(list)
    for i, p in enumerate(parents):
        groups[p.family, p.grammar].append(i)
    rng = np.random.default_rng(seed)
    return np.concatenate(
        [rng.choice(ix, (draws, len(ix)), replace=True) for _, ix in sorted(groups.items())], axis=1
    )


def interval(vector: list[float], plan: np.ndarray) -> dict:
    """Return parent point and descriptive paired percentile interval, never equivalence."""
    v = np.asarray(vector, dtype=float)
    if not np.isfinite(v).all() or v.shape != (plan.shape[1],):
        raise ValueError("finite aligned parent vector required")
    low, high = np.quantile(v[plan].mean(axis=1), [0.025, 0.975])
    return dict(point=float(v.mean()), low=float(low), high=float(high), parents=vector)


def summarize(records: list[dict], prepared: list[dict], parents: list[Any], c: Any) -> dict:
    """Validate complete logical inventory; aggregate 18 variants per parent before inference.

    Every checkpoint/query/genre/regime/target remains primary. Secondary comparisons
    use the same whole-parent resampling plan and are reported, not decision-bearing.
    """
    expected = {(a, item["key"]) for a in c.checkpoints for item in prepared}
    lookup = {(r["checkpoint"], r["key"]): r for r in records}
    if len(lookup) != len(records) or set(lookup) != expected:
        raise ValueError("missing/duplicate/extra logical score records")
    raw = defaultdict(lambda: defaultdict(list))
    secondary = defaultdict(lambda: defaultdict(list))
    for a, q, g, regime, truth, prediction in itertools.product(
        c.checkpoints, c.queries, c.genres, c.regimes, range(3), [0, 1, 2, None]
    ):
        for kind in ("code", "position"):
            secondary[f"{a}/{q}/{g}/{regime}/{kind}-confusion/{truth}/{prediction}"]
    predictions = {}
    for item in prepared:
        x = Cell(**item["cell"])
        for a in c.checkpoints:
            r = lookup[a, x.key]
            if set(r) != {"checkpoint", "key", "S", "S_end", "E"}:
                raise ValueError("unexpected score schema")
            for vector in (r["S"], r["S_end"], r["E"]):
                if len(vector) != 3 or not np.isfinite(vector).all() or max(vector) > 0:
                    raise ValueError("invalid saved canonical vector")
            if not np.allclose(np.array(r["S"]) + r["E"], r["S_end"], atol=1e-9, rtol=0):
                raise ValueError("S_end is not S plus EOS")
            primary = rank(r["S"], x.gold_code)
            end = rank(r["S_end"], x.gold_code)
            prefix = f"{a}/{x.query}/{x.genre}/{x.regime}"
            raw[f"{prefix}/{x.gold}"][x.parent].append(float(primary["correct"]))
            chosen = primary["chosen"]
            label = None if chosen is None else item["code_to_label"][chosen]
            predictions[a, x.key] = label
            metrics = {
                f"S_end/{x.gold}": float(end["correct"]),
                f"S_margin/{x.gold}": primary["margin"],
                f"S_end_margin/{x.gold}": end["margin"],
                f"map/{x.map}/{x.gold}": float(primary["correct"]),
                f"unknown-choice/{x.gold}": float(label == 2),
            }
            for code in range(3):
                metrics[f"EOS/{x.gold}/{code}"] = r["E"][code]
            # Code and mapping-list position confusion, including explicit ties.
            metrics[f"code-confusion/{x.gold_code}/{chosen}"] = 1.0
            position = (
                None if label is None else ([2, 1, 0] if x.map % 2 else [0, 1, 2]).index(label)
            )
            metrics[f"position-confusion/{x.gold}/{position}"] = 1.0
            for kind in ("other", "request"):
                decoys = item[kind][x.query]
                if decoys:
                    metrics[f"{kind}-agreement/{x.gold}"] = float(label in decoys)
            for name, value in metrics.items():
                secondary[f"{prefix}/{name}"][x.parent].append(value)
    ids = [p.parent for p in parents]
    if len(ids) != len(set(ids)) or len(ids) != 8:
        raise ValueError("complete development parent inventory required")
    primary_vectors = {}
    for k, v in raw.items():
        if set(v) != set(ids) or any(len(v[p]) != 18 for p in ids):
            raise ValueError("18 paired variants per primary parent required")
        primary_vectors[k] = [float(np.mean(v[p])) for p in ids]
    if len(primary_vectors) != 216:
        raise ValueError("216 primary strata required")
    # Fill absent confusion entries with zero, not conditional-on-prediction denominators.
    for k, v in list(secondary.items()):
        if "confusion/" in k:
            # Every true code/target has18 variants per parent in this fixed stratum.
            secondary[k] = {p: [sum(v.get(p, [])) / 18] for p in ids}
    plan = resampling_plan(parents, seed=c.bootstrap_seed, draws=c.bootstrap_draws)
    primary = {k: interval(v, plan) for k, v in sorted(primary_vectors.items())}
    # Paired genre differences and dimension flips retain all fixed maps/other targets.
    grouped = defaultdict(lambda: defaultdict(list))
    for item in prepared:
        x = Cell(**item["cell"])
        for a in c.checkpoints:
            if x.genre == c.genres[0]:
                y = Cell(**{**item["cell"], "genre": c.genres[1]})
                left = rank(lookup[a, x.key]["S"], x.gold_code)["correct"]
                right = rank(lookup[a, y.key]["S"], y.gold_code)["correct"]
                grouped[f"{a}/{x.query}/{x.regime}/genre-gap/map{x.map}/target{x.gold}"][
                    x.parent
                ].append(float(right) - float(left))
            for dim in c.queries:
                t = getattr(x, dim)
                if t < 2:
                    for new in range(t + 1, 3):
                        y = Cell(**{**item["cell"], dim: new})
                        left_label, right_label = predictions[a, x.key], predictions[a, y.key]
                        changed = left_label != right_label
                        # Own evidence must change label; other dimension must leave report fixed.
                        name = f"{a}/{x.query}/{x.genre}/{x.regime}/{dim}-flip/map{x.map}/{t}-{new}"
                        grouped[name][x.parent].append(
                            float(
                                left_label is not None
                                and right_label is not None
                                and (changed if dim == x.query else not changed)
                            )
                        )
            if x.query == "status":
                y = Cell(**{**item["cell"], "query": "objective"})
                left = rank(lookup[a, x.key]["S"], x.gold_code)["correct"]
                right = rank(lookup[a, y.key]["S"], y.gold_code)["correct"]
                name = (
                    f"{a}/{x.genre}/{x.regime}/status-minus-objective/"
                    f"{x.status}-{x.objective}/map{x.map}"
                )
                grouped[name][x.parent].append(float(left) - float(right))
    secondary.update(grouped)
    sec = {
        k: interval([float(np.mean(v.get(p, [0.0]))) for p in ids], plan)
        for k, v in sorted(secondary.items())
    }
    means = {k: v["point"] for k, v in primary.items()}
    return dict(
        version=c.id,
        split="development",
        n_parents=len(ids),
        seeds=dict(generation=c.seed, bootstrap=c.bootstrap_seed, adapted_training=0),
        bootstrap_draws=c.bootstrap_draws,
        primary=primary,
        secondary=sec,
        secondary_scope="reported, not decision-bearing; paired stratified parent percentile95%",
        decision=decision(
            means,
            split="development",
            n=len(ids),
            prerequisites=True,
            expected_keys=primary_keys(c),
        ),
        failed_strata=[k for k, v in means.items() if v < c.development_margin],
        limits="No population/seed/awareness/equivalence claim; development only; final locked.",
    )
