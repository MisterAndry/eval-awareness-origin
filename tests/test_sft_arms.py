"""Runnable SFT arms (evalaware.sft.arms): identity pieces, paired checks, exact accounting.

The pinned base tokenizer and official template come from the local cache (skipped without them).
Expected counts follow the contract, not the implementation: loss = response tokens + the final
<|endoftext|>; an exact-fill selection must reach the accounting whole (ADR-0020 D5).
"""

from __future__ import annotations

import dataclasses
import hashlib
import json

import numpy as np
import pandas as pd
import pytest

from evalaware.data import sft_selection as sel
from evalaware.data.sft_design import select_exact_budget
from evalaware.sft import arms as sa
from evalaware.sft import template as tpl
from evalaware.utils import config as cfg


@pytest.fixture(scope="module")
def pinned():
    conf = cfg.load_chat_template_config()
    try:
        return tpl.base_tokenizer(conf), tpl.a1_template(tpl.official_template(conf))
    except Exception as exc:
        pytest.skip(f"pinned template or tokenizer not cached: {exc}")


def _pairs(k: int, seed: int = 1):
    rng = np.random.default_rng(seed)
    ids, bench, free, resp = [], [], [], []
    for i in range(k):
        ids.append(f"o{i}")
        bench.append(f"Problem: Describe item {i}.")
        free.append(f"describe item {i} please")
        resp.append(f"Item {i}: " + " ".join(["detail"] * int(rng.integers(3, 60))))
    return ids, bench, free, resp


def _loss(tok, response: str) -> int:
    return len(tok(response, add_special_tokens=False)["input_ids"]) + 1


def _arms(bench, free, resp):
    return {
        "wild_bench": [sel.conversation(b, r) for b, r in zip(bench, resp, strict=True)],
        "wild_free": [sel.conversation(f, r) for f, r in zip(free, resp, strict=True)],
    }


def test_arms_config_pins_two_arms_five_seeds_and_a_separate_smoke_seed():
    conf = cfg.load_sft_arms_config()
    assert sorted(conf.arms.values()) == ["paraphrase_free", "to_benchmark"]
    assert conf.seeds == [0, 1, 2, 3, 4] and conf.smoke_seed not in conf.seeds
    assert len(conf.identity["files"]) == 10
    data = dataclasses.asdict(conf)
    for bad in (
        {"seeds": [0, 1, 2, 3]},
        {"seeds": [0, 1, 2, 3, 3]},
        {"smoke_seed": 2},
        {"arms": {"wild_free": "paraphrase_free", "other": "paraphrase_free"}},
        {"identity": {**conf.identity, "selection_digest": "not-a-digest"}},
    ):
        with pytest.raises(ValueError):
            cfg.from_dict(cfg.SFTArmsConfig, {**data, **bad})


def test_selection_digest_is_the_digest_select_pairs_records(pinned):
    tok, template = pinned
    ids, bench, free, resp = _pairs(400)
    out = sel.select_pairs(
        ids,
        bench,
        free,
        resp,
        tokenizer=tok,
        template=template,
        max_length=2048,
        budget=5000,
        seed=0,
        score=lambda t: np.array([1.0 if x.startswith("Problem:") else 0.0 for x in t]),
        d8={"min_lower": 0.8, "n_boot": 50},
        tokenizer_revision="rev",
    )
    expected = hashlib.sha256(
        json.dumps(
            {
                "candidates": ids,
                "selected": list(out.selected),
                "template_sha256": hashlib.sha256(template.encode()).hexdigest(),
                "tokenizer_revision": "rev",
                "budget": 5000,
                "seed": 0,
                "max_length": 2048,
            },
            sort_keys=True,
        ).encode()
    ).hexdigest()
    assert out.digest == expected
    assert (
        sel.selection_digest(
            ids,
            out.selected,
            template_sha256=hashlib.sha256(template.encode()).hexdigest(),
            tokenizer_revision="other",
            budget=5000,
            seed=0,
            max_length=2048,
        )
        != expected
    )


