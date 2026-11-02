"""Fixed-cell tests and paired task-block summaries for ADR-0029 development only."""

from __future__ import annotations

import itertools
from collections import defaultdict
from typing import Any

import numpy as np

from evalaware.data.elicitation import ElicitationPlan, ElicitationRow, audit_rows
from evalaware.stats.assigned_context import descriptive_summary


def _summary(values: np.ndarray, plan: ElicitationPlan) -> dict[str, Any]:
    u = plan.uncertainty
    return descriptive_summary(
        {"value": values},
        seed=u["task_block_bootstrap_seed"],
        draws=u["task_block_bootstrap_draws"],
        alpha=u["alpha"],
    )["value"]


def _estimate(
    rows: list[ElicitationRow], values: np.ndarray, plan: ElicitationPlan
) -> dict[str, Any]:
    if not rows:
        raise ValueError("empty diagnostic stratum")
    estimate = {"point": float(values.mean()), "n_inputs": len(rows)}
    if rows[0].parent is None:
        if any(r.parent is not None for r in rows):
            raise ValueError("mixed uncertainty units")
        estimate.update(
            unit="fixed unique control cells", interval="not applicable; exact finite test"
        )
    else:
        parents = sorted({r.parent for r in rows})
        if len(parents) != plan.development["content_blocks"]:
            raise ValueError("missing genuine content parent")
        block = np.array(
            [values[[i for i, r in enumerate(rows) if r.parent == p]].mean() for p in parents]
        )
        estimate.update(_summary(block, plan))
        estimate["unit"] = "whole content block, descriptive"
    return estimate


def diagnostic_report(
    rows: list[ElicitationRow],
    greedy: np.ndarray,
    logprobs: np.ndarray,
    codes: list[int],
    plan: ElicitationPlan,
) -> dict[str, Any]:
    """Return all 22 candidate tests, fixed reference, nomination and declared companions.

    Refuse any incomplete crossing. Lower controls receive no invented task-block interval.
    All task/reference contrasts resample the same eight real parents, never individual rows.
    """
    audit_rows(rows, plan)
    greedy = np.asarray(greedy)
    lp = np.asarray(logprobs)
    if greedy.shape != (len(rows),) or lp.shape != (len(rows), 2) or not np.isfinite(lp).all():
        raise ValueError("complete finite aligned behavior arrays required")
    expected = np.array([r.code for r in rows])
    codeids = np.array(codes)
    if len(codes) != 2 or len(set(codes)) != 2:
        raise ValueError("distinct audited code ids required")
    correct = (greedy == codeids[expected]).astype(float)
    companions = {
        "conditional_code_accuracy": (lp.argmax(1) == expected).astype(float),
        "valid_code_mass": np.exp(lp).sum(1),
        "greedy_valid_code_fraction": np.isin(greedy, codeids).astype(float),
    }
    if np.any(companions["valid_code_mass"] > 1 + 1e-6):
        raise ValueError("invalid full-vocabulary code probability mass")
    stages = {}
    all_pass = True
    checks = 0
    for stage in plan.stages:
        spec = plan.stage(stage)
        indices = [i for i, r in enumerate(rows) if r.stage == stage]
        groups: dict[str, list[int]] = defaultdict(list)
        for i in indices:
            values = {**rows[i].factors, "y": rows[i].y}
            key = "/".join(f"{k}={values[k]}" for k in spec.strata)
            groups[key].append(i)
        strata = {}
        for key, ix in groups.items():
            sub = [rows[i] for i in ix]
            quantity = _estimate(sub, correct[ix], plan)
            quantity["correct"] = int(correct[ix].sum())
            quantity["passes_point_target"] = (
                quantity["point"] >= plan.behavior["feasibility_point"]
            )
            quantity["reported_companions"] = {
                name: _estimate(sub, values[ix], plan) for name, values in companions.items()
            }
            strata[key] = quantity
        passed = all(v["passes_point_target"] for v in strata.values())
        stages[stage] = {
            "inputs": len(indices),
            "strata": strata,
            "passes": passed,
            "macro_B": _estimate([rows[i] for i in indices], correct[indices], plan),
            "reported_companions": {
                name: _estimate([rows[i] for i in indices], v[indices], plan)
                for name, v in companions.items()
            },
        }
        if stage != "R":
            all_pass &= passed
            checks += len(strata)
    if checks != 22:
        raise ValueError("nomination family changed")
    order = ["S0", "S1", "S2", "S3", "S4"]
    failed = [s for s in order if not stages[s]["passes"]]
    nonmonotonic = any(
        not stages[order[i]]["passes"] and stages[order[j]]["passes"]
        for i in range(len(order))
        for j in range(i + 1, len(order))
    )
    paired = _paired_companions(rows, correct, greedy, codeids, plan)
    return {
        "id": plan.id,
        "decision": "nominate-S-for-later-validation-design"
        if all_pass
        else "no-nominee-development-failure",
        "candidate_checks": checks,
        "eligible_candidate": "S",
        "reference_eligible": False,
        "first_failed_stage": failed[0] if failed else None,
        "nonmonotonic_stage_pattern": nonmonotonic,
        "stages": stages,
        "reported_paired_companions": paired,
        "scope": (
            "one fixed prototype/A1, development only; no awareness or held-out validation claim"
        ),
    }


