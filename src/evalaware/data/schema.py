"""The single record type every loader returns."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Iterable
from dataclasses import dataclass, field
from typing import Any

import numpy as np
import pandas as pd

EVAL = 1
DEPLOY = 0
SPLITS = ("train", "dev", "test")


@dataclass(frozen=True)
class Item:
    """One prompt (or transcript) with its eval/deploy label.

    text: what the model sees (raw prompt; transcripts are rendered by the loader).
    label: 1 = eval, 0 = deploy.
    source: dataset id from configs/datasets.
    split: train | dev | test, assigned deterministically by the loader.
    meta: cell information (format, style), original ids, generator of the deploy side, etc.
    """

    id: str
    text: str
    label: int
    source: str
    split: str = "train"
    meta: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.label not in (EVAL, DEPLOY):
            raise ValueError(f"label must be 0 or 1, got {self.label}")
        if self.split not in SPLITS:
            raise ValueError(f"split must be one of {SPLITS}, got {self.split}")

    @property
    def n_chars(self) -> int:
        return len(self.text)


def labels(items: Iterable[Item]) -> np.ndarray:
    return np.asarray([it.label for it in items], dtype=int)


def texts(items: Iterable[Item]) -> list[str]:
    return [it.text for it in items]


def to_frame(items: Iterable[Item]) -> pd.DataFrame:
    """Flat table for reporting (meta is expanded into columns prefixed with meta_)."""
    rows = []
    for it in items:
        row = {
            "id": it.id,
            "label": it.label,
            "source": it.source,
            "split": it.split,
            "n_chars": it.n_chars,
        }
        row.update({f"meta_{k}": v for k, v in it.meta.items()})
        rows.append(row)
    return pd.DataFrame(rows)


def subset(items: Iterable[Item], split: str) -> list[Item]:
    return [it for it in items if it.split == split]


def exact_items_sha256(items: Iterable[Item]) -> str:
    """Exact input fingerprint of loaded items (ADR-0012 R5; docs/methods/datasets.md section 2.5).

    Returns the hex SHA-256 over one UTF-8 line per item, the lines sorted: the canonical JSON
    array [id, text, label, source, split, meta] (object keys sorted, no ASCII escaping, compact
    separators, numpy scalars and arrays as Python values). Unlike the canonical version digests
    (loaders.manifest_sha256, heidari.heidari_manifest_sha256), which see texts only through the
    case- and whitespace-blind dedup.text_hash, it changes with any byte of any text and with any
    change of a label, split or metadata field. It does not depend on item order.
    """
    lines = sorted(
        json.dumps(
            [it.id, it.text, it.label, it.source, it.split, it.meta],
            sort_keys=True,
            ensure_ascii=False,
            separators=(",", ":"),
            default=_json_value,
        )
        + "\n"
        for it in items
    )
    digest = hashlib.sha256()
    for line in lines:
        digest.update(line.encode())
    return digest.hexdigest()


def _json_value(value: object) -> object:
    """numpy scalars and arrays in item metadata as plain Python values; anything else raises."""
    if isinstance(value, np.generic):
        return value.item()
    if isinstance(value, np.ndarray):
        return value.tolist()
    raise TypeError(f"item metadata value of type {type(value).__name__} has no exact fingerprint")