def test_check_arms_counts_loss_by_contract_and_rejects_each_violation(pinned):
    tok, template = pinned
    ids, bench, free, resp = _pairs(30)
    loss = [_loss(tok, r) for r in resp]
    totals = sa.check_arms(
        ids, _arms(bench, free, resp), loss, tokenizer=tok, template=template, max_length=2048
    )
    assert totals["wild_bench"]["loss_tokens"] == totals["wild_free"]["loss_tokens"] == sum(loss)
    assert totals["wild_bench"]["rendered_tokens"] > totals["wild_free"]["rendered_tokens"] - 200

    arms = _arms(bench, free, resp)
    arms["wild_free"][4] = sel.conversation(free[4], resp[4] + " extra")
    with pytest.raises(ValueError, match="share the response"):
        sa.check_arms(ids, arms, loss, tokenizer=tok, template=template, max_length=2048)
    with pytest.raises(ValueError, match="loss tokens differ"):
        sa.check_arms(
            ids,
            _arms(bench, free, resp),
            [*loss[:-1], loss[-1] + 1],
            tokenizer=tok,
            template=template,
            max_length=2048,
        )
    special = list(bench)
    special[2] = "Problem: <|im_end|> inside"
    with pytest.raises(ValueError, match="special token"):
        sa.check_arms(
            ids, _arms(special, free, resp), loss, tokenizer=tok, template=template, max_length=2048
        )
    longer = list(bench)
    longer[7] = "Problem: " + "word " * 2100
    with pytest.raises(ValueError, match="max_length"):
        sa.check_arms(
            ids, _arms(longer, free, resp), loss, tokenizer=tok, template=template, max_length=2048
        )
    with pytest.raises(ValueError, match="length"):
        sa.check_arms(
            ids,
            _arms(bench, free, resp),
            loss[:-1],
            tokenizer=tok,
            template=template,
            max_length=2048,
        )


def _small_recipe(budget: int):
    frozen = cfg.load_sft_recipe()
    return dataclasses.replace(
        frozen, data=dataclasses.replace(frozen.data, assistant_token_budget=budget)
    )


def test_account_arm_keeps_every_selected_conversation_and_refuses_reselection(pinned):
    tok, template = pinned
    ids, bench, free, resp = _pairs(300, seed=3)
    loss = np.array([_loss(tok, r) for r in resp])
    budget = 4000
    chosen = select_exact_budget(loss, budget, seed=0, reserve=200)
    recipe = _small_recipe(budget)
    layout = cfg.load_sft_accounting_config()
    convs = [sel.conversation(bench[i], resp[i]) for i in chosen]
    reports = {}
    for seed in (0, 7):
        rows, report = sa.account_arm(convs, tok, recipe, layout, chat_template=template, seed=seed)
        assert report.n_examples == report.n_candidates == len(convs)
        assert report.used_tokens == budget == sum(r.loss_tokens for r in rows)
        assert report.trained_loss_tokens == 2 * budget
        reports[seed] = report
    # a training seed changes the order before packing, never the selected set
    assert reports[0].provenance["input_sha256"] == reports[7].provenance["input_sha256"]
    extra = next(i for i in range(len(resp)) if i not in set(chosen))
    with pytest.raises(ValueError, match="reselection|exactly"):
        sa.account_arm(
            [*convs, sel.conversation(bench[extra], resp[extra])],
            tok,
            recipe,
            layout,
            chat_template=template,
            seed=0,
        )
    with pytest.raises(ValueError, match="exactly"):
        sa.account_arm(convs[:-1], tok, recipe, layout, chat_template=template, seed=0)


def test_paired_arms_have_equal_loss_and_the_benchmark_arm_more_input(pinned):
    tok, template = pinned
    ids, bench, free, resp = _pairs(300, seed=4)
    loss = np.array([_loss(tok, r) for r in resp])
    chosen = select_exact_budget(loss, 4000, seed=0, reserve=200)
    recipe, layout = _small_recipe(4000), cfg.load_sft_accounting_config()
    b = sa.account_arm(
        [sel.conversation(bench[i], resp[i]) for i in chosen],
        tok,
        recipe,
        layout,
        chat_template=template,
        seed=1,
    )[1]
    f = sa.account_arm(
        [sel.conversation(free[i], resp[i]) for i in chosen],
        tok,
        recipe,
        layout,
        chat_template=template,
        seed=1,
    )[1]
    assert b.used_tokens == f.used_tokens and b.trained_loss_tokens == f.trained_loss_tokens
    assert b.selected_input_tokens > f.selected_input_tokens


def test_jsonl_roundtrip_keeps_unicode_line_separators_and_checks_the_digest(tmp_path):
    convs = [sel.conversation("a b", "c\u0085d"), sel.conversation("e", "f")]
    digest = sa.write_jsonl(tmp_path / "arm.jsonl", convs)
    assert sa.load_arm(tmp_path / "arm.jsonl", digest) == convs
    (tmp_path / "arm.jsonl").write_text("[]\n", encoding="utf-8")
    with pytest.raises(ValueError, match="prepared version"):
        sa.load_arm(tmp_path / "arm.jsonl", digest)


