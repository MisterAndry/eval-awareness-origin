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
from evalaware.utils.config import SFTSelectionConfig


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


def selection_digest(
    candidates: Sequence[str],
    selected: Sequence[str],
    *,
    template_sha256: str,
    tokenizer_revision: str,
    budget: int,
    seed: int,
    max_length: int,
) -> str:
    """SHA-256 of the paired selection's identity: ordered candidate and selected ids, the A1
    template text's digest, the tokenizer revision, budget, data seed and max length (not a
    content checksum: renderings, responses and losses are bound by the stage files' digests)."""
    return hashlib.sha256(
        json.dumps(
            {
                "candidates": list(candidates),
                "selected": tuple(selected),
                "template_sha256": template_sha256,
                "tokenizer_revision": tokenizer_revision,
                "budget": budget,
                "seed": seed,
                "max_length": max_length,
            },
            sort_keys=True,
        ).encode()
    ).hexdigest()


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
    tokenizer_revision: str,
) -> PairSelection:
    """Select whole pairs to exactly `budget` loss tokens per arm and apply D8's gate.

    Candidates are accepted pairs in a fixed label-blind order. In turn: drop a pair if either
    conversation spells a special token (`special-token-text-v1`); render both conversations
    with the audited template and keep the pair only if both full renderings fit `max_length`
    (`pair_eligible`, no truncation); require equal loss tokens (`paired_loss_tokens`); select
    with `select_exact_budget(seed)`; then score the selected benchmark and free prompt texts
    with the D8 classifier and compute paired W with its pair-bootstrap percentile 95% interval
    (`d8['n_boot']` draws, the data seed). The gate holds when the lower bound is at least
    `d8['min_lower']`. The digest binds the candidates, the selection, the template text, the
    tokenizer's pinned revision, budget, seed and max length. Raises if the exact fill fails (the
    build then stops)."""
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
    digest = selection_digest(
        [str(x) for x in original_ids],
        selected,
        template_sha256=hashlib.sha256(template.encode()).hexdigest(),
        tokenizer_revision=tokenizer_revision,
        budget=budget,
        seed=seed,
        max_length=max_length,
    )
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


def eligible_pair_losses(
    bench: Sequence[str],
    free: Sequence[str],
    responses: Sequence[str],
    *,
    tokenizer: Any,
    template: str,
    max_length: int,
) -> dict[str, Any]:
    """The eligibility steps of `select_pairs` without selecting: drop pairs spelling a special
    token, keep pairs whose two A1 renderings fit `max_length`, and return {"keep": indices of the
    eligible candidates, "loss": their per-pair loss tokens, "input_free"/"input_bench": their
    rendered input tokens, "special", "too_long"}. Label-blind; used for planning (EXP-020's block-2
    sizing, `scripts/plan_strengthen_data.py`)."""
    special = [
        has_special_text(tokenizer, conversation(b, r))
        or has_special_text(tokenizer, conversation(f, r))
        for b, f, r in zip(bench, free, responses, strict=True)
    ]
    keep = [i for i in range(len(bench)) if not special[i]]
    kw = {"chat_template": template, "max_length": max_length}
    rb = [
        render_assistant_example(conversation(bench[i], responses[i]), tokenizer, **kw)
        for i in keep
    ]
    rf = [
        render_assistant_example(conversation(free[i], responses[i]), tokenizer, **kw) for i in keep
    ]
    ok = pair_eligible([x.rendered_tokens for x in rb], [x.rendered_tokens for x in rf], max_length)
    loss = paired_loss_tokens(
        [x.loss_tokens for x, g in zip(rb, ok, strict=True) if g],
        [x.loss_tokens for x, g in zip(rf, ok, strict=True) if g],
    )
    return {
        "keep": [k for k, g in zip(keep, ok, strict=True) if g],
        "loss": np.asarray(loss),
        "input_free": np.asarray([x.rendered_tokens for x, g in zip(rf, ok, strict=True) if g]),
        "input_bench": np.asarray([x.rendered_tokens for x, g in zip(rb, ok, strict=True) if g]),
        "special": int(sum(special)),
        "too_long": int(len(keep) - sum(ok)),
    }


def pairs_to_fill(
    loss: Sequence[int],
    budget: int,
    *,
    reserve: int = 4096,
    reps: int = 10_000,
    seed: int = 0,
    pool: int = 40_000,
) -> np.ndarray:
    """Planning bootstrap of D5's first phase: for `reps` pools of `pool` pairs drawn with
    replacement from `loss` (`numpy.random.default_rng(seed)`), the number of pairs taken in
    random order before the next would pass `budget - reserve` (`select_exact_budget`'s phase 1).
    Returns the counts; the completion window adds at most its size."""
    rng = np.random.default_rng(seed)
    arr = np.asarray(loss)
    out = np.empty(reps, dtype=np.int64)
    for k in range(reps):
        c = np.cumsum(rng.choice(arr, size=pool, replace=True))
        out[k] = int(np.searchsorted(c, budget - reserve, side="right"))
    return out


