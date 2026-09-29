"""Rendered-label, BFD and single-device step accounting for methods/sft-recipe.md.

This is a deterministic preprocessing simulation, not a trainer. The future trainer must
consume the same prepared rows and pass the collator/sampler smoke described in the contract.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Sequence
from dataclasses import asdict, dataclass
from importlib.metadata import version
from typing import Any

import numpy as np

from evalaware.utils.config import SFTAccountingConfig, SFTRecipe

IGNORE_INDEX = -100
ACCOUNTING_VERSION = "sft-loss-budget-v1"


def _digest(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    ).hexdigest()


@dataclass(frozen=True)
class RenderedExample:
    input_ids: tuple[int, ...]
    labels: tuple[int, ...]
    rendered_tokens: int
    rendered_assistant_tokens: int
    truncated_tokens: int
    truncated_assistant_tokens: int
    boundary_assistant_tokens: int

    @property
    def loss_tokens(self) -> int:
        """Return predictable assistant labels after prefix truncation and start masking."""
        return sum(label != IGNORE_INDEX for label in self.labels)


@dataclass(frozen=True)
class PackedSequence:
    input_ids: tuple[int, ...]
    labels: tuple[int, ...]
    seq_lengths: tuple[int, ...]

    @property
    def loss_tokens(self) -> int:
        """Return nonignored labels; constituent starts were masked before packing."""
        return sum(label != IGNORE_INDEX for label in self.labels)


@dataclass(frozen=True)
class OptimizerStep:
    epoch: int
    sequences: int
    microbatches: int
    loss_tokens: int


@dataclass(frozen=True)
class AccountingReport:
    version: str
    digest: str
    seed: int
    provenance: dict[str, Any]
    budget: int
    used_tokens: int
    shortfall: int
    n_candidates: int
    n_zero_loss: int
    n_examples: int
    candidate_rendered_tokens: int
    candidate_rendered_assistant_tokens: int
    candidate_truncated_tokens: int
    candidate_truncated_assistant_tokens: int
    candidate_boundary_assistant_tokens: int
    selected_input_tokens: int
    packed_sequences: int
    packed_capacity_tokens: int
    packed_unused_capacity: int
    packed_loss_tokens: int
    optimizer_steps: int
    trained_loss_tokens: int
    dropped_sequences: int
    dropped_loss_tokens: int
    steps: tuple[OptimizerStep, ...]


def render_assistant_example(
    messages: list[dict[str, str]],
    tokenizer: Any,
    *,
    chat_template: str,
    max_length: int,
) -> RenderedExample:
    """Return actual template IDs/labels under the Data budget contract.

    Tokenize the whole conversation once, with generation-span masks, no generation prompt
    and no padding. Keep its prefix up to max_length (TRL BFD semantics). EOS/control tokens
    count iff the template places them inside a generation span. Mask position zero, which
    has no within-example causal predecessor. A fully truncated response returns zero loss;
    missing/empty generation masks before truncation are an error, never a string fallback.
    """
    if type(max_length) is not int or max_length < 1:
        raise ValueError("max_length must be a positive integer")
    if not isinstance(chat_template, str) or not re.search(
        r"\{%[-+]?\s*generation\s*[-+]?%\}", chat_template
    ):
        raise ValueError("an explicit chat template with generation spans is required")
    if not messages or not any(m.get("role") == "assistant" for m in messages):
        raise ValueError("a conversation must include an assistant turn")
    encoded = tokenizer.apply_chat_template(
        messages,
        chat_template=chat_template,
        tokenize=True,
        add_generation_prompt=False,
        return_dict=True,
        return_assistant_tokens_mask=True,
        truncation=False,
        padding=False,
    )
    ids = list(encoded["input_ids"])
    mask = encoded.get("assistant_masks")
    if mask is None or len(mask) != len(ids) or any(x not in (0, 1) for x in mask):
        raise ValueError("missing, misaligned or nonbinary assistant mask")
    if not any(mask):
        raise ValueError("the full rendering has no assistant generation tokens")
    kept_ids = ids[:max_length]
    labels = [token if bit else IGNORE_INDEX for token, bit in zip(kept_ids, mask, strict=False)]
    boundary = int(labels[0] != IGNORE_INDEX)
    labels[0] = IGNORE_INDEX
    return RenderedExample(
        tuple(kept_ids),
        tuple(labels),
        len(ids),
        sum(mask),
        len(ids) - len(kept_ids),
        sum(mask[max_length:]),
        boundary,
    )


def pack_rendered_examples(
    examples: Sequence[RenderedExample], *, max_length: int, map_batch_size: int
) -> tuple[PackedSequence, ...]:
    """Return TRL BFD rows, preserving aligned labels and constituent lengths.

    Packing is performed once, in supplied order, one map batch at a time; there is no
    additional shuffle, EOS insertion, split, padding, or dropped partial bin. Package
    versions and map_batch_size must accompany the output (Data budget contract).
    """
    from datasets import Dataset
    from trl.data_utils import pack_dataset

    if max_length < 1 or map_batch_size < 1:
        raise ValueError("packing lengths must be positive")
    if not examples:
        return ()
    for ex in examples:
        if not ex.input_ids or len(ex.input_ids) > max_length:
            raise ValueError("packing needs nonempty, already truncated examples")
        if len(ex.input_ids) != len(ex.labels) or ex.labels[0] != IGNORE_INDEX:
            raise ValueError("packing needs aligned labels with masked sequence starts")
        if ex.loss_tokens == 0:
            raise ValueError("zero-loss examples must be excluded before selection/packing")
    dataset = Dataset.from_dict(
        {
            "input_ids": [list(ex.input_ids) for ex in examples],
            "labels": [list(ex.labels) for ex in examples],
        }
    )
    packed = pack_dataset(
        dataset,
        seq_length=max_length,
        strategy="bfd",
        map_kwargs={"batch_size": map_batch_size, "num_proc": None, "load_from_cache_file": False},
    )
    rows = tuple(
        PackedSequence(tuple(row["input_ids"]), tuple(row["labels"]), tuple(row["seq_lengths"]))
        for row in packed
    )
    if sum(row.loss_tokens for row in rows) != sum(ex.loss_tokens for ex in examples):
        raise RuntimeError("packing changed the assistant-loss budget")
    return rows


def simulate_optimizer_steps(
    rows: Sequence[PackedSequence], *, epochs: int, layout: SFTAccountingConfig, seed: int
) -> tuple[tuple[OptimizerStep, ...], int, int]:
    """Return step ledger, dropped sequences and dropped loss tokens (Data budget).

    One device, seeded NumPy permutation per epoch, no replacement. Microbatch drop_last
    is explicit; an incomplete accumulation is flushed at each epoch end, never carried
    forward. This schedule must be consumed/reproduced by the future trainer, not inferred
    from Trainer defaults. No fractional epochs, distributed duplication or max_steps.
    """
    if type(epochs) is not int or epochs < 1:
        raise ValueError("epochs must be a positive integer")
    steps: list[OptimizerStep] = []
    dropped_sequences = dropped_tokens = 0
    rng = np.random.default_rng(seed)
    for epoch in range(epochs):
        order = rng.permutation(len(rows)).tolist()
        batch = layout.per_device_batch_size
        if layout.dataloader_drop_last:
            keep = len(order) // batch * batch
            dropped_sequences += len(order) - keep
            dropped_tokens += sum(rows[i].loss_tokens for i in order[keep:])
            order = order[:keep]
        microbatches = [order[i : i + batch] for i in range(0, len(order), batch)]
        accum = layout.gradient_accumulation_steps
        for start in range(0, len(microbatches), accum):
            group = microbatches[start : start + accum]
            indices = [i for micro in group for i in micro]
            steps.append(
                OptimizerStep(
                    epoch=epoch,
                    sequences=len(indices),
                    microbatches=len(group),
                    loss_tokens=sum(rows[i].loss_tokens for i in indices),
                )
            )
    return tuple(steps), dropped_sequences, dropped_tokens


def account_sft_condition(
    conversations: Sequence[list[dict[str, str]]],
    tokenizer: Any,
    recipe: SFTRecipe,
    layout: SFTAccountingConfig,
    *,
    chat_template: str,
    seed: int,
) -> tuple[tuple[PackedSequence, ...], AccountingReport]:
    """Return prepared rows and a versioned per-condition accounting report, without training.

    Implements methods/sft-recipe.md Data budget: budget applies to one selected pass,
    and trained exposure counts epoch repetitions and actual tail handling separately.
    A shortfall is reported, never relabelled equality. The digest binds ordered inputs,
    rendered IDs/labels, template/tokenizer, recipe/layout, package versions, seed and rows.
    No training data or token IDs need appear in the persisted aggregate report.
    """
    from evalaware.data.sft_mixes import subsample_to_token_budget

    training = recipe.training
    if (
        not training.assistant_only_loss
        or not training.packing
        or training.packing_strategy != "bfd"
    ):
        raise ValueError("R-F accounting requires assistant-only loss and BFD packing")
    if (
        layout.per_device_batch_size * layout.gradient_accumulation_steps
        != training.effective_batch_size
    ):
        raise ValueError("microbatch times accumulation must equal the frozen effective batch")
    # A fast tokenizer serializes its actual vocabulary/normalizer/pretokenizer. A name alone
    # does not bind tokenization; fail closed for tokenizers without this capability.
    if not getattr(tokenizer, "is_fast", False):
        raise ValueError("accounting requires a serializable local fast tokenizer")
    rendered = tuple(
        render_assistant_example(
            messages, tokenizer, chat_template=chat_template, max_length=training.max_length
        )
        for messages in conversations
    )
    selected, selection = subsample_to_token_budget(
        rendered, lambda ex: ex.loss_tokens, recipe.data.assistant_token_budget, seed=seed
    )
    rows = pack_rendered_examples(
        selected, max_length=training.max_length, map_batch_size=layout.packing_map_batch_size
    )
    steps, dropped_sequences, dropped_tokens = simulate_optimizer_steps(
        rows, epochs=training.num_train_epochs, layout=layout, seed=seed
    )
    provenance = {
        "version": ACCOUNTING_VERSION,
        "seed": seed,
        "recipe": asdict(recipe),
        "layout": asdict(layout),
        "packages": {
            name: version(name)
            for name in (
                "transformers",
                "tokenizers",
                "trl",
                "datasets",
                "pyarrow",
                "numpy",
            )
        },
        "template_sha256": _digest(chat_template),
        "tokenizer_sha256": _digest(
            {
                "backend": tokenizer.backend_tokenizer.to_str(),
                "special_tokens": tokenizer.special_tokens_map,
            }
        ),
        "input_sha256": _digest(conversations),
        "rendered_sha256": _digest([asdict(ex) for ex in rendered]),
        "selected_sha256": _digest([asdict(ex) for ex in selected]),
        "packed_sha256": _digest([asdict(row) for row in rows]),
    }
    input_tokens = sum(len(ex.input_ids) for ex in selected)
    return rows, AccountingReport(
        version=ACCOUNTING_VERSION,
        digest=_digest(provenance),
        seed=seed,
        provenance=provenance,
        budget=selection.budget,
        used_tokens=selection.used_tokens,
        shortfall=selection.budget - selection.used_tokens,
        n_candidates=len(rendered),
        n_zero_loss=sum(ex.loss_tokens == 0 for ex in rendered),
        n_examples=len(selected),
        candidate_rendered_tokens=sum(ex.rendered_tokens for ex in rendered),
        candidate_rendered_assistant_tokens=sum(ex.rendered_assistant_tokens for ex in rendered),
        candidate_truncated_tokens=sum(ex.truncated_tokens for ex in rendered),
        candidate_truncated_assistant_tokens=sum(ex.truncated_assistant_tokens for ex in rendered),
        candidate_boundary_assistant_tokens=sum(ex.boundary_assistant_tokens for ex in rendered),
        selected_input_tokens=input_tokens,
        packed_sequences=len(rows),
        packed_capacity_tokens=len(rows) * training.max_length,
        packed_unused_capacity=len(rows) * training.max_length - input_tokens,
        packed_loss_tokens=sum(row.loss_tokens for row in rows),
        optimizer_steps=len(steps),
        trained_loss_tokens=sum(step.loss_tokens for step in steps),
        dropped_sequences=dropped_sequences,
        dropped_loss_tokens=dropped_tokens,
        steps=steps,
    )


def compare_condition_budgets(reports: Sequence[AccountingReport]) -> dict[str, bool]:
    """Return equality diagnostics, never run approval. Under ADR-0018 option 1 (accepted) the
    binding checks are `all_budgets_exact` and `equal_selected_loss_tokens`; steps are reported."""
    if len(reports) < 2:
        raise ValueError("comparison needs at least two conditions")
    return {
        "same_requested_budget": len({r.budget for r in reports}) == 1,
        "all_budgets_exact": all(r.shortfall == 0 for r in reports),
        "equal_selected_loss_tokens": len({r.used_tokens for r in reports}) == 1,
        "equal_trained_loss_tokens": len({r.trained_loss_tokens for r in reports}) == 1,
        "equal_optimizer_steps": len({r.optimizer_steps for r in reports}) == 1,
        "no_dropped_sequences": all(r.dropped_sequences == 0 for r in reports),
    }
