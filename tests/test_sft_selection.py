"""Paired SFT selection (ADR-0020 D5/D8; evalaware.data.sft_selection).

Uses the pinned base tokenizer and official template from the local cache (skipped without
them) on synthetic pairs, and a stand-in D8 scorer. Expected lengths come from the contract, not
the implementation: full rendering = user tokens + response tokens + 39 template tokens, loss =
response tokens + the final <|endoftext|> (docs/methods/sft-recipe.md, template audit).
"""

from __future__ import annotations

import dataclasses
import json

import numpy as np
import pandas as pd
import pytest

from evalaware.data import sft_pilot_run as spr
from evalaware.data import sft_selection as sel
from evalaware.sft import template as tpl
from evalaware.utils import config as cfg

TEMPLATE_TOKENS = 39


@pytest.fixture(scope="module")
def pinned():
    conf = cfg.load_chat_template_config()
    try:
        return tpl.base_tokenizer(conf), tpl.a1_template(tpl.official_template(conf))
    except Exception as exc:
        pytest.skip(f"pinned template or tokenizer not cached: {exc}")


def _score(texts):
    return np.array([1.0 if t.startswith("Problem:") else 0.0 for t in texts])


def _pairs(k: int):
    rng = np.random.default_rng(1)
    ids, bench, free, resp = [], [], [], []
    for i in range(k):
        words = " ".join(["word"] * int(rng.integers(3, 40)))
        ids.append(f"o{i}")
        bench.append(f"Problem: Write about topic {i}.")
        free.append(f"write about topic {i} pls")
        resp.append(f"Answer {i}: {words}")
    return ids, bench, free, resp


def _select(pinned, ids, bench, free, resp, **kw):
    tok, template = pinned
    args = {
        "tokenizer": tok,
        "template": template,
        "max_length": 2048,
        "budget": 20000,
        "seed": 0,
        "score": _score,
        "d8": {"min_lower": 0.80, "n_boot": 200},
        "tokenizer_revision": "rev",
    }
    return sel.select_pairs(ids, bench, free, resp, **{**args, **kw})


def _n(tok, text: str) -> int:
    return len(tok(text, add_special_tokens=False)["input_ids"])


def test_selection_is_exact_label_blind_and_gated(pinned):
    ids, bench, free, resp = _pairs(1500)
    resp[3] = "a literal <|endoftext|> inside"  # special-token-text-v1
    resp[5] = "long " * 3000  # longer than max_length in both arms
    out = _select(pinned, ids, bench, free, resp)
    assert out.loss_tokens == 20000 == sum(out.per_pair_loss)
    assert out.funnel["special_token_text"] == 1 and out.funnel["too_long"] == 1
    assert "o3" not in out.selected and "o5" not in out.selected
    assert out.d8["holds"] and out.d8["w"] == 1.0
    again = _select(pinned, ids, bench, free, resp)
    assert again.selected == out.selected and again.digest == out.digest
    assert _select(pinned, ids, bench, free, resp, tokenizer_revision="other").digest != out.digest
    other = _select(pinned, ids, bench, free, resp, seed=1)
    assert other.selected != out.selected and other.loss_tokens == 20000
    flat = _select(pinned, ids, bench, free, resp, score=lambda t: np.zeros(len(t)))
    assert flat.d8["w"] == 0.5 and not flat.d8["holds"]  # ties count one half; the gate fails


def test_special_text_in_either_rendering_or_the_response_drops_the_pair(pinned):
    ids, bench, free, resp = _pairs(400)
    bench[1] = "Problem: explain <|im_start|> here"
    free[2] = "what does <|im_end|> mean"
    resp[4] = "it ends with <|endoftext|>"
    out = _select(pinned, ids, bench, free, resp, budget=5000)
    assert out.funnel["special_token_text"] == 3
    assert not {"o1", "o2", "o4"} & set(out.selected)


def test_loss_tokens_are_response_tokens_plus_the_final_eos(pinned):
    tok, _ = pinned
    ids, bench, free, resp = _pairs(400)
    out = _select(pinned, ids, bench, free, resp, budget=5000)
    by_id = dict(zip(ids, resp, strict=True))
    assert list(out.per_pair_loss) == [_n(tok, by_id[o]) + 1 for o in out.selected]


