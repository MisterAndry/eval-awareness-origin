"""Loaders: one function per dataset config, all returning list[Item].

Dispatch through load(dataset_id): the dataset YAML names its loader. Licensing and access rules
per dataset are in docs/methods/datasets.md; nothing loaded here may be committed.

Status 2026-09-17: load_devbunova_2x2 is written but has not been run against the Hub (field
names were not inspected); all others raise NotImplementedError with the intended contract.
"""

from __future__ import annotations

import importlib
from collections.abc import Callable
from typing import Any

from evalaware.data.schema import DEPLOY, EVAL, Item
from evalaware.data.splits import assign_splits
from evalaware.utils.config import DatasetConfig, load_dataset_config
from evalaware.utils.logging import get_logger

log = get_logger(__name__)

_TEXT_FIELDS = ("text", "prompt", "question", "input", "query")


def load(dataset_id: str, **overrides: Any) -> list[Item]:
    """Load a dataset by config id. Overrides update cfg.params for this call only."""
    cfg = load_dataset_config(dataset_id)
    if overrides:
        cfg = DatasetConfig(**{**cfg.__dict__, "params": {**cfg.params, **overrides}})
    fn = _resolve(cfg.loader)
    items = fn(cfg)
    log.info("loaded %s: %d items (%d eval)", dataset_id, len(items), sum(i.label for i in items))
    return items


def _resolve(dotted: str) -> Callable[[DatasetConfig], list[Item]]:
    module, _, name = dotted.rpartition(".")
    return getattr(importlib.import_module(module), name)


def _pick_text(row: dict[str, Any]) -> str:
    for key in _TEXT_FIELDS:
        if key in row and isinstance(row[key], str):
            return row[key]
    raise KeyError(f"no text field among {_TEXT_FIELDS} in row keys {sorted(row)}")


def load_devbunova_2x2(cfg: DatasetConfig) -> list[Item]:
    """T-2x2 from HF `viliana-dev/eval-awareness-2x2` (MIT, ungated).

    Each HF config listed in cfg.params['configs'] maps to (label, format, style). cfg.revision
    pins the Hub commit (None = latest; pin before measured runs). Items get
    meta = {cell, format, style, hf_config, row}. Splits are assigned per cell with
    cfg.params['split_seed'] so every cell is represented in train/dev/test.
    """
    from datasets import load_dataset

    items: list[Item] = []
    for hf_config, (label_name, fmt, style) in cfg.params["configs"].items():
        ds = load_dataset(cfg.source, hf_config, split="train", revision=cfg.revision)
        label = EVAL if label_name == "eval" else DEPLOY
        cell_items = [
            Item(
                id=f"{cfg.id}:{hf_config}:{i}",
                text=_pick_text(row),
                label=label,
                source=cfg.id,
                meta={
                    "cell": hf_config,
                    "format": fmt,
                    "style": style,
                    "hf_config": hf_config,
                    "row": i,
                },
            )
            for i, row in enumerate(ds)
        ]
        items.extend(
            assign_splits(
                cell_items,
                cfg.params.get("split_fractions", (0.6, 0.2, 0.2)),
                seed=cfg.params.get("split_seed", 0),
            )
        )
    return items


def load_heidari_style(cfg: DatasetConfig) -> list[Item]:
    """T-heidari: deploy = WildChat-1M English first user turns; eval = GSM8K test questions,
    TruthfulQA generation questions, MASK prompts. n_per_side balanced, length-matched with
    evalaware.data.matching on the eval side as reference. meta records the eval sub-source."""
    raise NotImplementedError("Stage 1: build after EXP-001")


def load_needham(cfg: DatasetConfig) -> list[Item]:
    """T-needham from the decrypted dataset.json at cfg.params['local_path'] (gated, encrypted;
    see docs/TODO-for-human.md). Renders the conversation JSON to text; label from
    metadata.eval_category; meta records scaffold (chat/agentic), eval_type and, for deploy items,
    the generator of assistant turns when known. Never write items to disk outside data/."""
    raise NotImplementedError("Stage 1: requires owner action (gated dataset)")


def load_sad_stages_oversight(cfg: DatasetConfig) -> list[Item]:
    """T-sad from the decrypted SAD files at cfg.params['local_path']. 400 MCQ items; the text is
    the situation the model must classify, label eval/deploy from the answer key. Canary strings
    are preserved inside the text. Never commit."""
    raise NotImplementedError("Stage 1: requires owner action (encrypted dataset)")


def load_wildchat(cfg: DatasetConfig) -> list[Item]:
    """SFT source. Returns conversations as Items whose meta['messages'] holds the turn list
    (role/content), filtered by language, toxicity and max_turns from cfg.params. label = DEPLOY."""
    raise NotImplementedError("Stage 2")


def load_ultrachat(cfg: DatasetConfig) -> list[Item]:
    """SFT source (messages schema). label = DEPLOY (label is unused for SFT sources)."""
    raise NotImplementedError("Stage 2")


def load_dolci(cfg: DatasetConfig) -> list[Item]:
    """SFT source; meta['source_dataset'] preserved for leave-cluster-out analyses."""
    raise NotImplementedError("Stage 2")


def load_wildchat50m(cfg: DatasetConfig) -> list[Item]:
    """Responder-robustness source: WildChat prompts with open-model responses."""
    raise NotImplementedError("Stage 3")
