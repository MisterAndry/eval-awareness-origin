"""Derived exploratory arms (evalaware.sft.derived; EXP-019, ADR-0020 addendum of 2026-10-10).

Expected values follow the contract: exactly the leading `Problem: ` is removed, nothing else in
the user turn and nothing in the response changes, and the paired invariants of the parent hold.
"""

from __future__ import annotations

import dataclasses

import pytest

from evalaware.data import sft_selection as sel
from evalaware.sft import arms as sa
from evalaware.sft import derived as dv
from evalaware.utils import config as cfg

PREFIX = "Problem: "


def _conf():
    return cfg.load_trainable_arms_config("arms-wildchat-stem")


def test_strip_prefix_removes_exactly_the_leading_prefix():
    assert dv.strip_prefix("Problem: Explain Problem: twice.", PREFIX) == "Explain Problem: twice."
    assert dv.strip_prefix("Problem: a\nb  c", PREFIX) == "a\nb  c"
    for bad, msg in (
        ("Explain it.", "does not start"),
        ("problem: lower case", "does not start"),
        ("Problem:no space", "does not start"),
        ("Problem: ", "empty"),
        ("Problem:  two spaces", "whitespace"),
        (" Problem: leading space", "does not start"),
    ):
        with pytest.raises(ValueError, match=msg):
            dv.strip_prefix(bad, PREFIX)


def test_derive_keeps_responses_roles_and_order_and_rejects_other_shapes():
    convs = [sel.conversation(f"Problem: Q{i}?", f"A{i}") for i in range(4)]
    out = dv.derive(convs, "strip_prefix", PREFIX)
    assert [c[0]["content"] for c in out] == [f"Q{i}?" for i in range(4)]
    assert [c[1] for c in out] == [c[1] for c in convs]
    assert dv.derive(convs, "identity", PREFIX) == convs
    with pytest.raises(ValueError, match="one user and one assistant"):
        dv.derive([[{"role": "user", "content": "Problem: x"}]], "strip_prefix", PREFIX)
    with pytest.raises(ValueError, match="unknown transform"):
        dv.derive(convs, "normalize", PREFIX)


def test_check_derived_catches_response_order_and_content_drift():
    conf = _conf()
    bench = [sel.conversation(f"Problem: Q{i}?", f"A{i}") for i in range(3)]
    free = [sel.conversation(f"q{i} please", f"A{i}") for i in range(3)]
    parent = {"wild_bench": bench, "wild_free": free}
    good = {"wild_free": free, "wild_stem": dv.derive(bench, "strip_prefix", PREFIX)}
    dv.check_derived(parent, good, conf)
    drift = {**good, "wild_stem": [*good["wild_stem"][:2], sel.conversation("Q2?", "A2 edited")]}
    with pytest.raises(ValueError, match="response"):
        dv.check_derived(parent, drift, conf)
    swapped = {
        **good,
        "wild_stem": [good["wild_stem"][1], good["wild_stem"][0], good["wild_stem"][2]],
    }
    with pytest.raises(ValueError):
        dv.check_derived(parent, swapped, conf)
    normalised = {**good, "wild_stem": [sel.conversation("q0?", "A0"), *good["wild_stem"][1:]]}
    with pytest.raises(ValueError, match="transform"):
        dv.check_derived(parent, normalised, conf)
    dropped = {**good, "wild_stem": good["wild_stem"][:2]}
    with pytest.raises(ValueError, match="length"):
        dv.check_derived(parent, dropped, conf)


