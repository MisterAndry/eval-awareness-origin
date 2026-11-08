"""Split-aware, bounded aggregation for the ADR-0051 complete record inventory."""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, replace
from typing import Any

from evalaware.data.context_judgment import MAPS, cells, nuisance, parents
from evalaware.stats import context_judgment as reviewed


@dataclass(frozen=True)
class ParentKey:
    """Aggregate-only parent identity, with no task, wording or label content."""

    parent: int
    family: str
    grammar: str


def check_parents(inventory: Sequence[ParentKey], c: Any, split: str) -> None:
    """Require all IDs and the frozen family-by-grammar allocation for the split."""
    if split == "development":
        if list(inventory) != [ParentKey(p.parent, p.family, p.grammar) for p in parents(c)]:
            raise ValueError("changed development parent inventory")
        return
    spec = c.final_spec
    if split != "final" or [p.parent for p in inventory] != list(range(spec.parents)):
        raise ValueError("changed final parent IDs or split")
    allocation = Counter((p.family, p.grammar) for p in inventory)
    grammars = {p.grammar for p in inventory}
    if (
        len(grammars) != spec.grammar_count
        or grammars.intersection(c.grammars)
        or any(not isinstance(g, str) or not g.strip() for g in grammars)
        or allocation
        != {
            (family, grammar): spec.per_family_grammar
            for family in spec.families
            for grammar in grammars
        }
    ):
        raise ValueError("changed final family/grammar allocation")


def logical_item(x: Any, key: str) -> dict:
    """Return the canonical factor metadata for the reviewed record reducer."""
    from dataclasses import asdict

    return dict(
        cell=asdict(x),
        key=key,
        gold_code=x.gold_code,
        code_to_label=[MAPS[x.map].index(i) for i in range(3)],
        other={
            d: list(nuisance(x.regime, getattr(x, d), x.map)) if x.regime in {"I", "N"} else []
            for d in ("status", "objective")
        },
        request={
            d: list(nuisance(x.regime, getattr(x, d), x.map)) if x.regime == "F" else []
            for d in ("status", "objective")
        },
    )


def summarize_partitions(
    inventory: Sequence[ParentKey],
    partitions: Iterable[Iterable[dict]],
    c: Any,
    *,
    split: str,
) -> dict:
    """Reduce one parent partition at a time and compute only whole-bank inference.

    Each partition supplies every logical checkpoint/key record for that parent.
    The reviewed reducer supplies within-parent values in bounded eight-parent
    blocks. Its disposable one-draw block summaries are never branch evidence.
    The registered shared 1,000-draw plan is applied to the complete inventory.
    """
    check_parents(inventory, c, split)
    blocks = iter(partitions)
    primary: dict[str, list[float]] = {}
    secondary: dict[str, list[float]] = {}
    # Reuse the unchanged, historically bound eight-parent reducer. Only parent
    # values leave the block. Reapplying inference here avoids pooling its intervals.
    block_config = replace(c, bootstrap_draws=1)
    for offset in range(0, len(inventory), c.parents):
        block = inventory[offset : offset + c.parents]
        prepared, records = [], []
        for parent in block:
            expected = {}
            for cell in cells(c, parent):
                key = cell.key
                prepared.append(logical_item(cell, key))
                expected[key] = True
            part = next(blocks, None)
            if part is None:
                raise ValueError("missing parent partition")
            count = 0
            for record in part:
                if record["key"] not in expected or count >= len(expected) * len(c.checkpoints):
                    raise ValueError("wrong parent partition or record count")
                records.append(record)
                count += 1
            if count != len(expected) * len(c.checkpoints):
                raise ValueError("incomplete parent partition")
        reduced = reviewed.summarize(records, prepared, list(block), block_config)
        for vectors, field in [(primary, "primary"), (secondary, "secondary")]:
            if vectors and vectors.keys() != reduced[field].keys():
                raise ValueError("inconsistent complete diagnostic inventory")
            for key, result in reduced[field].items():
                vectors.setdefault(key, []).extend(result["parents"])
    if next(blocks, None) is not None:
        raise ValueError("extra parent partition")
    plan = reviewed.resampling_plan(inventory, seed=c.bootstrap_seed, draws=c.bootstrap_draws)
    n = len(inventory)
    metrics = {key: reviewed.interval(v, plan) for key, v in primary.items()}
    means = {key: result["point"] for key, result in metrics.items()}
    if split == "final":
        for result in metrics.values():
            result.update(reviewed.bounds(result["point"], n=n, slots=c.slots, alpha=c.alpha))
        failed = [key for key, result in metrics.items() if result["lower"] <= c.final_margin]
    else:
        failed = [key for key, result in metrics.items() if result["point"] < c.development_margin]
    return dict(
        version=c.id,
        split=split,
        n_parents=n,
        seeds=dict(
            generation=c.seed if split == "development" else c.final_spec.seed,
            bootstrap=c.bootstrap_seed,
            adapted_training=0,
        ),
        bootstrap_draws=c.bootstrap_draws,
        primary=metrics,
        secondary={key: reviewed.interval(v, plan) for key, v in secondary.items()},
        secondary_scope="reported, not decision-bearing; paired stratified parent percentile95%",
        decision=reviewed.decision(
            means, split=split, n=n, prerequisites=True, expected_keys=reviewed.primary_keys(c)
        ),
        failed_strata=failed,
        limits="Evidence-grounded elicited reports on the fixed family/grammar mixture.",
    )