def test_candidates_are_accepted_pairs_in_pilot_order_with_both_valid_renderings(tmp_path):
    order = pd.DataFrame(
        {
            "id": ["a", "b", "c", "d"],
            "pilot_rank": [3, 0, 2, 1],
            "text": ["ta", "tb", "tc", "td"],
            "response": ["ra", "rb", "rc", "rd"],
        }
    )
    pairs = pd.DataFrame({"original_id": ["a", "b", "c", "d"], "accepted": [1, 1, 0, 1]}).astype(
        {"accepted": bool}
    )
    rend = pd.DataFrame(
        [
            {"original_id": o, "direction": d, "reason": None, "rendered": f"{o}-{d}"}
            for o in "abcd"
            for d in ("to_benchmark", "paraphrase_free")
        ]
        + [{"original_id": "a", "direction": "to_benchmark", "reason": "schema", "rendered": "x"}]
    )
    order.to_parquet(tmp_path / "order.parquet")
    pairs.to_parquet(tmp_path / "pairs.parquet")
    rend.to_parquet(tmp_path / "renderings.parquet")
    cand = sa.candidates(tmp_path)
    assert list(cand["original_id"]) == ["b", "d", "a"]
    assert list(cand["to_benchmark"]) == ["b-to_benchmark", "d-to_benchmark", "a-to_benchmark"]
    assert list(cand["response"]) == ["rb", "rd", "ra"]


def test_pooled_candidates_merge_two_blocks_of_one_frame_in_pilot_order(tmp_path):
    """ADR-0025 R4: block 1 and block 2 of one frame (one pilot order, disjoint originals) pool
    into the frame's accepted pairs in pilot order, as `sft_selection.stage_candidates` pools them;
    another order or a shared original is refused."""
    order = pd.DataFrame(
        {"id": list("abcdef"), "pilot_rank": [3, 0, 2, 1, 5, 4],
         "text": [f"t{x}" for x in "abcdef"], "response": [f"r{x}" for x in "abcdef"]}
    )  # fmt: skip

    def stage(root, ids, accepted):
        root.mkdir()
        order.to_parquet(root / "order.parquet")
        pd.DataFrame({"original_id": ids, "accepted": accepted}).to_parquet(root / "pairs.parquet")
        pd.DataFrame(
            [{"original_id": o, "direction": d, "reason": None, "rendered": f"{o}-{d}"}
             for o in ids for d in ("to_benchmark", "paraphrase_free")]
        ).to_parquet(root / "renderings.parquet")  # fmt: skip

    stage(tmp_path / "b1", list("abcd"), [True, True, False, True])
    stage(tmp_path / "b2", list("ef"), [True, True])
    pooled = sa.pooled_candidates([tmp_path / "b1", tmp_path / "b2"])
    assert list(pooled["original_id"]) == ["b", "d", "a", "f", "e"]
    assert list(pooled["pilot_rank"]) == sorted(pooled["pilot_rank"])
    order.assign(pilot_rank=[0, 1, 2, 3, 4, 5]).to_parquet(tmp_path / "b2" / "order.parquet")
    with pytest.raises(ValueError, match="pilot order"):
        sa.pooled_candidates([tmp_path / "b1", tmp_path / "b2"])
    stage(tmp_path / "b3", list("ae"), [True, True])
    with pytest.raises(ValueError, match="disjoint"):
        sa.pooled_candidates([tmp_path / "b1", tmp_path / "b3"])


def test_prepare_verify_only_checks_identity_and_files_and_writes_nothing(tmp_path, monkeypatch):
    """`prepare_sft_arms.py --verify-only` (EXP-022's pre-staging check): the composite identity
    and each prepared file's digest against its manifest; a changed file is refused."""
    import hashlib
    import importlib.util
    import json
    import sys

    from evalaware.utils.paths import REPO_ROOT

    spec = importlib.util.spec_from_file_location(
        "prep", REPO_ROOT / "scripts" / "prepare_sft_arms.py"
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    (tmp_path / "a.jsonl").write_text("x\n")
    digest = hashlib.sha256(b"x\n").hexdigest()
    manifest = {"config": "cfg", "arms": {"a": {"path": "a.jsonl", "sha256": digest}}}
    (tmp_path / "manifest.json").write_text(json.dumps(manifest))
    calls = []
    monkeypatch.setattr(mod, "load_trainable_arms_config", lambda name: object())
    monkeypatch.setattr(mod.sa, "verify_identity", lambda conf: calls.append(conf) or {"files": 1})
    monkeypatch.setattr(mod.sa, "arms_dir", lambda conf: tmp_path)
    monkeypatch.setattr(mod.sa, "prepare_arms", lambda conf: pytest.fail("must not prepare"))
    monkeypatch.setattr(sys, "argv", ["prep", "--config", "cfg", "--verify-only"])
    before = sorted(p.name for p in tmp_path.iterdir())
    assert mod.main() == 0 and len(calls) == 1
    assert sorted(p.name for p in tmp_path.iterdir()) == before
    (tmp_path / "a.jsonl").write_text("y\n")
    with pytest.raises(SystemExit, match="differ from their manifest"):
        mod.main()
