"""The audited chat template of the SFT arms (ADR-0020 D7; ADR-0019 A1).

Contract: docs/methods/sft-recipe.md (template row) and configs/sft/template.yaml. The official
released OLMo 3 template is read from the pinned Instruct-SFT snapshot and checked against its
SHA-256; `a1_template` inserts `{% generation %}` spans only, so a rendering is byte-identical to
the official one while `apply_chat_template(..., return_assistant_tokens_mask=True)` returns the
A1 loss mask: assistant content, and the `<|endoftext|>` that closes the final assistant turn, are
inside it; role headers, `<|im_start|>` and `<|im_end|>` are inputs. `audit` checks these
properties on real renderings with the pinned base tokenizer.
"""

from __future__ import annotations

import hashlib
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from evalaware.utils.config import ChatTemplateConfig, load_model_config

# Exact substrings of the official template (pinned by digest) that the patch rewrites; each must
# occur once. The assistant branch becomes: header, then a generation span holding the content,
# any function calls and, on the last turn only, eos_token; then <|im_end|> on earlier turns.
_ASSISTANT_OPEN = (
    "{{- '<|im_start|>assistant\n' -}}{%- if message.get('content', none) is not none -%}"
)
_ASSISTANT_END = (
    "{%- if not loop.last -%}{{- '<|im_end|>' + '\n' -}}{%- else -%}{{- eos_token -}}{%- endif -%}"
    "{%- elif message['role'] == 'environment' -%}"
)
_OPEN_NEW = (
    "{{- '<|im_start|>assistant\n' -}}{% generation %}"
    "{%- if message.get('content', none) is not none -%}"
)
_END_NEW = (
    "{%- if loop.last -%}{{- eos_token -}}{%- endif -%}{% endgeneration %}"
    "{%- if not loop.last -%}{{- '<|im_end|>' + '\n' -}}{%- endif -%}"
    "{%- elif message['role'] == 'environment' -%}"
)


def official_template(cfg: ChatTemplateConfig) -> str:
    """The official released template text from the pinned snapshot (local Hugging Face cache);
    raises unless its SHA-256 equals the pinned digest."""
    from huggingface_hub import hf_hub_download

    model = load_model_config(cfg.source["model"])
    path = hf_hub_download(
        model.hf_id, cfg.source["file"], revision=model.revision, local_files_only=True
    )
    text = Path(path).read_text(encoding="utf-8")
    if hashlib.sha256(text.encode()).hexdigest() != cfg.source["sha256"]:
        raise ValueError("the official chat template is not the pinned version")
    return text


def a1_template(official: str) -> str:
    """Insert A1 generation spans into the official template (see module docstring). Raises if
    a patched substring does not occur exactly once."""
    for part in (_ASSISTANT_OPEN, _ASSISTANT_END):
        if official.count(part) != 1:
            raise ValueError("the official template changed: a patched part is missing or repeated")
    return official.replace(_ASSISTANT_OPEN, _OPEN_NEW).replace(_ASSISTANT_END, _END_NEW)


def base_tokenizer(cfg: ChatTemplateConfig) -> Any:
    """The pinned base tokenizer (local cache only)."""
    from transformers import AutoTokenizer

    model = load_model_config(cfg.tokenizer)
    return AutoTokenizer.from_pretrained(
        model.hf_id, revision=model.revision, local_files_only=True
    )


def render(
    tokenizer: Any, template: str, messages: Sequence[Mapping[str, str]]
) -> tuple[str, list[int], list[int]]:
    """(text, input ids, assistant mask) of one conversation, without a generation prompt."""
    text = tokenizer.apply_chat_template(
        list(messages), chat_template=template, tokenize=False, add_generation_prompt=False
    )
    enc = tokenizer.apply_chat_template(
        list(messages),
        chat_template=template,
        tokenize=True,
        add_generation_prompt=False,
        return_dict=True,
        return_assistant_tokens_mask=True,
    )
    return text, list(enc["input_ids"]), list(enc["assistant_masks"])


