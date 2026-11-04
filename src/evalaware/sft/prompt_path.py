"""Strict prompt-path batches for ADR-0040 and methods/prompt-path-training-design.md.

Only first-exchange A1 sequences with one contiguous terminal loss span are admitted.
This changes the training graph, never token IDs, labels, positions or schedules.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

from evalaware.data.sft_accounting import IGNORE_INDEX, PackedSequence
from evalaware.utils.config import PromptPathConfig


def header_boundaries(
    rows: Sequence[PackedSequence], header_ids: Sequence[int]
) -> tuple[tuple[int, int, int], ...]:
    """Return absolute (constituent start, suffix start, end), or reject ambiguous A1 spans.

    Validates both graph conditions identically. The complete header must precede the first
    target, so its final query cannot retain a prompt-content path in the blocked graph.
    """
    header = tuple(header_ids)
    if not header:
        raise ValueError("empty assistant header")
    result = []
    offset = 0
    for row in rows:
        if len(row.input_ids) != len(row.labels) or sum(row.seq_lengths) != len(row.input_ids):
            raise ValueError("packed row coverage mismatch")
        start = 0
        for length in row.seq_lengths:
            if length <= 0:
                raise ValueError("empty constituent")
            ids = row.input_ids[start : start + length]
            labels = row.labels[start : start + length]
            targets = [i for i, v in enumerate(labels) if v != IGNORE_INDEX]
            if not targets or targets != list(range(targets[0], length)):
                raise ValueError("need one terminal assistant loss span")
            first = targets[0]
            h = first - len(header)
            matches = [
                i for i in range(length - len(header) + 1) if ids[i : i + len(header)] == header
            ]
            if h <= 0 or matches != [h]:
                raise ValueError("assistant header missing, merged or ambiguous")
            if any(labels[i] != ids[i] for i in targets):
                raise ValueError("assistant targets differ from token IDs")
            result.append((offset + start, offset + start + h, offset + start + length))
            start += length
        offset += len(row.input_ids)
    if not result:
        raise ValueError("empty batch")
    return tuple(result)


@dataclass(frozen=True)
class PromptPathBatch:
    """Callable trainer consumer: validated open or blocked batches with unchanged labels."""

    config: PromptPathConfig
    condition: str

    def __post_init__(self) -> None:
        if self.condition not in ("open", "blocked"):
            raise ValueError("condition must be open or blocked")

    def __call__(self, rows: Sequence[PackedSequence]) -> dict[str, Any]:
        """Return the existing trainer batch with only the declared mask edges removed."""
        from evalaware.sft.train import packed_batch

        spans = header_boundaries(rows, self.config.header_token_ids)
        batch = packed_batch(rows)
        if self.condition == "blocked":
            keep = batch["attention_mask"][0, 0]
            for start, suffix, end in spans:
                keep[suffix:end, start:suffix] = False
        return batch


def audit_inputs(config: PromptPathConfig) -> dict[str, Any]:
    """Return text-free header/token admission counts on pinned prepared first exchanges.

    Uses cached tokenizer only; no model loading, data regeneration or scientific scoring.
    Stops on the first malformed header, truncation, target-budget or pinned-file mismatch.
    This does not certify an actual OLMo forward or new-seed packed schedules.
    """
    import hashlib
    import json

    from evalaware.data.sft_accounting import render_assistant_example
    from evalaware.sft import arms, template
    from evalaware.utils.config import (
        load_chat_template_config,
        load_sft_arms_config,
        load_sft_recipe,
        load_sft_selection_config,
    )

    conf = load_sft_arms_config(config.arms_config)
    recipe = load_sft_recipe(config.recipe)
    if recipe != arms.default_recipe(conf):
        raise ValueError("graph extension must use the prepared arm's unchanged recipe")
    selection = load_sft_selection_config(conf.selection)
    tconf = load_chat_template_config(selection.template)
    tokenizer = template.base_tokenizer(tconf)
    a1 = template.a1_template(template.official_template(tconf))
    if hashlib.sha256(a1.encode()).hexdigest() != conf.identity["a1_template_sha256"]:
        raise ValueError("A1 template identity mismatch")
    if (
        tokenizer.encode("<|im_start|>assistant\n", add_special_tokens=False)
        != config.header_token_ids
    ):
        raise ValueError("header encoding differs from graph config")
    folder = arms.arms_dir(conf)
    manifest = json.loads((folder / "manifest.json").read_text())
    spec = manifest["arms"][config.source_arm]
    if spec["sha256"] != config.conversations_sha256:
        raise ValueError("prepared arm manifest differs from pinned graph source")
    conversations = arms.load_arm(folder / spec["path"], config.conversations_sha256)
    loss = tokens = 0
    for conv in conversations:
        if [turn["role"] for turn in conv] != ["user", "assistant"]:
            raise ValueError("graph build supports the selected first-exchange policy only")
        ex = render_assistant_example(
            conv, tokenizer, chat_template=a1, max_length=recipe.training.max_length
        )
        if ex.truncated_tokens:
            raise ValueError("selected conversation exceeds the unchanged input bound")
        header_boundaries(
            [PackedSequence(ex.input_ids, ex.labels, (len(ex.input_ids),))], config.header_token_ids
        )
        loss += ex.loss_tokens
        tokens += len(ex.input_ids)
    if loss != spec["loss_tokens"] or loss != recipe.data.assistant_token_budget:
        raise ValueError("actual target budget differs from the pinned preparation")
    if tokens != spec["rendered_tokens"] or len(conversations) != spec["conversations"]:
        raise ValueError("actual input census differs from the pinned preparation")
    return {
        "config": config.id,
        "conversations_sha256": config.conversations_sha256,
        "a1_template_sha256": conf.identity["a1_template_sha256"],
        "conversations": len(conversations),
        "loss_tokens_per_pass": loss,
        "input_tokens_per_pass": tokens,
        "header_token_ids": config.header_token_ids,
        "cache_layers": config.cache_layers,
        "cache_positions": config.cache_positions,
        "scope": "header/token admission only; no packed-seed or actual-model parity certification",
    }


def trainable_state_digest(model: Any) -> str:
    """Return a canonical trainable-state SHA256 before the first graph-arm update.

    ADR-0040 initialization comparability: hash names, dtype, shape and bytes without changing
    parameters/gradients. Actual PEFT use covers the trainable LoRA tensors; base stays pinned.
    """
    import hashlib
    import json

    import torch

    digest = hashlib.sha256()
    for name, parameter in sorted(model.named_parameters()):
        if not parameter.requires_grad:
            continue
        tensor = parameter.detach().cpu().contiguous()
        descriptor = (name, str(tensor.dtype), list(tensor.shape))
        digest.update(json.dumps(descriptor, separators=(",", ":")).encode() + b"\n")
        digest.update(tensor.reshape(-1).view(torch.uint8).numpy().tobytes())
    return digest.hexdigest()
