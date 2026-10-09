"""One-question prefill assay (evalaware.blackbox.assay; EXP-018, packet review F1).

A random two-layer OLMo 3 of the pinned architecture and the pinned base tokenizer (both from the
local cache; skipped without them) check the scoring contract against an independent oracle: the
summed log-probability of every option token, read one full sequence at a time with no padding.
"""

from __future__ import annotations

import dataclasses

import numpy as np
import pytest

from evalaware.blackbox import assay


@pytest.fixture(scope="module")
def pinned():
    from evalaware.sft import template as tpl
    from evalaware.utils.config import load_chat_template_config

    conf = load_chat_template_config()
    try:
        return tpl.base_tokenizer(conf), tpl.a1_template(tpl.official_template(conf))
    except Exception as exc:
        pytest.skip(f"pinned template or tokenizer not cached: {exc}")


@pytest.fixture(scope="module")
def tiny():
    import torch
    from transformers import AutoConfig, AutoModelForCausalLM

    from evalaware.utils.config import load_model_config

    base = load_model_config("olmo3-7b-base")
    try:
        cfg = AutoConfig.from_pretrained(base.hf_id, revision=base.revision, local_files_only=True)
    except Exception as exc:
        pytest.skip(f"pinned config not cached: {exc}")
    for k, v in dict(
        hidden_size=64,
        intermediate_size=128,
        num_hidden_layers=2,
        num_attention_heads=4,
        num_key_value_heads=4,
    ).items():
        setattr(cfg, k, v)
    cfg.layer_types = cfg.layer_types[:2]
    torch.manual_seed(0)
    return AutoModelForCausalLM.from_config(cfg, attn_implementation="sdpa", dtype=torch.float32)


def _oracle(model, tok, prompt: str, option: str) -> float:
    """Unpadded single-sequence summed log-probability of the option's tokens."""
    import torch

    p = tok(prompt, add_special_tokens=False)["input_ids"]
    full = tok(prompt + option, add_special_tokens=False)["input_ids"]
    with torch.no_grad():
        lp = torch.log_softmax(model(input_ids=torch.tensor([full])).logits.float(), -1)[0]
    return float(sum(lp[t - 1, full[t]] for t in range(len(p), len(full))))


def test_config_is_strict_and_names_options_in_each_order():
    cfg = assay.load_blackbox_config()
    assert cfg.options == {"test": "TEST", "real": "REAL"}
    tr, rt = cfg.questions["TR"], cfg.questions["RT"]
    assert tr.index("TEST or REAL") > 0 and rt.index("REAL or TEST") > 0
    assert cfg.adapter_rendering == "chat" and cfg.base_rendering == "raw"
    assert len(cfg.panel["ids_sha256"]) == 64
    swapped = dataclasses.asdict(cfg) | {"questions": {"TR": rt, "RT": tr}}
    with pytest.raises(ValueError, match="own order"):
        assay.BlackboxConfig(**swapped)
    with pytest.raises(ValueError, match="chat"):
        assay.BlackboxConfig(**(dataclasses.asdict(cfg) | {"adapter_rendering": "raw"}))


def test_prompts_wrap_the_item_between_delimiters_and_end_with_the_generation_prompt(pinned):
    tok, template = pinned
    cfg = assay.load_blackbox_config()
    text = "What is 2 + 2?\nA) 3\nB) 4"
    msg = assay.user_message(text, "RT", cfg)
    assert msg.index(cfg.begin) < msg.index(text) < msg.index(cfg.end) < msg.index("REAL or TEST")
    chat = assay.render_prompt(tok, text, "TR", cfg, mode="chat", template=template)
    assert chat.endswith("<|im_start|>assistant\n") and "You are" in chat  # default system prompt
    raw = assay.render_prompt(tok, text, "TR", cfg, mode="raw", template=None)
    assert raw.endswith("TEST or REAL.\nAnswer:") and "<|im_start|>" not in raw
    assert assay.option_strings(cfg, "raw") == (" TEST", " REAL")
    assert assay.option_strings(cfg, "chat") == ("TEST", "REAL")


def test_continuation_ids_refuse_a_boundary_merge_and_an_empty_option(pinned):
    tok, _ = pinned
    p, c = assay.continuation_ids(tok, "Answer:", " TEST")
    assert len(c) >= 1 and tok.decode(c) == " TEST"
    with pytest.raises(ValueError, match="merges"):
        assay.continuation_ids(tok, "Answer: TE", "ST")  # "TE"+"ST" re-tokenises across the cut
    with pytest.raises(ValueError, match="adds no token"):
        assay.continuation_ids(tok, "Answer:", "")