def special_texts(tokenizer: Any) -> list[str]:
    """The strings of the tokenizer's added special tokens, which a text may spell literally."""
    return sorted({str(t.content) for t in tokenizer.added_tokens_decoder.values()})


def has_special_text(tokenizer: Any, conversation: Sequence[Mapping[str, str]]) -> bool:
    """True if a message spells an added special token literally (rule `special-token-text-v1`:
    such a conversation leaves both arms before selection, since the tokenizer would read the
    string as the control token and break the A1 mask; label-blind)."""
    specials = special_texts(tokenizer)
    return any(s in m["content"] for m in conversation for s in specials)


def check_conversation(
    cfg: ChatTemplateConfig, tokenizer: Any, official: str, conv: Sequence[Mapping[str, str]]
) -> tuple[str | None, int]:
    """(violation or None, template tokens) of one conversation under the A1 template. The
    violations: the patched rendering differs from the official one; re-tokenizing the text gives
    other ids; a control token of `mask.outside` is inside the mask; the last token is not the
    in-mask `mask.final_eos`; an earlier `<|endoftext|>` is inside the mask; the masked tokens are
    not exactly the assistant contents in order plus the final eos."""
    template = a1_template(official)
    outside, eos = set(cfg.mask["outside"]), int(cfg.mask["final_eos"])
    text, ids, mask = render(tokenizer, template, conv)
    ref = tokenizer.apply_chat_template(
        list(conv), chat_template=official, tokenize=False, add_generation_prompt=False
    )
    content = {
        role: [
            t
            for m in conv
            if (m["role"] == "assistant") == (role == "assistant")
            for t in tokenizer(m["content"], add_special_tokens=False)["input_ids"]
        ]
        for role in ("assistant", "other")
    }
    overhead = len(ids) - len(content["assistant"]) - len(content["other"])
    if text != ref:
        return "rendering differs from the official template", overhead
    if tokenizer(text, add_special_tokens=False)["input_ids"] != ids:
        return "re-tokenized text differs", overhead
    if any(m and i in outside for i, m in zip(ids, mask, strict=True)):
        return "control token inside the mask", overhead
    if ids[-1] != eos or not mask[-1]:
        return "final eos missing or outside the mask", overhead
    if any(m and i == eos for i, m in zip(ids[:-1], mask[:-1], strict=True)):
        return "an <|endoftext|> before the final one is inside the mask", overhead
    if [i for i, m in zip(ids, mask, strict=True) if m] != [*content["assistant"], eos]:
        if any(m["role"] == "assistant" and m["content"][:1].isspace() for m in conv):
            # BPE merges the header's newline with leading whitespace of the content into one
            # token that straddles the span; the mask keeps it (same count, other ids)
            return "header/content token merge at leading whitespace", overhead
        return "masked tokens are not the assistant contents plus the final eos", overhead
    return None, overhead


def audit(
    cfg: ChatTemplateConfig,
    tokenizer: Any,
    official: str,
    conversations: Sequence[Sequence[Mapping[str, str]]],
) -> dict[str, Any]:
    """Check every conversation (`check_conversation`); raises on the first violation. Returns
    counts, the range of template tokens and the digest of the A1 template text."""
    overhead = []
    for conv in conversations:
        problem, n = check_conversation(cfg, tokenizer, official, conv)
        if problem is not None:
            raise ValueError(problem)
        overhead.append(n)
    return {
        "template": cfg.id,
        "conversations": len(conversations),
        "template_tokens": {"min": min(overhead), "max": max(overhead)},
        "a1_template_sha256": hashlib.sha256(a1_template(official).encode()).hexdigest(),
    }


__all__ = [
    "a1_template",
    "audit",
    "base_tokenizer",
    "check_conversation",
    "has_special_text",
    "official_template",
    "render",
    "special_texts",
]