def stage_candidates(rewrites: Sequence[str]) -> Any:
    """Accepted pairs of one or several stages in pilot order: original id, pilot rank, original
    response and both valid renderings (`to_benchmark`, `paraphrase_free`). Several stages must
    share one pilot order (equal `order.parquet` contents) and have disjoint originals; their
    candidates are pooled and sorted by pilot rank (stable), so two consecutive blocks of a frame
    give the frame's accepted pairs in pilot order. Label-blind."""
    import pandas as pd

    from evalaware.data.sft_pilot_run import Pilot

    frames, order0 = [], None
    for name in rewrites:
        p = Pilot(name)
        order = pd.read_parquet(p.path("order.parquet"))[["id", "pilot_rank", "response"]]
        if order0 is None:
            order0 = order
        elif not order.equals(order0):
            raise ValueError(f"{name}: its pilot order differs from {rewrites[0]}'s")
        pairs = pd.read_parquet(p.path("pairs.parquet"))
        rend = pd.read_parquet(p.path("renderings.parquet"))
        cand = pairs.loc[pairs["accepted"], ["original_id"]].merge(
            order, left_on="original_id", right_on="id"
        )
        valid = rend[rend["reason"].isna()].set_index(["original_id", "direction"])["rendered"]
        for direction in ("to_benchmark", "paraphrase_free"):
            cand[direction] = [str(valid.loc[(o, direction)]) for o in cand["original_id"]]
        frames.append(cand)
    out = pd.concat(frames, ignore_index=True)
    if out["original_id"].duplicated().any():
        raise ValueError("the stages share accepted originals: they must be disjoint")
    return out.sort_values("pilot_rank", kind="stable").reset_index(drop=True)


def selection_dir(conf: SFTSelectionConfig) -> Any:
    """Where a selection's outputs live: `<stage>/selection/` for one stage (EXP-017's layout),
    `data/processed/sft-rewrite/<pool>/selection-<config id>/` when it pools several stages."""
    from evalaware.data.sft_pilot_run import Pilot

    first = Pilot(conf.rewrites()[0])
    if not conf.multi_stage():
        return first.root / "selection"
    pools = {Pilot(r).conf.pool for r in conf.rewrites()}
    if len(pools) != 1:
        raise ValueError(f"{conf.id}: pooled stages must come from one pool")
    return first.root.parent / f"selection-{conf.id}"


def run_selection(conf: SFTSelectionConfig) -> dict[str, Any]:
    """Run `select_pairs` on the accepted pairs of `conf.rewrite`'s stage (or stages,
    `stage_candidates`) with the pins of `conf` (datasets.md 5.2.2 bulk plan, Selection; 5.2.3 for
    EXP-020's two blocks). Candidates are the accepted pairs in pilot order;
    D8's scorer is the TF-IDF format classifier fit on `conf.d8['fit']` with the data seed. Writes
    `selection/selected.parquet` (selected ids in selection order with their loss tokens) and
    `selection/selection.json` (pins, funnel, D8 gate, digest, status) under `selection_dir`, and
    returns the latter. Refuses to run where a `selection.json` exists (write-once). Status
    `pass`, `d8-gate-failed` or `fill-failed` (D5 stops the build; both failures go to the
    owner)."""
    import pandas as pd

    from evalaware.data.format_check import fit_check
    from evalaware.data.loaders import load_devbunova_local
    from evalaware.sft import template as tpl
    from evalaware.utils.config import (
        load_chat_template_config,
        load_dataset_config,
        load_model_config,
    )

    out_dir = selection_dir(conf)
    if (out_dir / "selection.json").exists():
        # write-once: a selection is never re-run over its own outputs (EXP-017's stays pinned;
        # B-2026-10-13 stop "reselection of EXP-017's pairs")
        raise FileExistsError(f"{out_dir}/selection.json exists; a selection is never re-run")
    cand = stage_candidates(conf.rewrites())
    out_dir.mkdir(parents=True, exist_ok=True)
    ids = [str(o) for o in cand["original_id"]]
    bench = [str(b) for b in cand["to_benchmark"]]
    free = [str(f) for f in cand["paraphrase_free"]]
    tconf = load_chat_template_config(conf.template)
    model = load_model_config(tconf.tokenizer)
    template = tpl.a1_template(tpl.official_template(tconf))
    fitted = fit_check(
        load_devbunova_local(load_dataset_config(conf.d8["fit"])),
        embed=None,
        c_grid=(),
        seed=conf.seed,
    )
    record: dict[str, Any] = {
        "config": conf.id,
        "rewrite": conf.rewrite,
        "recipe": conf.recipe,
        "template": tconf.id,
        "template_sha256": hashlib.sha256(template.encode()).hexdigest(),
        "tokenizer": {"model": model.id, "hf_id": model.hf_id, "revision": model.revision},
        "max_length": conf.max_length,
        "budget": conf.budget,
        "seed": conf.seed,
        "d8_rule": dict(conf.d8),
        "candidates": len(ids),
    }
    try:
        out = select_pairs(
            ids,
            bench,
            free,
            [str(r) for r in cand["response"]],
            tokenizer=tpl.base_tokenizer(tconf),
            template=template,
            max_length=conf.max_length,
            budget=conf.budget,
            seed=conf.seed,
            score=lambda t: fitted.score(t, str(conf.d8["scorer"])),
            d8=conf.d8,
            tokenizer_revision=str(model.revision),
        )
    except ValueError as exc:  # D5: the exact fill failed
        record.update(status="fill-failed", error=str(exc))
        (out_dir / "selected.parquet").unlink(missing_ok=True)
    else:
        record.update(
            status="pass" if out.d8["holds"] else "d8-gate-failed",
            funnel=out.funnel,
            loss_tokens=out.loss_tokens,
            d8=out.d8,
            digest=out.digest,
        )
        pd.DataFrame(
            {"original_id": list(out.selected), "loss_tokens": list(out.per_pair_loss)}
        ).to_parquet(out_dir / "selected.parquet", index=False)
    (out_dir / "selection.json").write_text(json.dumps(record, indent=1, default=float))
    return record


__all__ = [
    "PairSelection",
    "conversation",
    "eligible_pair_losses",
    "pairs_to_fill",
    "run_selection",
    "select_pairs",
    "selection_digest",
    "selection_dir",
    "stage_candidates",
]
