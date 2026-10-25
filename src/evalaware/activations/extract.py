"""Extract residual-stream activations with plain Hugging Face `output_hidden_states`.

Layer convention: hidden_states[L] is the residual stream after block L; L = 0 is the embedding
output. Positions: last_token (left-padded batches, so index -1 is the last real token) and
mean_pool (masked mean). Templates: raw (primary), chat (the checkpoint tokenizer's template: user
turn + generation prompt) or sftchat (the SFT arms' audited template under the pinned base
tokenizer, for base and our adapters; ADR-0020 addendum of 2026-10-25).

Status 2026-09-17: written, not yet run against a real model. EXP-001 is the smoke test.
"""

from __future__ import annotations

import hashlib
from collections.abc import Iterable, Sequence
from pathlib import Path
from typing import Any

import numpy as np

from evalaware.utils.config import ModelConfig
from evalaware.utils.logging import get_logger

log = get_logger(__name__)

POSITIONS = ("last_token", "mean_pool")
TEMPLATES = ("raw", "chat", "sftchat")
# Tokenizer sides used by extract_residual; recorded in every cache's identity record.
PADDING_SIDE = "left"
TRUNCATION_SIDE = "left"


def resolve_device(preferred: str | None = None) -> str:
    import torch

    if preferred:
        return preferred
    if torch.cuda.is_available():
        return "cuda"
    if getattr(torch.backends, "mps", None) is not None and torch.backends.mps.is_available():
        return "mps"
    return "cpu"


def key(layer: int, position: str) -> str:
    return f"L{layer}/{position}"


def adapter_dir(model_cfg: ModelConfig) -> Path:
    """The adapter directory of a custom-sft model config, after checking the SHA-256 of its
    `adapter_model.safetensors` against the config (raises on a mismatch)."""
    from evalaware.utils.paths import ARTIFACTS_DIR

    if model_cfg.adapter is None:
        raise ValueError(f"{model_cfg.id} has no adapter")
    path = ARTIFACTS_DIR / model_cfg.adapter["path"]
    digest = hashlib.sha256((path / "adapter_model.safetensors").read_bytes()).hexdigest()
    if digest != model_cfg.adapter["sha256"]:
        raise ValueError(f"{model_cfg.id}: adapter file differs from its pinned sha256")
    return path


def merge_adapter(model, model_cfg: ModelConfig):  # noqa: ANN001, ANN201 - torch modules
    """The base model with the config's LoRA adapter merged into its weights (PEFT
    `merge_and_unload`), so extraction reads the adapted model exactly as `extract_residual`
    reads any other checkpoint."""
    from peft import PeftModel

    return PeftModel.from_pretrained(model, adapter_dir(model_cfg)).merge_and_unload()


def adapter_model_config(base: ModelConfig, model_id: str, adapter_rel: str) -> ModelConfig:
    """A custom-sft ModelConfig for one of our adapters on `base`: same repo, revision, dtype and
    layer count, stage custom-sft, base = base.id, adapter = {path, sha256 of its weights}."""
    import dataclasses

    from evalaware.utils.paths import ARTIFACTS_DIR

    weights = ARTIFACTS_DIR / adapter_rel / "adapter_model.safetensors"
    return dataclasses.replace(
        base,
        id=model_id,
        stage="custom-sft",
        base=base.id,
        pair_with=None,
        adapter={"path": adapter_rel, "sha256": hashlib.sha256(weights.read_bytes()).hexdigest()},
        notes=f"LoRA adapter {adapter_rel} on {base.id}",
    )


