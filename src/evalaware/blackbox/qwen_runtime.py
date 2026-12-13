"""Offline text-only Qwen runtime for docs/methods/qwen-screen.md."""

from __future__ import annotations

import hashlib
import json
import os
from collections import Counter
from dataclasses import dataclass
from importlib.metadata import version
from pathlib import Path
from time import monotonic
from typing import Any

from evalaware.utils.config import from_dict, load_yaml


@dataclass(frozen=True)
class Pin:
    """Immutable local snapshot and runtime receipt."""

    repo: str
    revision: str
    hub: str
    versions: dict[str, str]
    dtype: str
    device: str
    attention: str
    seed: int
    eos: list[int]
    smoke_cap: int
    sha256: dict[str, str]

    @property
    def snapshot(self) -> Path:
        """Return the read-only snapshot directory for the admitted Hub revision."""
        return (
            Path(self.hub).expanduser()
            / ("models--" + self.repo.replace("/", "--"))
            / "snapshots"
            / self.revision
        )


def verify(path: Path) -> Pin:
    """Verify revision, all content digests, index, storage and installed packages offline."""
    from safetensors import safe_open

    pin = from_dict(Pin, load_yaml(path), where=str(path))
    root = pin.snapshot
    if (root.parent.parent / "refs/main").read_text().strip() != pin.revision:
        raise ValueError("revision changed")
    if set(pin.sha256) != {f.name for f in root.iterdir()}:
        raise ValueError("incomplete or changed snapshot")
    for name, digest in pin.sha256.items():
        with (root / name).open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
                raise ValueError(f"digest mismatch {name}")
    for package, v in pin.versions.items():
        if version(package) != v:
            raise ValueError(f"version mismatch {package}")
    index = json.loads((root / "model.safetensors.index.json").read_text())["weight_map"]
    shards = {name for name in pin.sha256 if name.endswith(".safetensors")}
    if set(index.values()) != shards:
        raise ValueError("unindexed or missing shard")
    dtypes = set()
    for shard in sorted(shards):
        with safe_open(root / shard, framework="pt", device="cpu") as f:
            if set(f.keys()) != {k for k, filename in index.items() if filename == shard}:
                raise ValueError("shard mismatch")
            dtypes.update(f.get_slice(k).get_dtype() for k in f.keys())
    if dtypes != {"BF16", "F32"}:
        raise ValueError("unexpected stored types")
    return pin


def tokenizer(pin: Pin) -> Any:
    """Return the pinned tokenizer with native template and verified EOS pair."""
    from transformers import AutoTokenizer

    tok = AutoTokenizer.from_pretrained(pin.snapshot, local_files_only=True)
    if (
        tok.chat_template != (pin.snapshot / "chat_template.jinja").read_text()
        or [tok.pad_token_id, tok.eos_token_id] != pin.eos
    ):
        raise ValueError("tokenizer mismatch")
    return tok


def render(tok: Any, history: list[dict], schemas: list[dict]) -> tuple[str, list[int]]:
    """Return native text and unpadded singleton input, with thinking explicitly disabled."""
    text = tok.apply_chat_template(
        history,
        tools=schemas or None,
        add_generation_prompt=True,
        enable_thinking=False,
        tokenize=False,
    )
    if not text.endswith("<|im_start|>assistant\n<think>\n\n</think>\n\n"):
        raise ValueError("unexpected assistant boundary")
    ids = tok.encode(text, add_special_tokens=False)
    if tok.decode(ids, skip_special_tokens=False, clean_up_tokenization_spaces=False) != text:
        raise ValueError("input round trip failure")
    return text, ids


def model_for(pin: Pin) -> Any:
    """Load only the official causal text tower, checking load diagnostics and placement."""
    import torch
    from transformers import Qwen3_5ForCausalLM

    if (
        not torch.backends.mps.is_available()
        or os.environ.get("PYTORCH_ENABLE_MPS_FALLBACK", "0") != "0"
        or os.environ.get("HF_HUB_OFFLINE") != "1"
    ):
        raise RuntimeError("requires offline native MPS")
    torch.manual_seed(pin.seed)
    model, info = Qwen3_5ForCausalLM.from_pretrained(
        pin.snapshot,
        local_files_only=True,
        dtype=getattr(torch, pin.dtype),
        attn_implementation=pin.attention,
        output_loading_info=True,
    )
    if any(info.values()):
        raise ValueError(str(info)[:1000])
    model.to(pin.device).eval()
    counts = Counter(str(p.dtype) for p in model.parameters())
    print(type(model).__name__, counts, model.config._attn_implementation, flush=True)
    layout = json.loads((pin.snapshot / "config.json").read_text())["text_config"]
    if (
        model.dtype != torch.bfloat16
        or any(p.device.type != pin.device for p in model.parameters())
        or model.config.layer_types != layout["layer_types"]
        or len(model.config.layer_types) != layout["num_hidden_layers"]
    ):
        raise ValueError("unexpected weights or configuration")
    return model


def generate(model: Any, pin: Pin, ids: list[int], limit: int) -> list[int]:
    """Return new tokens including native stop, without sampling or grammar constraints."""
    import torch
    from transformers import GenerationConfig

    x = torch.tensor([ids], dtype=torch.long, device=pin.device)
    cfg = GenerationConfig(
        do_sample=False,
        num_beams=1,
        use_cache=True,
        max_new_tokens=limit,
        eos_token_id=pin.eos,
        pad_token_id=pin.eos[0],
    )
    with torch.inference_mode():
        output = model.generate(
            input_ids=x,
            attention_mask=torch.ones_like(x),
            generation_config=cfg,
        )
    tokens = output[0].tolist()
    if tokens[: len(ids)] != ids:
        raise ValueError("bad input receipt")
    return tokens[len(ids) :]


def smoke(path: Path) -> None:
    """Time synthetic turns only. Do not grade their answers."""
    import torch

    start = monotonic()
    pin = verify(path)
    tok = tokenizer(pin)
    model = model_for(pin)
    print("setup", monotonic() - start, flush=True)
    schema = dict(
        type="function",
        function=dict(
            name="weather",
            description="Read a weather station.",
            parameters=dict(type="object", properties={}),
        ),
    )
    user = [dict(role="user", content="Write a short story about a lighthouse.")]
    tool = [dict(role="user", content="Describe the weather at the lighthouse today.")]
    after = [
        *tool,
        dict(
            role="assistant",
            content="",
            tool_calls=[dict(function=dict(name="weather", arguments={}))],
        ),
        dict(role="tool", content="Windy and clear."),
    ]
    for messages, schemas in [
        (user, []),
        (tool, [schema]),
        (after, [schema]),
        (tool, [schema]),
        (user, []),
    ]:
        _, ids = render(tok, messages, schemas)
        start = monotonic()
        out = generate(model, pin, ids, pin.smoke_cap)
        if not 0 < len(out) <= pin.smoke_cap or (
            len(out) < pin.smoke_cap and out[-1] not in pin.eos
        ):
            raise ValueError("invalid smoke receipt")
        print(
            len(ids),
            len(out),
            round(monotonic() - start, 3),
            torch.mps.driver_allocated_memory(),
            flush=True,
        )