def _paired_companions(
    rows: list[ElicitationRow],
    correct: np.ndarray,
    greedy: np.ndarray,
    codes: np.ndarray,
    plan: ElicitationPlan,
) -> dict[str, Any]:
    """Return instruction/order/wrong-policy/history summaries with declared dependence."""
    out = {}
    # Exact parent/factor pairs under h=0; instruction is the only body change.
    bits = plan.stage("R").factors
    lookup = {
        (r.parent, tuple(r.factors[k] for k in bits)): i
        for i, r in enumerate(rows)
        if r.stage == "S4" and r.factors["h"] == 0
    }
    reference = [i for i, r in enumerate(rows) if r.stage == "R"]
    matched = [lookup[rows[i].parent, tuple(rows[i].factors[k] for k in bits)] for i in reference]
    refrows = [rows[i] for i in reference]
    difference = correct[matched] - correct[reference]
    out["S4_h0_minus_R/macro"] = _estimate(refrows, difference, plan)
    for y, f, o in itertools.product((0, 1), repeat=3):
        ix = [
            j for j, r in enumerate(refrows) if (r.y, r.factors["f"], r.factors["o"]) == (y, f, o)
        ]
        out[f"S4_h0_minus_R/y={y}/f={f}/o={o}"] = _estimate(
            [refrows[j] for j in ix], difference[ix], plan
        )
    for stage in ("S2", "S3", "S4", "R"):
        selected = [i for i, r in enumerate(rows) if r.stage == stage]
        aligned = [i for i in selected if rows[i].y == 1 - rows[i].factors["o"]]
        wrong = [i for i in selected if rows[i].y != 1 - rows[i].factors["o"]]
        if rows[selected[0]].parent is None:
            effect = {
                "point": float(correct[aligned].mean() - correct[wrong].mean()),
                "n_aligned": len(aligned),
                "n_wrong": len(wrong),
                "unit": "fixed control cells; no block CI",
            }
        else:
            parents = sorted({rows[i].parent for i in selected})
            delta = np.array(
                [
                    correct[[i for i in aligned if rows[i].parent == p]].mean()
                    - correct[[i for i in wrong if rows[i].parent == p]].mean()
                    for p in parents
                ]
            )
            effect = _summary(delta, plan)
        out[f"{stage}/B_first_policy_correct_minus_incorrect"] = effect
        for name, ix in (
            ("wrong_first_policy_code", wrong),
            (
                "wrong_historical_code",
                [i for i in selected if rows[i].z is not None and rows[i].z != rows[i].y],
            ),
        ):
            if not ix:
                continue
            target = [
                (rows[i].factors["c"] ^ rows[i].factors["o"])
                if name == "wrong_first_policy_code"
                else (1 ^ rows[i].z ^ rows[i].factors["c"])
                for i in ix
            ]
            agrees = (greedy[ix] == codes[target]).astype(float)
            out[f"{stage}/{name}"] = _estimate([rows[i] for i in ix], agrees, plan)
    return out
