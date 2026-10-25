"""On-disk cache of activations so probes can be refit without rerunning models.

Layout: artifacts/activations/<model_id>/<dataset_id>/<template>[-<subset>].npz plus a sidecar
.json with metadata (ids, labels, extraction settings, code commit). Arrays are float16. The cache
is shared across experiments; experiment-specific outputs live in artifacts/<EXP-ID>/ (AGENTS.md
section 6).

Identity (ADR-0012 R5; docs/methods/probes.md section 1): a cache written since R-C carries an
identity record in its sidecar (identity_record): the dataset and the exact fingerprint of the
extracted items, the model and tokenizer revision, the rendering (template, max length, padding
and truncation side), positions, layers, dtype and commit. Every runner reads caches through
load_validated, which raises CacheIdentityError when the ids, labels or any recorded input differ
from what the runner expects. A legacy cache (written before R-C, no identity record) is read only
through a separate `<name>.binding.json` written by bind_legacy_cache after checking ids, labels
and model revision; it is marked "attested post hoc", and neither the .npz nor the sidecar is
edited.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from evalaware.activations.extract import PADDING_SIDE, TRUNCATION_SIDE, rendering_identity
from evalaware.data.schema import Item, exact_items_sha256
from evalaware.utils.config import ModelConfig
from evalaware.utils.paths import ARTIFACTS_DIR

IDENTITY_SCHEMA = 1
BINDING_SUFFIX = ".binding.json"
ATTESTED_POST_HOC = "post hoc"


class CacheIdentityError(ValueError):
    """An activation cache does not match the inputs its reader expects (ADR-0012 R5)."""


def subset_tag(limit: int | None, seed: int = 0) -> str | None:
    """Tag that distinguishes a --limit subsample cache from the full-dataset cache."""
    return None if limit is None else f"limit{limit}-seed{seed}"


def parse_cache_name(stem: str) -> tuple[str, int | None, int]:
    """(template, limit, seed) of a cache file stem, the inverse of activation_path's naming:
    `raw` -> ("raw", None, 0), `raw-limit2000-seed0` -> ("raw", 2000, 0)."""
    m = re.fullmatch(r"(?P<template>[a-z]+)(?:-limit(?P<limit>\d+)-seed(?P<seed>\d+))?", stem)
    if m is None:
        raise ValueError(f"not an activation cache name: {stem!r}")
    limit = m["limit"]
    return m["template"], (None if limit is None else int(limit)), int(m["seed"] or 0)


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


def binding_path(path: Path) -> Path:
    """`<name>.binding.json` next to the cache `<name>.npz`."""
    return path.with_name(path.stem + BINDING_SUFFIX)


def identity_record(
    *,
    dataset: Mapping[str, Any],
    subset: str | None,
    items: Sequence[Item],
    model_cfg: ModelConfig,
    template: str,
    max_length: int,
    positions: Sequence[str],
    layers: str | Sequence[int],
    batch_size: int | None,
    commit: str | None,
) -> dict[str, Any]:
    """The identity record of a cache extracted from `items` (ADR-0012 R5).

    dataset: loaders.dataset_identity of the set (id, canonical version, pinned exact
    fingerprint); `items_sha256` is schema.exact_items_sha256 of the extracted items (the whole set
    or its --limit subsample). The tokenizer is loaded from the model repo at the model revision
    (extract.extract_residual), so its revision is the model's. Returns a JSON-ready dict.
    """
    return {
        "schema": IDENTITY_SCHEMA,
        "dataset": {
            "id": dataset["id"],
            "version": dataset.get("version"),
            "exact_sha256": dataset.get("exact_sha256"),
            "subset": subset,
            "items_sha256": exact_items_sha256(items),
            "n_items": len(items),
        },
        "model": {
            "id": model_cfg.id,
            "hf_id": model_cfg.hf_id,
            "revision": model_cfg.revision,
            "tokenizer": {"hf_id": model_cfg.hf_id, "revision": model_cfg.revision},
            "dtype": model_cfg.dtype,
            # only for our adapters, so the identity of every existing cache is unchanged
            **({"adapter": {"sha256": model_cfg.adapter["sha256"]}} if model_cfg.adapter else {}),
        },
        "rendering": {
            "template": template,
            "max_length": int(max_length),
            "padding_side": PADDING_SIDE,
            "truncation_side": TRUNCATION_SIDE,
            **rendering_identity(template),
        },
        "readout": {
            "positions": list(positions),
            "layers": layers if isinstance(layers, str) else [int(x) for x in layers],
        },
        "batch_size": batch_size,
        "commit": commit,
    }


@dataclass
class ActivationStore:
    arrays: dict[str, np.ndarray]  # key(layer, position) -> [n, d]
    ids: list[str]
    labels: np.ndarray  # [n]
    meta: dict[str, Any]
    identity: dict[str, Any] | None = None  # identity_record; None in legacy caches

    def save(self, path: Path) -> None:
        if binding_path(path).exists():
            raise FileExistsError(
                f"{binding_path(path)} binds the legacy cache at {path}; move that cache and its "
                "binding away before writing a new cache there"
            )
        path.parent.mkdir(parents=True, exist_ok=True)
        np.savez(path, labels=self.labels, **self.arrays)
        sidecar = {"ids": self.ids, "meta": self.meta, "keys": sorted(self.arrays)}
        if self.identity is not None:
            sidecar["identity"] = self.identity
        path.with_suffix(".json").write_text(json.dumps(sidecar, indent=2))

    @classmethod
    def load(cls, path: Path, keys: Sequence[str] | None = None) -> ActivationStore:
        """Read a cache without validating it; runners use load_validated."""
        side = json.loads(path.with_suffix(".json").read_text())
        with np.load(path) as z:
            wanted = list(keys) if keys else side["keys"]
            arrays = {k: z[k] for k in wanted}
            labels = z["labels"]
        return cls(
            arrays=arrays,
            ids=side["ids"],
            labels=labels,
            meta=side["meta"],
            identity=side.get("identity"),
        )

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
        identity: Mapping[str, Any] | None = None,
    ) -> ActivationStore:
        return cls(
            dict(arrays),
            list(ids),
            np.asarray(labels, dtype=int),
            dict(meta),
            None if identity is None else dict(identity),
        )


def expected_identity(
    items: Sequence[Item], model_cfg: ModelConfig, template: str, max_length: int
) -> dict[str, Any]:
    """The identity fields a reader requires, as {dotted path: value}: the dataset id and exact
    fingerprint of `items`, model id, repo, revision and dtype, tokenizer repo and revision,
    template, max length, padding and truncation side, and for `sftchat` the template id and
    digest (extract.rendering_identity)."""
    datasets = {it.source for it in items}
    if len(datasets) != 1:
        raise ValueError(f"items must come from one dataset, got {sorted(datasets)}")
    return {
        "schema": IDENTITY_SCHEMA,
        "dataset.id": datasets.pop(),
        "dataset.items_sha256": exact_items_sha256(items),
        "model.id": model_cfg.id,
        "model.hf_id": model_cfg.hf_id,
        "model.revision": model_cfg.revision,
        "model.tokenizer.hf_id": model_cfg.hf_id,
        "model.tokenizer.revision": model_cfg.revision,
        "model.dtype": model_cfg.dtype,
        "rendering.template": template,
        "rendering.max_length": int(max_length),
        "rendering.padding_side": PADDING_SIDE,
        "rendering.truncation_side": TRUNCATION_SIDE,
        **{f"rendering.{k}": v for k, v in rendering_identity(template).items()},
        **({"model.adapter.sha256": model_cfg.adapter["sha256"]} if model_cfg.adapter else {}),
    }


def _field(record: Mapping[str, Any], dotted: str) -> Any:
    value: Any = record
    for part in dotted.split("."):
        if not isinstance(value, Mapping) or part not in value:
            return "<missing>"
        value = value[part]
    return value


def _file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 24), b""):
            digest.update(block)
    return digest.hexdigest()


def recorded_identity(path: Path, store: ActivationStore) -> tuple[dict[str, Any], str]:
    """(identity record, where it came from) of the cache at `path`: the sidecar's record, else a
    binding file that still describes this sidecar and .npz. Raises CacheIdentityError for a
    legacy cache without a binding, or a binding whose sidecar hash or .npz size no longer
    matches."""
    if store.identity is not None:
        return store.identity, "identity record"
    bpath = binding_path(path)
    if not bpath.is_file():
        raise CacheIdentityError(
            f"{path}: legacy cache with no identity record and no binding file ({bpath.name}). "
            "Check and bind it with `uv run python scripts/bind_legacy_caches.py --model "
            f"{path.parent.parent.name} --dataset {path.parent.name}` (ADR-0012 R5), or "
            "re-extract it with scripts/extract_activations.py"
        )
    binding = json.loads(bpath.read_text())
    problems = []
    if binding.get("attested") != ATTESTED_POST_HOC:
        problems.append(f"attested {binding.get('attested')!r}, not {ATTESTED_POST_HOC!r}")
    sidecar_sha = _file_sha256(path.with_suffix(".json"))
    if binding.get("sidecar_sha256") != sidecar_sha:
        problems.append(f"sidecar sha256 {sidecar_sha} != bound {binding.get('sidecar_sha256')}")
    if binding.get("npz_bytes") != path.stat().st_size:
        problems.append(f".npz size {path.stat().st_size} != bound {binding.get('npz_bytes')}")
    if problems:
        raise CacheIdentityError(f"{bpath} no longer describes {path}: " + "; ".join(problems))
    return binding["identity"], f"binding ({ATTESTED_POST_HOC})"


def validate_store(
    store: ActivationStore,
    path: Path,
    *,
    items: Sequence[Item],
    model_cfg: ModelConfig,
    template: str,
    max_length: int,
    positions: Sequence[str],
) -> str:
    """Check a loaded cache against the inputs a runner is about to use (ADR-0012 R5).

    Raises CacheIdentityError unless: the cache ids equal the item ids in order; its labels equal
    the item labels; every requested position is stored; and its identity (recorded_identity)
    matches expected_identity on every field, including the exact fingerprint of `items`, so a
    changed text, label or metadata field, model or tokenizer revision, template, max length or
    dtype is refused. Returns where the identity came from ("identity record" or "binding (post
    hoc)").
    """
    if store.ids != [it.id for it in items]:
        raise CacheIdentityError(
            f"{path}: cache ids do not match the {len(items)} items in order "
            f"(cache has {len(store.ids)}); re-extract with scripts/extract_activations.py"
        )
    y = np.asarray([it.label for it in items], dtype=int)
    if not np.array_equal(np.asarray(store.labels, dtype=int), y):
        n = int(np.sum(np.asarray(store.labels, dtype=int) != y))
        raise CacheIdentityError(f"{path}: {n} cache labels differ from the item labels")
    stored_positions = {k.split("/", 1)[1] for k in store.arrays}
    missing = [p for p in positions if p not in stored_positions]
    if missing:
        raise CacheIdentityError(f"{path}: positions {missing} are not in the cache")
    record, origin = recorded_identity(path, store)
    expected = expected_identity(items, model_cfg, template, max_length)
    wrong = [
        f"{k}: cache {_field(record, k)!r} != expected {v!r}"
        for k, v in expected.items()
        if _field(record, k) != v
    ]
    if wrong:
        raise CacheIdentityError(
            f"{path} ({origin}) does not match its inputs: " + "; ".join(wrong)
        )
    return origin


def load_validated(
    path: Path,
    *,
    items: Sequence[Item],
    model_cfg: ModelConfig,
    template: str,
    max_length: int,
    positions: Sequence[str],
    keys: Sequence[str] | None = None,
) -> ActivationStore:
    """ActivationStore.load(path, keys) followed by validate_store; the one reader every probe,
    LPO and pair-direction runner uses (ADR-0012 R5)."""
    store = ActivationStore.load(path, keys)
    validate_store(
        store,
        path,
        items=items,
        model_cfg=model_cfg,
        template=template,
        max_length=max_length,
        positions=positions,
    )
    return store


def bind_legacy_cache(
    path: Path,
    *,
    items: Sequence[Item],
    model_cfg: ModelConfig,
    dataset: Mapping[str, Any],
    bound_by: str | None,
    out: Path | None = None,
) -> Path:
    """Write the binding file of a legacy cache (ADR-0012 R5) and return its path.

    Checks, raising ValueError on any failure: the sidecar has no identity record; its model id,
    repo, revision and dtype equal model_cfg's; its dataset is dataset['id'] and its template and
    subset are those of the file name; its ids equal the item ids in order and the stored labels
    equal the item labels. The binding holds the identity record rebuilt from the sidecar settings
    and the exact fingerprint of `items`, marked "attested post hoc" (the texts and settings are
    attested by the checks above, not re-derived from the activations), plus the sidecar's SHA-256
    and the .npz size and SHA-256. It is written to `out` (default binding_path(path)) and never
    overwrites; the .npz and the sidecar are only read.
    """
    side = json.loads(path.with_suffix(".json").read_text())
    if "identity" in side:
        raise ValueError(f"{path}: has an identity record; a binding is only for legacy caches")
    meta = side["meta"]
    template, limit, seed = parse_cache_name(path.stem)
    expect = {
        "model": model_cfg.id,
        "hf_id": model_cfg.hf_id,
        "revision": model_cfg.revision,
        "dtype": model_cfg.dtype,
        "dataset": dataset["id"],
        "template": template,
        "subset": subset_tag(limit, seed),
        "n_items": len(items),
    }
    wrong = [
        f"{k}: sidecar {meta.get(k)!r} != {v!r}" for k, v in expect.items() if meta.get(k) != v
    ]
    if side["ids"] != [it.id for it in items]:
        wrong.append("ids differ from the items in order")
    with np.load(path) as z:
        labels = np.asarray(z["labels"], dtype=int)
    if not np.array_equal(labels, np.asarray([it.label for it in items], dtype=int)):
        wrong.append("stored labels differ from the item labels")
    if wrong:
        raise ValueError(f"{path}: cannot bind: " + "; ".join(wrong))
    target = out or binding_path(path)
    if target.exists():
        raise FileExistsError(f"{target} exists; bindings are never overwritten")
    binding = {
        "attested": ATTESTED_POST_HOC,
        "adr": "ADR-0012 R5",
        "checked": [
            "sidecar has no identity record",
            "sidecar model id, repo, revision and dtype equal the model config",
            "sidecar dataset, template and subset equal the cache path",
            "cache ids equal the loaded items in order",
            "stored labels equal the item labels",
        ],
        "not_checked": (
            "activation values were not re-extracted; the item texts are those of the pinned set "
            "loaded at binding time, and the extraction settings are copied from the sidecar"
        ),
        "identity": identity_record(
            dataset=dataset,
            subset=meta.get("subset"),
            items=items,
            model_cfg=model_cfg,
            template=meta["template"],
            max_length=meta["max_length"],
            positions=meta["positions"],
            layers=meta["layers"],
            batch_size=meta.get("batch_size"),
            commit=meta.get("commit"),
        ),
        "sidecar_sha256": _file_sha256(path.with_suffix(".json")),
        "npz_bytes": path.stat().st_size,
        "npz_sha256": _file_sha256(path),
        "bound_by_commit": bound_by,
    }
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(binding, indent=1) + "\n")
    return target