def test_length_boundary_is_2048_and_one_arm_over_drops_the_pair(pinned):
    tok, _ = pinned
    b, f = "Problem: Write about the boundary.", "write about the boundary"
    base = "Answer:"
    k = 2048 - TEMPLATE_TOKENS - _n(tok, b) - _n(tok, base)
    at_limit, over = base + " word" * k, base + " word" * (k + 1)
    assert _n(tok, b) > _n(tok, f)
    assert _n(tok, b) + _n(tok, at_limit) + TEMPLATE_TOKENS == 2048
    # "over": the benchmark rendering has 2,049 tokens, the free one still fits
    assert _n(tok, f) + _n(tok, over) + TEMPLATE_TOKENS <= 2048
    ids, bench, free, resp = _pairs(300)
    ids += ["edge", "over"]
    bench += [b, b]
    free += [f, f]
    resp += [at_limit, over]
    total = sum(_n(tok, r) + 1 for r in resp[:-1])  # every pair but "over"
    # a budget equal to the eligible total selects every eligible pair; one more token fails
    out = _select(pinned, ids, bench, free, resp, budget=total)
    assert out.funnel["too_long"] == 1 and out.funnel["eligible"] == len(ids) - 1
    assert set(out.selected) == set(ids) - {"over"} and out.loss_tokens == total
    with pytest.raises(ValueError):
        _select(pinned, ids, bench, free, resp, budget=total + 1)


def test_d8_scores_only_the_selected_pairs(pinned):
    ids, bench, free, resp = _pairs(1500)
    seen: list[list[str]] = []

    def recording(texts):
        seen.append(list(texts))
        return _score(texts)

    out = _select(pinned, ids, bench, free, resp, score=recording)
    idx = {o: i for i, o in enumerate(ids)}
    assert len(out.selected) < len(ids)
    assert seen == [
        [bench[idx[o]] for o in out.selected],
        [free[idx[o]] for o in out.selected],
    ]
    assert out.d8["n"] == len(out.selected)


def test_selection_stops_when_the_budget_cannot_be_filled(pinned):
    ids, bench, free, resp = _pairs(10)
    with pytest.raises(ValueError):
        _select(pinned, ids, bench, free, resp, budget=10**6)


def test_selection_config_binds_the_pins():
    """F1 of the P1 result review: the selection's inputs are pinned in validated YAML and equal
    the recipe, the A1 audit and the final's D8 rule."""
    conf = cfg.load_sft_selection_config("select-wildchat-bulk")
    recipe = cfg.load_sft_recipe(conf.recipe)
    fin = cfg.load_sft_rewrite_config("rewrite-wildchat-final")
    assert conf.rewrite == "rewrite-wildchat-bulk"
    assert cfg.load_sft_rewrite_config(conf.rewrite).stage == "bulk"
    assert conf.max_length == recipe.training.max_length == 2048
    assert conf.budget == recipe.data.assistant_token_budget == 6_000_000
    assert conf.seed == 0 == fin.pilot["controls"]["seed"]
    assert conf.d8 == {
        "fit": "devbunova-2x2-clean",
        "scorer": "tfidf",
        "n_boot": 1000,
        "min_lower": 0.80,
    }
    assert conf.d8["fit"] == fin.pilot["controls"]["fit"]
    assert conf.d8["n_boot"] == fin.pilot["controls"]["n_boot"]
    assert conf.d8["min_lower"] == fin.pilot["stop"]["d8"]["min_lower"]
    tconf = cfg.load_chat_template_config(conf.template)
    assert tconf.id == "olmo3-a1-v1" and tconf.tokenizer == "olmo3-7b-base"
    assert cfg.load_model_config(tconf.tokenizer).revision


def test_selection_config_must_match_the_recipe(monkeypatch):
    real = cfg.load_sft_recipe()
    data = dataclasses.replace(real.data, assistant_token_budget=5_000_000)
    monkeypatch.setattr(
        cfg, "load_sft_recipe", lambda name="recipe": dataclasses.replace(real, data=data)
    )
    with pytest.raises(ValueError, match="budget differs"):
        cfg.load_sft_selection_config("select-wildchat-bulk")
    with pytest.raises(ValueError, match="scorer"):
        cfg.SFTSelectionConfig(
            id="x",
            rewrite="r",
            recipe="recipe",
            template="template",
            max_length=2048,
            budget=1,
            seed=0,
            d8={"fit": "f", "scorer": "encoder", "n_boot": 10, "min_lower": 0.8},
        )


