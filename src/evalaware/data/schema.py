"""The single record type every loader returns."""

from __future__ import annotations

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
