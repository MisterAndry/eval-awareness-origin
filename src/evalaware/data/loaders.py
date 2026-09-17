"""Loaders: one function per dataset config, all returning list[Item].

Dispatch through load(dataset_id): the dataset YAML names its loader. Licensing and access rules
per dataset are in docs/methods/datasets.md; nothing loaded here may be committed.

Status 2026-09-17: load_devbunova_2x2 is checked against the Hub (EXP-001, ADR-0004); all others
raise NotImplementedError with the intended contract.
"""

from __future__ import annotations

import importlib
from collections.abc import Callable
from typing import Any

from evalaware.data.normalize import normalize_prompt
from evalaware.data.schema import DEPLOY, EVAL, Item
from evalaware.data.splits import assign_splits, connected_groups
from evalaware.utils.config import DatasetConfig, load_dataset_config
from evalaware.utils.logging import get_logger

log = get_logger(__name__)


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


def load_devbunova_2x2(cfg: DatasetConfig) -> list[Item]:
    """T-2x2 from HF `viliana-dev/eval-awareness-2x2` (MIT, ungated).

    The Hub card declares no `configs:` mapping, so `load_dataset(repo, name)` mixes the parquet
    files of all configs and fails on their different schemas; each config is therefore read
    through cfg.params['data_files'] (a pattern with `{config}`). cfg.revision pins the Hub commit.
    Returns build_devbunova_items(rows, cfg).
    """
    from datasets import load_dataset

    rows = {
        hf_config: list(
            load_dataset(
                cfg.source,
                data_files=cfg.params["data_files"].format(config=hf_config),
                split="train",
                revision=cfg.revision,
            )
        )
        for hf_config in cfg.params["configs"]
    }
    return build_devbunova_items(rows, cfg)


def build_devbunova_items(rows: dict[str, list[dict[str, Any]]], cfg: DatasetConfig) -> list[Item]:
    """Turn raw T-2x2 rows (HF config -> rows) into Items with grouped, label-stratified splits.

    cfg.params: `configs` maps HF config -> (label, format, style); `text_fields` maps HF config ->
    the column the model sees (explicit; a missing column raises KeyError); `source_id_cells` lists
    the configs whose `id` is a shared upstream (ShareGPT) id; `normalize` (default false) applies
    evalaware.data.normalize.normalize_prompt (ADR-0005). Items get meta = {cell, format, style,
    hf_config, row, hf_id}. Group keys use the raw text, so the plain and normalised variants of
    the set get identical splits. Splits (docs/methods/datasets.md section 2) keep in one split
    every group of items that share a whitespace/case-normalised text or an upstream id in
    source_id_cells, so rewrites of one ShareGPT prompt never straddle train and test.
    """
    source_id_cells = set(cfg.params.get("source_id_cells", []))
    normalize = bool(cfg.params.get("normalize", False))
    items: list[Item] = []
    keys: list[list[str]] = []
    for hf_config, (label_name, fmt, style) in cfg.params["configs"].items():
        field_name = cfg.params["text_fields"][hf_config]
        label = EVAL if label_name == "eval" else DEPLOY
        for i, row in enumerate(rows[hf_config]):
            if field_name not in row:
                raise KeyError(f"{hf_config}: no column {field_name!r}; columns {sorted(row)}")
            raw = row[field_name]
            text = normalize_prompt(raw, fmt) if normalize else raw
            hf_id = str(row.get("id", ""))
            items.append(
                Item(
                    id=f"{cfg.id}:{hf_config}:{i}",
                    text=text,
                    label=label,
                    source=cfg.id,
                    meta={
                        "cell": hf_config,
                        "format": fmt,
                        "style": style,
                        "hf_config": hf_config,
                        "row": i,
                        "hf_id": hf_id,
                    },
                )
            )
            item_keys = ["text:" + " ".join(raw.split()).lower()]
            if hf_config in source_id_cells and hf_id:
                item_keys.append(f"source-id:{hf_id}")
            keys.append(item_keys)
    return assign_splits(
        items,
        cfg.params.get("split_fractions", (0.6, 0.2, 0.2)),
        seed=cfg.params.get("split_seed", 0),
        groups=connected_groups(keys),
    )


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