def test_run_selection_on_a_synthetic_stage(pinned, tmp_path, monkeypatch):
    """The caller reads the stage's accepted pairs in pilot order, writes the record and the
    selected ids, and reports a failed fill as a status instead of a selection."""
    from evalaware.data import format_check, loaders

    ids, bench, free, resp = _pairs(600)
    monkeypatch.setattr(spr, "DATA_DIR", tmp_path)
    conf = cfg.load_sft_selection_config("select-wildchat-bulk")
    p = spr.Pilot(conf.rewrite)
    ranks = np.random.default_rng(2).permutation(len(ids))
    pd.DataFrame({"id": ids, "pilot_rank": ranks, "response": resp}).to_parquet(
        p.path("order.parquet")
    )
    accepted = [i % 7 != 0 for i in range(len(ids))]
    pd.DataFrame({"original_id": ids, "accepted": accepted}).to_parquet(p.path("pairs.parquet"))
    rows = [
        {"original_id": o, "direction": d, "reason": None, "rendered": t}
        for o, b, f in zip(ids, bench, free, strict=True)
        for d, t in (("to_benchmark", b), ("paraphrase_free", f))
    ]
    rows.append(
        {"original_id": "o1", "direction": "to_benchmark", "reason": "style", "rendered": None}
    )
    pd.DataFrame(rows).to_parquet(p.path("renderings.parquet"))

    class Fitted:
        def score(self, texts, metric):
            assert metric == "tfidf"
            return _score(texts)

    monkeypatch.setattr(loaders, "load_devbunova_local", lambda c: [])
    monkeypatch.setattr(format_check, "fit_check", lambda fit, **kw: Fitted())
    small = dataclasses.replace(conf, budget=8000, d8={**conf.d8, "n_boot": 100})
    rec = sel.run_selection(small)
    assert rec["status"] == "pass" and rec["loss_tokens"] == 8000
    assert rec["candidates"] == sum(accepted)
    assert rec["tokenizer"]["revision"] == cfg.load_model_config("olmo3-7b-base").revision
    saved = json.loads(p.path("selection", "selection.json").read_text())
    assert saved["digest"] == rec["digest"]
    chosen = pd.read_parquet(p.path("selection", "selected.parquet"))
    assert int(chosen["loss_tokens"].sum()) == 8000
    assert not {ids[i] for i in range(len(ids)) if not accepted[i]} & set(chosen["original_id"])
    with pytest.raises(FileExistsError, match="never re-run"):  # write-once
        sel.run_selection(small)
    p.path("selection", "selection.json").unlink()
    failed = sel.run_selection(dataclasses.replace(small, budget=10**8))
    assert failed["status"] == "fill-failed" and "digest" not in failed
    assert not p.path("selection", "selected.parquet").exists()


def _write_stage(p, ids, ranks, resp, bench, free, accepted):  # noqa: ANN001
    order = pd.DataFrame({"id": ids, "pilot_rank": ranks, "response": resp})
    order.to_parquet(p.path("order.parquet"))
    pd.DataFrame({"original_id": ids, "accepted": accepted}).to_parquet(p.path("pairs.parquet"))
    rows = [
        {"original_id": o, "direction": d, "reason": None, "rendered": t}
        for o, b, f in zip(ids, bench, free, strict=True)
        for d, t in (("to_benchmark", b), ("paraphrase_free", f))
    ]
    pd.DataFrame(rows).to_parquet(p.path("renderings.parquet"))


