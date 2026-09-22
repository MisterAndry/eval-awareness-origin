"""Extract residual-stream activations with plain Hugging Face `output_hidden_states`.

Layer convention: hidden_states[L] is the residual stream after block L; L = 0 is the embedding
output. Positions: last_token (left-padded batches, so index -1 is the last real token) and
mean_pool (masked mean). Templates: raw (primary) or chat (user turn + generation prompt).

Status 2026-09-17: written, not yet run against a real model. EXP-001 is the smoke test.
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence

import numpy as np

from evalaware.utils.config import ModelConfig
from evalaware.utils.logging import get_logger

log = get_logger(__name__)

POSITIONS = ("last_token", "mean_pool")
TEMPLATES = ("raw", "chat")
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
    ).to(dev)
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

    texts = render_prompts(tok, texts, template)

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


def render_prompts(tok, texts: Sequence[str], template: str) -> list[str]:  # noqa: ANN001
    """The strings the model reads: `raw` = the texts; `chat` = the tokenizer's chat template with
    one user turn and the generation prompt (the template's default system prompt, if any, is
    kept). For OLMo-3 this equals Heidari et al.'s input, whose `enable_thinking=True` does not
    change the rendered string (docs/literature.md section 5)."""
    if template not in TEMPLATES:
        raise ValueError(f"template must be one of {TEMPLATES}")
    if template == "raw":
        return list(texts)
    return [
        tok.apply_chat_template(
            [{"role": "user", "content": t}], tokenize=False, add_generation_prompt=True
        )
        for t in texts
    ]


def token_lengths(model_cfg: ModelConfig, texts: Sequence[str], template: str) -> np.ndarray:
    """Token counts of the rendered prompts under the model's tokenizer (no model is loaded), as
    extract_residual tokenises them before truncation."""
    from transformers import AutoTokenizer

    tok = AutoTokenizer.from_pretrained(model_cfg.hf_id, revision=model_cfg.revision)
    rendered = render_prompts(tok, texts, template)
    return np.asarray([len(ids) for ids in tok(rendered)["input_ids"]], dtype=int)


def _to_np(t) -> np.ndarray:  # noqa: ANN001 - torch tensor
    return t.float().cpu().numpy().astype(np.float16)