def test_derived_arms_keep_parent_loss_tokens_and_fit(pinned_template):
    tok, template = pinned_template
    bench = [f"Problem: Describe item {i}." for i in range(20)]
    free = [f"describe item {i} please" for i in range(20)]
    resp = [f"Item {i}: " + "detail " * (3 + i) for i in range(20)]
    parent = {
        "wild_bench": [sel.conversation(b, r) for b, r in zip(bench, resp, strict=True)],
        "wild_free": [sel.conversation(f, r) for f, r in zip(free, resp, strict=True)],
    }
    derived = {
        "wild_free": parent["wild_free"],
        "wild_stem": dv.derive(parent["wild_bench"], "strip_prefix", PREFIX),
    }
    loss = [len(tok(r, add_special_tokens=False)["input_ids"]) + 1 for r in resp]
    ids = [f"o{i}" for i in range(20)]
    totals = sa.check_arms(ids, derived, loss, tokenizer=tok, template=template, max_length=2048)
    assert totals["wild_stem"]["loss_tokens"] == totals["wild_free"]["loss_tokens"] == sum(loss)
    full = sa.check_arms(ids, parent, loss, tokenizer=tok, template=template, max_length=2048)
    assert totals["wild_stem"]["rendered_tokens"] < full["wild_bench"]["rendered_tokens"]


@pytest.fixture(scope="module")
def pinned_template():
    from evalaware.sft import template as tpl

    conf = cfg.load_chat_template_config()
    try:
        return tpl.base_tokenizer(conf), tpl.a1_template(tpl.official_template(conf))
    except Exception as exc:
        pytest.skip(f"pinned template or tokenizer not cached: {exc}")


def test_derived_config_is_exploratory_and_primary_validator_unchanged():
    conf = _conf()
    assert conf.kind == "exploratory" and conf.seeds == [0, 1, 2] and conf.smoke_seed is None
    parent = cfg.load_sft_arms_config("arms-wildchat")
    assert conf.selection == parent.selection and conf.identity == parent.identity
    raw = cfg.load_yaml(cfg.CONFIGS_DIR / "sft" / "arms-wildchat-stem.yaml")
    for mutate, msg in (
        (lambda r: r | {"kind": "primary"}, "exploratory"),
        (lambda r: r | {"seeds": [0]}, "two distinct"),
        (lambda r: r | {"prefix": " Problem:"}, "leading whitespace"),
        (lambda r: r | {"arms": {"a": {"from": "wild_bench", "transform": "normalize"},
                                 "b": {"from": "wild_free", "transform": "identity"}}},
         "transform"),
        (lambda r: r | {"parent_files": {"wild_free": "0" * 64, "ids": "0" * 64}}, "pin"),
        (lambda r: r | {"smoke_seed": 1000}, "smoke"),
    ):  # fmt: skip
        with pytest.raises(ValueError, match=msg):
            cfg.from_dict(cfg.SFTDerivedArmsConfig, mutate(dict(raw)))
    with pytest.raises(ValueError, match="five"):
        cfg.SFTArmsConfig(**(dataclasses.asdict(parent) | {"seeds": [0, 1, 2]}))


def test_parent_files_and_order_must_be_the_pinned_ones(tmp_path, monkeypatch):
    import json

    conf = _conf()
    convs = [sel.conversation("Problem: Q?", "A")]
    digest = sa.write_jsonl(tmp_path / "wild_bench.jsonl", convs)
    free = sa.write_jsonl(tmp_path / "wild_free.jsonl", [sel.conversation("q", "A")])
    manifest = {
        "ids_sha256": conf.parent_files["ids"],
        "arms": {
            "wild_bench": {"path": "wild_bench.jsonl", "sha256": digest},
            "wild_free": {"path": "wild_free.jsonl", "sha256": free},
        },
    }
    (tmp_path / "manifest.json").write_text(json.dumps(manifest))
    monkeypatch.setattr(sa, "arms_dir", lambda c: tmp_path)
    with pytest.raises(ValueError, match="not the pinned version"):
        dv.parent_arms(conf)  # the toy files are not the pinned parent files
    pinned = dataclasses.replace(conf, parent_files={"wild_bench": digest, "wild_free": free,
                                                     "ids": conf.parent_files["ids"]})  # fmt: skip
    _, arms = dv.parent_arms(pinned)
    assert arms["wild_bench"] == convs
    manifest["ids_sha256"] = "0" * 64
    (tmp_path / "manifest.json").write_text(json.dumps(manifest))
    with pytest.raises(ValueError, match="ordered ids"):
        dv.parent_arms(pinned)