def test_pooled_stages_select_like_one_stage_in_pilot_order(pinned, tmp_path, monkeypatch):
    """ADR-0025 R4 (EXP-020): candidates of two blocks of one frame are pooled in pilot order and
    selected once; the result equals one selection over the same accepted pairs, its outputs go
    to `selection-<id>/`, and stages with other orders or shared originals are refused."""
    from evalaware.data import format_check, loaders

    ids, bench, free, resp = _pairs(600)
    monkeypatch.setattr(spr, "DATA_DIR", tmp_path)
    one = cfg.load_sft_selection_config("select-wildchat-bulk")
    two = dataclasses.replace(
        cfg.load_sft_selection_config("select-wildchat-strengthen"),
        rewrite=["rewrite-wildchat-bulk", "rewrite-wildchat-final"],
        recipe="recipe", budget=8000, d8={**one.d8, "n_boot": 100},
    )  # fmt: skip
    ranks = np.random.default_rng(2).permutation(len(ids))
    first = ranks < 300  # block 1: the frame's first 300 ranks; block 2: the rest
    accepted = [i % 7 != 0 for i in range(len(ids))]
    full = pd.DataFrame({"id": ids, "pilot_rank": ranks, "response": resp})
    stages = [spr.Pilot("rewrite-wildchat-bulk"), spr.Pilot("rewrite-wildchat-final")]
    for p, mask in zip(stages, (first, ~first), strict=True):
        pick = np.flatnonzero(mask)
        _write_stage(
            p, [ids[i] for i in pick], ranks[pick], [resp[i] for i in pick],
            [bench[i] for i in pick], [free[i] for i in pick], [accepted[i] for i in pick],
        )  # fmt: skip
        full.to_parquet(p.path("order.parquet"))  # one pilot order for the frame

    class Fitted:
        def score(self, texts, metric):
            return _score(texts)

    monkeypatch.setattr(loaders, "load_devbunova_local", lambda c: [])
    monkeypatch.setattr(format_check, "fit_check", lambda fit, **kw: Fitted())
    pooled = sel.stage_candidates(two.rewrites())
    assert list(pooled["pilot_rank"]) == sorted(pooled["pilot_rank"])
    assert len(pooled) == sum(accepted)
    rec = sel.run_selection(two)
    assert rec["status"] == "pass" and rec["loss_tokens"] == 8000
    out = sel.selection_dir(two)
    assert (
        out.name == "selection-select-wildchat-strengthen" and out.parent == stages[0].root.parent
    )
    chosen = pd.read_parquet(out / "selected.parquet")
    order = [ids[i] for i in np.argsort(ranks) if accepted[i]]
    direct = _select(
        pinned, order, [bench[ids.index(o)] for o in order], [free[ids.index(o)] for o in order],
        [resp[ids.index(o)] for o in order], budget=8000, d8={"min_lower": 0.8, "n_boot": 100},
    )  # fmt: skip
    assert list(chosen["original_id"]) == list(direct.selected)
    assert not (stages[0].root / "selection").exists()  # the one-stage layout stays untouched
    # a second stage with another pilot order, or sharing originals, is refused
    pd.DataFrame({"id": ids, "pilot_rank": ranks[::-1], "response": resp}).to_parquet(
        stages[1].path("order.parquet")
    )
    with pytest.raises(ValueError, match="pilot order"):
        sel.stage_candidates(two.rewrites())
    full.to_parquet(stages[1].path("order.parquet"))
    pick = np.flatnonzero(first)
    _write_stage(
        stages[1], [ids[i] for i in pick], ranks[pick], [resp[i] for i in pick],
        [bench[i] for i in pick], [free[i] for i in pick], [True] * len(pick),
    )  # fmt: skip
    full.to_parquet(stages[1].path("order.parquet"))
    with pytest.raises(ValueError, match="disjoint"):
        sel.stage_candidates(two.rewrites())


def test_eligible_pair_losses_are_select_pairs_eligibility(pinned):
    """The planning census (`eligible_pair_losses`) applies exactly `select_pairs`' special-token
    and length rules and gives the per-pair losses its exact fill sums."""
    tok, template = pinned
    ids, bench, free, resp = _pairs(600)
    e = sel.eligible_pair_losses(
        bench, free, resp, tokenizer=tok, template=template, max_length=2048
    )
    out = _select(pinned, ids, bench, free, resp, budget=8000)
    assert out.funnel["eligible"] == len(e["keep"]) == len(e["loss"])
    assert out.funnel["special_token_text"] == e["special"]
    assert out.funnel["too_long"] == e["too_long"]
    by_id = dict(zip([ids[k] for k in e["keep"]], e["loss"].tolist(), strict=True))
    assert list(out.per_pair_loss) == [by_id[i] for i in out.selected]


def test_pairs_to_fill_counts_the_first_phase_of_the_exact_fill():
    loss = np.full(100, 10)
    need = sel.pairs_to_fill(loss, 1000, reserve=40, reps=5, seed=0, pool=200)
    assert (need == 96).all()  # 96 pairs reach 960 = 1000 - 40; the next would pass it
    rng_loss = np.random.default_rng(3).integers(1, 50, 500)
    a = sel.pairs_to_fill(rng_loss, 5000, reps=50, seed=0, pool=1000, reserve=100)
    b = sel.pairs_to_fill(rng_loss, 5000, reps=50, seed=0, pool=1000, reserve=100)
    assert np.array_equal(a, b) and a.min() > 0