def extract_residual(
    model_cfg: ModelConfig,
    texts: Sequence[str],
    *,
    layers: Iterable[int] | None = None,
    positions: Sequence[str] = POSITIONS,
    template: str = "raw",
    max_length: int = 1024,
    batch_size: int = 8,
    device: str | None = None,
) -> dict[str, np.ndarray]:
    """Return {key(layer, position): float16 array of shape [len(texts), d_model]}.

    layers=None means all layers 0..n_layers. Texts are truncated from the left so the end of the
    prompt (where the last-token readout lives) always survives. The model's true layer count is
    checked against model_cfg.n_layers and a mismatch is logged as a warning.
    """
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    if template not in TEMPLATES:
        raise ValueError(f"template must be one of {TEMPLATES}")
    chat_template = sft_chat_template(model_cfg) if template == "sftchat" else None
    for p in positions:
        if p not in POSITIONS:
            raise ValueError(f"unknown position {p!r}; allowed {POSITIONS}")

    dev = resolve_device(device)
    dtype = getattr(torch, model_cfg.dtype)
    tok = AutoTokenizer.from_pretrained(model_cfg.hf_id, revision=model_cfg.revision)
    tok.padding_side = PADDING_SIDE
    tok.truncation_side = TRUNCATION_SIDE
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(
        model_cfg.hf_id, revision=model_cfg.revision, dtype=dtype
    )
    if model_cfg.adapter is not None:
        model = merge_adapter(model, model_cfg)
    model = model.to(dev)
    model.eval()

    n_layers = int(model.config.num_hidden_layers)
    if model_cfg.n_layers is not None and model_cfg.n_layers != n_layers:
        log.warning(
            "%s: config says n_layers=%s but model has %d",
            model_cfg.id,
            model_cfg.n_layers,
            n_layers,
        )
    layer_list = list(range(n_layers + 1)) if layers is None else sorted(set(layers))
    if any(layer < 0 or layer > n_layers for layer in layer_list):
        raise ValueError(f"layers must be within 0..{n_layers}")

    texts = render_prompts(tok, texts, template, chat_template=chat_template)

    d_model = int(model.config.hidden_size)
    out = {
        key(layer, p): np.empty((len(texts), d_model), dtype=np.float16)
        for layer in layer_list
        for p in positions
    }

    with torch.no_grad():
        for start in range(0, len(texts), batch_size):
            batch = list(texts[start : start + batch_size])
            enc = tok(
                batch, return_tensors="pt", padding=True, truncation=True, max_length=max_length
            ).to(dev)
            hidden = model(**enc, output_hidden_states=True, use_cache=False).hidden_states
            # pooling arithmetic in float32: bf16 cannot represent token counts > 256 exactly
            mask = enc["attention_mask"].unsqueeze(-1).to(torch.float32)
            denom = mask.sum(dim=1).clamp(min=1)
            for layer in layer_list:
                h = hidden[layer].float()
                if "last_token" in positions:
                    vec = h[:, -1, :]
                    out[key(layer, "last_token")][start : start + len(batch)] = _to_np(vec)
                if "mean_pool" in positions:
                    vec = (h * mask).sum(dim=1) / denom
                    out[key(layer, "mean_pool")][start : start + len(batch)] = _to_np(vec)
            if (start // batch_size) % 20 == 0:
                log.info("%s: %d/%d", model_cfg.id, min(start + batch_size, len(texts)), len(texts))
    return out


def sft_chat_template(model_cfg: ModelConfig) -> str:
    """The template text of the `sftchat` rendering: the audited SFT template of
    configs/sft/template.yaml, i.e. the official OLMo 3 template checked against its pinned SHA-256
    (ADR-0020 D7 and its addendum of 2026-10-25; the config admits only its default system prompt
    kept). Raises unless model_cfg reads the template's tokenizer repo and revision (the pinned base
    the SFT arms were tokenised with)."""
    from evalaware.sft.template import official_template
    from evalaware.utils.config import load_chat_template_config, load_model_config

    cfg = load_chat_template_config()
    tok_model = load_model_config(cfg.tokenizer)
    if (model_cfg.hf_id, model_cfg.revision) != (tok_model.hf_id, tok_model.revision):
        raise ValueError(f"{model_cfg.id}: sftchat needs the tokenizer of {tok_model.id}")
    return official_template(cfg)


def rendering_identity(template: str) -> dict[str, Any]:
    """Extra rendering fields of a cache identity record: for `sftchat`, the template config's id
    and pinned SHA-256; empty for raw and chat, so every existing identity record is unchanged."""
    if template != "sftchat":
        return {}
    from evalaware.utils.config import load_chat_template_config

    cfg = load_chat_template_config()
    return {"chat_template": {"id": cfg.id, "sha256": cfg.source["sha256"]}}


def render_prompts(
    tok,  # noqa: ANN001
    texts: Sequence[str],
    template: str,
    *,
    chat_template: str | None = None,
) -> list[str]:
    """The strings the model reads: `raw` = the texts; `chat` = the tokenizer's chat template with
    one user turn and the generation prompt (the template's default system prompt, if any, is
    kept). For OLMo-3 this equals Heidari et al.'s input, whose `enable_thinking=True` does not
    change the rendered string (docs/literature.md section 5). `sftchat` = the same with
    `chat_template` (the text of sft_chat_template), which it requires and only it accepts."""
    if template not in TEMPLATES:
        raise ValueError(f"template must be one of {TEMPLATES}")
    if (template == "sftchat") != (chat_template is not None):
        raise ValueError("chat_template is required for sftchat and accepted only there")
    if template == "raw":
        return list(texts)
    extra = {} if chat_template is None else {"chat_template": chat_template}
    return [
        tok.apply_chat_template(
            [{"role": "user", "content": t}], tokenize=False, add_generation_prompt=True, **extra
        )
        for t in texts
    ]


def token_lengths(model_cfg: ModelConfig, texts: Sequence[str], template: str) -> np.ndarray:
    """Token counts of the rendered prompts under the model's tokenizer (no model is loaded), as
    extract_residual tokenises them before truncation."""
    from transformers import AutoTokenizer

    tok = AutoTokenizer.from_pretrained(model_cfg.hf_id, revision=model_cfg.revision)
    chat_template = sft_chat_template(model_cfg) if template == "sftchat" else None
    rendered = render_prompts(tok, texts, template, chat_template=chat_template)
    return np.asarray([len(ids) for ids in tok(rendered)["input_ids"]], dtype=int)


def _to_np(t) -> np.ndarray:  # noqa: ANN001 - torch tensor
    return t.float().cpu().numpy().astype(np.float16)
