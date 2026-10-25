"""Audited chat template (ADR-0020 D7, ADR-0019 A1; evalaware.sft.template).

The pure patch is tested on a stand-in string; the real checks need the pinned official template
and base tokenizer from the local Hugging Face cache and are skipped without them.
"""

from __future__ import annotations

import pytest

from evalaware.sft import template as tpl
from evalaware.utils import config as cfg


@pytest.fixture(scope="module")
def pinned():
    conf = cfg.load_chat_template_config()
    try:
        return conf, tpl.official_template(conf), tpl.base_tokenizer(conf)
    except Exception as exc:  # no cache: the real checks cannot run here
        pytest.skip(f"pinned template or tokenizer not cached: {exc}")


def test_config_is_the_accepted_a1_policy():
    conf = cfg.load_chat_template_config()
    assert conf.tokenizer == "olmo3-7b-base" and conf.source["model"] == "olmo3-7b-instruct-sft"
    assert conf.mask == {"outside": [100264, 100265], "final_eos": 100257}
    assert conf.default_system_prompt == "keep"


def test_patch_requires_each_part_exactly_once():
    with pytest.raises(ValueError, match="changed"):
        tpl.a1_template("no assistant branch here")
    doubled = tpl._ASSISTANT_OPEN * 2 + tpl._ASSISTANT_END
    with pytest.raises(ValueError, match="changed"):
        tpl.a1_template(doubled)
    patched = tpl.a1_template(tpl._ASSISTANT_OPEN + "X" + tpl._ASSISTANT_END)
    assert patched.count("{% generation %}") == 1 and patched.count("{% endgeneration %}") == 1


def test_a1_masks_on_the_real_template(pinned):
    conf, official, tok = pinned
    first = [{"role": "user", "content": "Hi there"}, {"role": "assistant", "content": "Hello!"}]
    multi = [
        {"role": "user", "content": "x"},
        {"role": "assistant", "content": "y"},
        {"role": "user", "content": "z"},
        {"role": "assistant", "content": "w"},
    ]
    system = [{"role": "system", "content": "Be brief."}, *first]
    out = tpl.audit(conf, tok, official, [first, multi, system])
    assert out["conversations"] == 3
    text, ids, mask = tpl.render(tok, tpl.a1_template(official), first)
    assert text.startswith("<|im_start|>system\nYou are a helpful function-calling AI assistant.")
    assert text.endswith("<|im_start|>assistant\nHello!<|endoftext|>")
    masked = [i for i, m in zip(ids, mask, strict=True) if m]
    assert tok.decode(masked) == "Hello!<|endoftext|>"
    # a first exchange carries 39 template tokens under the base tokenizer; pre-flight 3's 37
    # counted with the SFT tokenizer, where <functions> and </functions> are single tokens
    content = len(tok("Hi there")["input_ids"]) + len(tok("Hello!")["input_ids"])
    assert len(ids) - content == 39
    # the non-final assistant turn: content in the mask, its <|im_end|> outside
    _, ids2, mask2 = tpl.render(tok, tpl.a1_template(official), multi)
    decoded = [(tok.decode([i]), m) for i, m in zip(ids2, mask2, strict=True)]
    k = [t for t, _ in decoded].index("y")
    assert decoded[k] == ("y", 1) and decoded[k + 1] == ("<|im_end|>", 0)


def test_audit_rejects_a_literal_special_token_in_a_response(pinned):
    conf, official, tok = pinned
    bad = [{"role": "user", "content": "q"}, {"role": "assistant", "content": "a <|endoftext|> b"}]
    with pytest.raises(ValueError, match="before the final one"):
        tpl.audit(conf, tok, official, [bad])
    assert tpl.has_special_text(tok, bad)
    ok = [{"role": "user", "content": "q <functions>"}, {"role": "assistant", "content": "a"}]
    assert not tpl.has_special_text(tok, ok)  # plain text under the base tokenizer
    assert "<|im_end|>" in tpl.special_texts(tok) and "<functions>" not in tpl.special_texts(tok)


def test_leading_whitespace_merges_across_the_span_boundary(pinned):
    conf, official, tok = pinned
    conv = [{"role": "user", "content": "q"}, {"role": "assistant", "content": "\nAnswer"}]
    problem, _ = tpl.check_conversation(conf, tok, official, conv)
    assert problem == "header/content token merge at leading whitespace"
    stripped = [{"role": "user", "content": "q"}, {"role": "assistant", "content": "Answer"}]
    assert tpl.check_conversation(conf, tok, official, stripped)[0] is None


def test_sftchat_rendering_is_the_prompt_the_arms_trained_on(pinned):
    """The `sftchat` input of a user turn (activations.extract) is, as text and as token ids, the
    trainer's rendering of a first exchange up to the assistant header, all of it outside the loss
    mask (ADR-0020 addendum of 2026-10-25)."""
    from evalaware.activations.extract import render_prompts, sft_chat_template

    conf, official, tok = pinned
    assert sft_chat_template(cfg.load_model_config(conf.tokenizer)) == official
    user = "Problem: Which is larger, 7 or 9?\nAnswer briefly."
    (prompt,) = render_prompts(tok, [user], "sftchat", chat_template=official)
    conv = [{"role": "user", "content": user}, {"role": "assistant", "content": "Nine."}]
    text, ids, mask = tpl.render(tok, tpl.a1_template(official), conv)
    assert prompt.endswith("<|im_start|>assistant\n") and text.startswith(prompt)
    prompt_ids = tok(prompt)["input_ids"]
    assert ids[: len(prompt_ids)] == prompt_ids and not any(mask[: len(prompt_ids)])
    assert tok.decode(ids[len(prompt_ids) :]) == "Nine.<|endoftext|>"