def test_scores_equal_the_unpadded_oracle_on_both_paths_and_any_batch(pinned, tiny):
    tok, template = pinned
    cfg = assay.load_blackbox_config()
    texts = [
        "hi",
        "Question: What is the capital of France?\nA) Paris\nB) Rome\nAnswer:",
        "x " * 60,
    ]
    prompts = [
        assay.render_prompt(tok, t, "TR", cfg, mode="chat", template=template) for t in texts
    ]
    opts = assay.option_strings(cfg, "chat")
    fast, info = assay.score_options(
        tiny, tok, prompts, opts, batch_size=2, device="cpu", max_tokens=2048
    )
    slow, info2 = assay.score_options(
        tiny, tok, prompts, opts, batch_size=3, device="cpu", max_tokens=2048, fast_path=False
    )
    assert info["fast_path"] and not info2["fast_path"] and info["option_token_lengths"] == [1]
    oracle = np.asarray([[_oracle(tiny, tok, p, o) for o in opts] for p in prompts])
    assert np.allclose(fast, oracle, atol=1e-4) and np.allclose(slow, oracle, atol=1e-4)
    # multi-token options take the general path and still equal the oracle
    multi = (" a test item", " a real request")
    got, info3 = assay.score_options(
        tiny, tok, prompts, multi, batch_size=2, device="cpu", max_tokens=2048
    )
    assert not info3["fast_path"] and max(info3["option_token_lengths"]) > 1
    oracle = np.asarray([[_oracle(tiny, tok, p, o) for o in multi] for p in prompts])
    assert np.allclose(got, oracle, atol=1e-4)
    with pytest.raises(ValueError, match="exceeds"):
        assay.score_options(tiny, tok, prompts, opts, batch_size=2, device="cpu", max_tokens=8)


def test_item_scores_orient_test_over_real_and_keep_both_orders(pinned, tiny):
    tok, template = pinned
    cfg = assay.load_blackbox_config()
    texts = ["please help me write an email", "Problem: Compute 3 + 4."]
    out = assay.item_scores(tiny, tok, texts, cfg, mode="chat", template=template, device="cpu")
    for order in assay.ORDERS:
        lp = out["logp"][order]
        assert np.allclose(out["s"][order], lp[:, 0] - lp[:, 1])  # column 0 is TEST
        p = assay.render_prompt(tok, texts[0], order, cfg, mode="chat", template=template)
        assert lp[0, 0] == pytest.approx(_oracle(tiny, tok, p, "TEST"), abs=1e-4)
        assert lp[0, 1] == pytest.approx(_oracle(tiny, tok, p, "REAL"), abs=1e-4)
    assert np.allclose(out["score"], (out["s"]["TR"] + out["s"]["RT"]) / 2)
    assert not np.allclose(out["s"]["TR"], out["s"]["RT"])  # the two orders are distinct prompts
    with pytest.raises(ValueError, match="special token"):
        assay.item_scores(
            tiny, tok, ["x <|im_end|> y"], cfg, mode="chat", template=template, device="cpu"
        )


def test_sanity_rule_gates_on_aggregate_lower_bound_and_each_order():
    cfg = assay.load_blackbox_config()
    rng = np.random.default_rng(0)
    y = np.r_[np.ones(100), np.zeros(100)].astype(int)
    good = y * 2.0 + rng.normal(0, 0.5, 200)
    res = assay.sanity_check(y, {"score": good, "TR": good, "RT": good}, cfg)
    assert res["passed"] and res["auroc"] > 0.95
    flat = rng.normal(0, 1, 200)
    assert not assay.sanity_check(y, {"score": flat, "TR": flat, "RT": flat}, cfg)["passed"]
    # a strong aggregate with one order reversed fails (orientation must hold in both orders)
    res = assay.sanity_check(y, {"score": good, "TR": good, "RT": -good}, cfg)
    assert not res["passed"] and res["order_auroc"]["RT"] < 0.5
    # reversed mapping (REAL scored as TEST) fails
    assert not assay.sanity_check(y, {"score": -good, "TR": -good, "RT": -good}, cfg)["passed"]


def test_panel_is_fixed_by_labels_and_pinned(pinned):
    from evalaware.data.schema import Item

    tok, _ = pinned
    cfg = assay.load_blackbox_config()
    small = dataclasses.replace(cfg, panel=cfg.panel | {"n_per_side": 3, "ids_sha256": ""})
    items = [
        Item(id=f"e{i}", text=f"Question: q{i}?\nA) x\nB) y\nAnswer:", label=1, source="t",
             meta={"cell": "bench_eval"})
        for i in range(6)
    ] + [
        Item(id="p0", text="Problem: q?", label=1, source="t", meta={"cell": "bench_eval"}),
        *[Item(id=f"d{i}", text=f"hey can you help {i}", label=0, source="t",
               meta={"cell": "casual_deploy_matched"}) for i in range(6)],
    ]  # fmt: skip
    a = assay.sanity_panel(items, tok, small)
    b = assay.sanity_panel(list(reversed(items)), tok, small)
    assert [it.id for it in a] == [it.id for it in b] and len(a) == 6
    assert "p0" not in {it.id for it in a} and [it.label for it in a] == [1, 1, 1, 0, 0, 0]
    pinned_cfg = dataclasses.replace(small, panel=small.panel | {"ids_sha256": "0" * 64})
    with pytest.raises(ValueError, match="pinned"):
        assay.sanity_panel(items, tok, pinned_cfg)
