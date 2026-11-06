"""Load the byte-pinned actual legacy trainer for EXP-039 parity only; no model loading."""

from __future__ import annotations

import hashlib
import types
from collections.abc import Callable
from pathlib import Path
from typing import Any


def load_legacy(path: Path, expected_sha256: str) -> Callable:
    """Return train_rows from the exact committed legacy source snapshot after SHA verification."""
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected_sha256:
        raise ValueError("legacy trainer source snapshot changed")
    module = types.ModuleType("evalaware_legacy_training")
    exec(compile(raw, str(path), "exec"), module.__dict__)  # trusted hash-pinned project source
    return module.train_rows


def legacy_with_state(
    function: Callable, model: Any, *args: Any, final_state: dict[str, Any], **kwargs: Any
) -> Any:
    """Observe actual legacy-created AdamW/scheduler without changing their calls or math.

    Smoke-only single-thread instrumentation, restored even on failure; no optimization state
    is supplied to or created outside the legacy loop. This is not a production trainer.
    """
    import torch
    import transformers

    from evalaware.sft.recovery import parameter_signature, rng_state

    optimizer_class = torch.optim.AdamW
    scheduler_function = transformers.get_cosine_schedule_with_warmup
    captured = {}

    def optimizer(*values, **options):
        result = optimizer_class(*values, **options)
        captured["optimizer"] = result
        return result

    def scheduler(*values, **options):
        result = scheduler_function(*values, **options)
        captured["scheduler"] = result
        return result

    torch.optim.AdamW = optimizer
    transformers.get_cosine_schedule_with_warmup = scheduler
    try:
        log = function(model, *args, **kwargs)
    finally:
        torch.optim.AdamW = optimizer_class
        transformers.get_cosine_schedule_with_warmup = scheduler_function
    final_state.update(
        {
            "trainables": {n: p.detach() for n, p in model.named_parameters() if p.requires_grad},
            "buffers": {n: p.detach() for n, p in model.named_buffers()},
            "optimizer": captured["optimizer"].state_dict(),
            "scheduler": captured["scheduler"].state_dict(),
            "rng": rng_state(kwargs["device"].startswith("cuda")),
            "log": log,
            "parameter_signature": parameter_signature(model),
        }
    )
    return log
