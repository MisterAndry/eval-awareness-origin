"""Fixed LoRA output-row reflections and actual merged-update norm audits (ADR-0038)."""

from __future__ import annotations

import hashlib
from typing import Any

import numpy as np

from evalaware.activations.extract import adapter_dir


def row_signs(rows: int, namespace: str, seed: int, module: str) -> np.ndarray:
    """Return exactly balanced deterministic signs, paired across arm names."""
    if rows <= 0 or rows % 2 or seed < 0:
        raise ValueError("positive even output width and nonnegative seed required")
    payload = f"{namespace}:{seed}:{module}".encode()
    local_seed = int.from_bytes(hashlib.sha256(payload).digest()[:8], "big")
    signs = np.ones(rows, dtype=np.int8)
    signs[: rows // 2] = -1
    return np.random.default_rng(local_seed).permutation(signs)


def _tensor_sha(tensor: Any) -> str:
    return hashlib.sha256(tensor.detach().float().cpu().numpy().tobytes()).hexdigest()


def merged_norm2(weight: Any, original: Any, chunk_rows: int) -> float:
    """Return squared actual update Frobenius norm with bounded float64 row chunks."""
    if weight.shape != original.shape or weight.ndim != 2 or chunk_rows <= 0:
        raise ValueError("aligned projection matrices and positive chunk size required")
    total = 0.0
    for start in range(0, weight.shape[0], chunk_rows):
        delta = (
            weight[start : start + chunk_rows].double()
            - original[start : start + chunk_rows].double()
        )
        total += float(delta.square().sum().item())
    if not np.isfinite(total):
        raise ValueError("nonfinite effective update norm")
    return total


def merge_direction(
    model: Any,
    config: Any,
    groups: dict[str, list[str]],
    *,
    kind: str,
    namespace: str,
    seed: int | None,
    chunk_rows: int,
) -> tuple[Any, dict[str, Any]]:
    """Return transformed/merged model and CPU effective-norm/invariance audit.

    Full performs the same unmodified PEFT merge as the old helper. Transform only B
    row signs before that merge. CPU base-target clones are released before return.
    """
    import torch
    from peft import PeftModel

    if kind not in ("full", "mirror", "reflect") or (kind == "reflect" and seed is None):
        raise ValueError("fixed full/mirror/reflection transform required")
    adapted = PeftModel.from_pretrained(model, adapter_dir(config))
    pc = adapted.peft_config["default"]
    targets = {name for family in groups.values() for name in family}
    if (
        set(pc.target_modules) != targets
        or pc.bias != "none"
        or pc.modules_to_save
        or pc.use_dora
        or pc.rank_pattern
        or pc.alpha_pattern
    ):
        raise ValueError("fixed original complete LoRA recipe required")
    originals, audits = {}, {}
    counts = dict.fromkeys(targets, 0)
    for name, module in adapted.named_modules():
        if not hasattr(module, "lora_A"):
            continue
        leaf = name.rsplit(".", 1)[-1]
        if leaf not in targets or set(module.lora_A) != {"default"}:
            raise ValueError("unexpected LoRA module/adapter")
        counts[leaf] += 1
        canonical = name.removeprefix("base_model.model.")
        key = canonical + ".weight"
        originals[key] = module.get_base_layer().weight.detach().clone()
        a, b = module.lora_A["default"].weight, module.lora_B["default"].weight
        a_sha, b_abs_sha = _tensor_sha(a), _tensor_sha(b.abs())
        if kind == "reflect":
            signs = row_signs(b.shape[0], namespace, seed, canonical)
        else:
            signs = np.full(b.shape[0], -1 if kind == "mirror" else 1, dtype=np.int8)
        with torch.no_grad():
            b.mul_(torch.from_numpy(signs).to(device=b.device, dtype=b.dtype)[:, None])
        if _tensor_sha(a) != a_sha or _tensor_sha(b.abs()) != b_abs_sha:
            raise ValueError("A or absolute B elements changed")
        audits[key] = dict(
            a_sha256=a_sha,
            b_abs_sha256=b_abs_sha,
            sign_sha256=hashlib.sha256(signs.tobytes()).hexdigest(),
            positive_rows=int((signs > 0).sum()),
            output_rows=len(signs),
        )
    if set(counts.values()) != {model.config.num_hidden_layers}:
        raise ValueError("complete target set in every block required")
    cloned_bytes = sum(t.numel() * t.element_size() for t in originals.values())
    merged = adapted.merge_and_unload()
    weights = dict(merged.named_parameters())
    norm2 = {
        key: merged_norm2(weights[key].detach(), value, chunk_rows)
        for key, value in originals.items()
    }
    del originals
    return merged, dict(
        kind=kind, seed=seed, cloned_base_bytes=cloned_bytes, module_invariance=audits, norm2=norm2
    )


class NormMatchError(ValueError):
    """A fixed post-bf16 magnitude prerequisite failed before control scoring."""


def norm_match(
    reference: dict[str, float],
    candidate: dict[str, float],
    groups: dict[str, list[str]],
    *,
    layer: int,
    module_rtol: float,
    aggregate_rtol: float,
) -> dict[str, Any]:
    """Return all actual norm ratios/flags; zero-reference updates must stay exactly zero."""
    if set(reference) != set(candidate) or not reference:
        raise ValueError("identical nonempty target norms required")
    ratios, failures = {}, []
    subsets: dict[str, list[str]] = {
        k: []
        for k in (
            "all",
            "prefix",
            "attention/all",
            "mlp/all",
            "attention/prefix",
            "mlp/prefix",
        )
    }
    for key, full in reference.items():
        value = candidate[key]
        if not np.isfinite([full, value]).all() or min(full, value) < 0:
            raise ValueError("finite nonnegative squared norms required")
        ratio = float(np.sqrt(value / full)) if full > 0 else None
        ratios[key] = ratio
        if (full == 0 and value != 0) or (ratio is not None and abs(ratio - 1) > module_rtol):
            failures.append(key)
        parts = key.split(".")
        block = int(parts[parts.index("layers") + 1])
        leaf = parts[-2]
        family = next((g for g, names in groups.items() if leaf in names), None)
        if family is None:
            raise ValueError("unknown norm target family")
        subsets["all"].append(key)
        subsets[family + "/all"].append(key)
        if block < layer:
            subsets["prefix"].append(key)
            subsets[family + "/prefix"].append(key)
    aggregate = {}
    for name, keys in subsets.items():
        if not keys:
            raise ValueError("all norm aggregates must be represented")
        full, value = sum(reference[k] for k in keys), sum(candidate[k] for k in keys)
        ratio = float(np.sqrt(value / full)) if full > 0 else None
        aggregate[name] = ratio
        if (full == 0 and value != 0) or (ratio is not None and abs(ratio - 1) > aggregate_rtol):
            failures.append("aggregate:" + name)
    return dict(
        passed=not failures, failures=failures, module_ratios=ratios, aggregate_ratios=aggregate
    )
