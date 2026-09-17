"""On-disk cache of activations so probes can be refit without rerunning models.

Layout: artifacts/activations/<model_id>/<dataset_id>/<template>[-<subset>].npz plus a sidecar
.json with metadata (ids, labels, extraction settings, code commit). Arrays are float16. The cache
is shared across experiments; experiment-specific outputs live in artifacts/<EXP-ID>/ (AGENTS.md
section 6).
"""

from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from evalaware.utils.paths import ARTIFACTS_DIR


def subset_tag(limit: int | None, seed: int = 0) -> str | None:
    """Tag that distinguishes a --limit subsample cache from the full-dataset cache."""
    return None if limit is None else f"limit{limit}-seed{seed}"


def activation_path(
    model_id: str,
    dataset_id: str,
    template: str = "raw",
    subset: str | None = None,
    root: Path | None = None,
) -> Path:
    root = root or (ARTIFACTS_DIR / "activations")
    name = template if subset is None else f"{template}-{subset}"
    return root / model_id / dataset_id / f"{name}.npz"


@dataclass
class ActivationStore:
    arrays: dict[str, np.ndarray]  # key(layer, position) -> [n, d]
    ids: list[str]
    labels: np.ndarray  # [n]
    meta: dict[str, Any]

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        np.savez(path, labels=self.labels, **self.arrays)
        sidecar = {"ids": self.ids, "meta": self.meta, "keys": sorted(self.arrays)}
        path.with_suffix(".json").write_text(json.dumps(sidecar, indent=2))

    @classmethod
    def load(cls, path: Path, keys: Sequence[str] | None = None) -> ActivationStore:
        side = json.loads(path.with_suffix(".json").read_text())
        with np.load(path) as z:
            wanted = list(keys) if keys else side["keys"]
            arrays = {k: z[k] for k in wanted}
            labels = z["labels"]
        return cls(arrays=arrays, ids=side["ids"], labels=labels, meta=side["meta"])

    def get(self, layer: int, position: str) -> np.ndarray:
        return self.arrays[f"L{layer}/{position}"]

    @property
    def layers(self) -> list[int]:
        return sorted({int(k[1:].split("/")[0]) for k in self.arrays})

    @classmethod
    def from_extraction(
        cls,
        arrays: Mapping[str, np.ndarray],
        ids: Sequence[str],
        labels: Sequence[int],
        meta: Mapping[str, Any],
    ) -> ActivationStore:
        return cls(dict(arrays), list(ids), np.asarray(labels, dtype=int), dict(meta))
