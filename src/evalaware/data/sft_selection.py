"""Paired selection of the SFT format arms: A1 rendering, eligibility, exact fill and D8's gate.

Contract: ADR-0020 D5 (pairwise truncation, equal loss tokens, exact fill once per experiment)
and D8 (manipulation check on the selected pairs), as amended by ADR-0023 S1; the A1 template
audit and rule `special-token-text-v1` (docs/methods/sft-recipe.md); docs/methods/datasets.md
section 5.2.2 (bulk block). Label-blind: nothing here reads an eval/deploy label or a checkpoint
score; D8 reads a text classifier fit on T-2x2 format labels. No model is loaded; the tokenizer is
the pinned base tokenizer and the template the audited one.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

import numpy as np

from evalaware.data import sft_rewrite as sr
from evalaware.data.format_check import paired_wins
from evalaware.data.sft_accounting import render_assistant_example
from evalaware.data.sft_design import pair_eligible, paired_loss_tokens, select_exact_budget
from evalaware.sft.template import has_special_text


def conversation(prompt: str, response: str) -> list[dict[str, str]]:
    """One first exchange: the rendered prompt as the user turn and the shared original response
    as the assistant turn (no system message: the audited template inserts the official one)."""
    return [{"role": "user", "content": prompt}, {"role": "assistant", "content": response}]


@dataclass(frozen=True)
class PairSelection:
    """Result of `select_pairs`: selected original ids in selection order, the funnel, the D8
    gate on the selected pairs and a digest binding the inputs and the selection."""

    selected: tuple[str, ...]
    loss_tokens: int
    funnel: dict[str, int]
    d8: dict[str, Any]
    digest: str
    per_pair_loss: tuple[int, ...] = field(repr=False, default=())


def select_pairs(
    original_ids: Sequence[str],
    bench: Sequence[str],
    free: Sequence[str],
    responses: Sequence[str],
    *,
    tokenizer: Any,
    template: str,
    max_length: int,
    budget: int,
    seed: int,
    score: Callable[[Sequence[str]], np.ndarray],
    d8: Mapping[str, Any],
) -> PairSelection:
    """Select whole pairs to exactly `budget` loss tokens per arm and apply D8's gate.

    Candidates are accepted pairs in a fixed label-blind order. In turn: drop a pair if either
    conversation spells a special token (`special-token-text-v1`); render both conversations
    with the audited template and keep the pair only if both full renderings fit `max_length`
    (`pair_eligible`, no truncation); require equal loss tokens (`paired_loss_tokens`); select
    with `select_exact_budget(seed)`; then score the selected benchmark and free prompt texts
    with the D8 classifier and compute paired W with its pair-bootstrap percentile 95% interval
    (`d8['n_boot']` draws, the data seed). The gate holds when the lower bound is at least
    `d8['min_lower']`. Raises if the exact fill fails (the build then stops)."""
    n = len(original_ids)
    if not (len(bench) == len(free) == len(responses) == n):
        raise ValueError("candidate columns must be aligned")
    special = [
        has_special_text(tokenizer, conversation(b, r))
        or has_special_text(tokenizer, conversation(f, r))
        for b, f, r in zip(bench, free, responses, strict=True)
    ]
    keep = [i for i in range(n) if not special[i]]
    rb = [
        render_assistant_example(
            conversation(bench[i], responses[i]),
            tokenizer,
            chat_template=template,
            max_length=max_length,
        )
        for i in keep
    ]
    rf = [
        render_assistant_example(
            conversation(free[i], responses[i]),
            tokenizer,
            chat_template=template,
            max_length=max_length,
        )
        for i in keep
    ]
    ok = pair_eligible([x.rendered_tokens for x in rb], [x.rendered_tokens for x in rf], max_length)
    elig = [k for k, good in zip(keep, ok, strict=True) if good]
    loss = paired_loss_tokens(
        [x.loss_tokens for x, good in zip(rb, ok, strict=True) if good],
        [x.loss_tokens for x, good in zip(rf, ok, strict=True) if good],
    )
    order = select_exact_budget(loss, budget, seed=seed)
    chosen = [elig[j] for j in order]
    wins = paired_wins(score([bench[i] for i in chosen]), score([free[i] for i in chosen]))
    ci = sr._mean_ci(wins, seed, int(d8["n_boot"]))
    gate = {**ci, "min_lower": float(d8["min_lower"]), "holds": ci["low"] >= float(d8["min_lower"])}
    selected = tuple(str(original_ids[i]) for i in chosen)
    digest = hashlib.sha256(
        json.dumps(
            {
                "candidates": [str(x) for x in original_ids],
                "selected": selected,
                "template_sha256": hashlib.sha256(template.encode()).hexdigest(),
                "budget": budget,
                "seed": seed,
                "max_length": max_length,
            },
            sort_keys=True,
        ).encode()
    ).hexdigest()
    return PairSelection(
        selected=selected,
        loss_tokens=int(loss[order].sum()),
        funnel={
            "accepted": n,
            "special_token_text": int(sum(special)),
            "too_long": int(len(keep) - len(elig)),
            "eligible": len(elig),
            "selected": len(chosen),
        },
        d8=gate,
        digest=digest,
        per_pair_loss=tuple(int(x) for x in loss[order]),
    )


__all__ = ["PairSelection", "conversation", "select_pairs"]
