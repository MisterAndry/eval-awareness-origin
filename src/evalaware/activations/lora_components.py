"""In-memory LoRA family deletion and raw hidden extraction (ADR-0037)."""

from __future__ import annotations

from typing import Any

from evalaware.activations.extract import adapter_dir, merge_adapter
from evalaware.utils.config import ModelConfig


def merge_components(
    model: Any, config: ModelConfig, groups: dict[str, list[str]], keep: str
) -> Any:
    """Return merged model with only the declared family, preserving adapter files.

    Zero only excluded B matrices. Full uses the historical merge helper unchanged.
    The 'none' case exists solely for independent tiny arithmetic/base invariance tests.
    """
    if keep == "full":
        return merge_adapter(model, config)
    if keep not in (*groups, "none") or set(groups) != {"attention", "mlp"}:
        raise ValueError("fixed family intervention required")
    from peft import PeftModel

    adapted = PeftModel.from_pretrained(model, adapter_dir(config))
    pc = adapted.peft_config["default"]
    targets = [module for modules in groups.values() for module in modules]
    if (
        len(set(targets)) != len(targets)
        or set(pc.target_modules) != set(targets)
        or pc.bias != "none"
        or pc.modules_to_save
        or pc.use_dora
        or pc.rank_pattern
        or pc.alpha_pattern
    ):
        raise ValueError("unexpected trainable parameter recipe")
    retained = set(groups[keep]) if keep != "none" else set()
    counts = dict.fromkeys(targets, 0)
    for name, module in adapted.named_modules():
        if not hasattr(module, "lora_A"):
            continue
        leaf = name.rsplit(".", 1)[-1]
        if leaf not in counts or set(module.lora_A) != {"default"}:
            raise ValueError("unexpected LoRA target/adapter")
        counts[leaf] += 1
        if leaf not in retained:
            module.lora_B["default"].weight.data.zero_()
    if set(counts.values()) != {model.config.num_hidden_layers}:
        raise ValueError("complete target family per block required")
    return adapted.merge_and_unload()


def raw_hidden(model: Any, encoded: dict[str, Any], layer: int) -> Any:
    """Return raw left-padded last-token states, matching full HF causal hidden states.

    No extra positions/LM head or generation; same default positional path as extract.py.
    """
    import torch

    mask = encoded["attention_mask"]
    if (
        not torch.all(mask[:, -1] == 1)
        or not torch.all((mask == 0) | (mask == 1))
        or torch.any(mask[:, 1:] < mask[:, :-1])
    ):
        raise ValueError("nonempty left-padded binary masks required")
    with torch.inference_mode():
        backbone = getattr(model, model.base_model_prefix)
        states = backbone(**encoded, output_hidden_states=True, use_cache=False).hidden_states
        result = states[layer][:, -1].float()
    if not torch.isfinite(result).all():
        raise ValueError("nonfinite raw hidden state")
    return result
