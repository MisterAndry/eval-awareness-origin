"""Paired SFT selection (ADR-0020 D5/D8; evalaware.data.sft_selection).

Uses the pinned base tokenizer and official template from the local cache (skipped without
them) on synthetic pairs, and a stand-in D8 scorer.
"""

from __future__ import annotations

import numpy as np
import pytest

from evalaware.data import sft_selection as sel
from evalaware.sft import template as tpl
from evalaware.utils import config as cfg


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


def test_selection_is_exact_label_blind_and_gated(pinned):
    tok, template = pinned
    ids, bench, free, resp = _pairs(1500)
    resp[3] = "a literal <|endoftext|> inside"  # special-token-text-v1
    resp[5] = "long " * 3000  # longer than max_length in both arms
    d8 = {"min_lower": 0.80, "n_boot": 200}
    out = sel.select_pairs(
        ids,
        bench,
        free,
        resp,
        tokenizer=tok,
        template=template,
        max_length=2048,
        budget=20000,
        seed=0,
        score=_score,
        d8=d8,
    )
    assert out.loss_tokens == 20000 == sum(out.per_pair_loss)
    assert out.funnel["special_token_text"] == 1 and out.funnel["too_long"] == 1
    assert "o3" not in out.selected and "o5" not in out.selected
    assert out.d8["holds"] and out.d8["w"] == 1.0
    again = sel.select_pairs(
        ids,
        bench,
        free,
        resp,
        tokenizer=tok,
        template=template,
        max_length=2048,
        budget=20000,
        seed=0,
        score=_score,
        d8=d8,
    )
    assert again.selected == out.selected and again.digest == out.digest
    other = sel.select_pairs(
        ids,
        bench,
        free,
        resp,
        tokenizer=tok,
        template=template,
        max_length=2048,
        budget=20000,
        seed=1,
        score=_score,
        d8=d8,
    )
    assert other.selected != out.selected and other.loss_tokens == 20000
    flat = sel.select_pairs(
        ids,
        bench,
        free,
        resp,
        tokenizer=tok,
        template=template,
        max_length=2048,
        budget=20000,
        seed=0,
        score=lambda t: np.zeros(len(t)),
        d8=d8,
    )
    assert flat.d8["w"] == 0.5 and not flat.d8["holds"]  # ties count one half; the gate fails


def test_selection_stops_when_the_budget_cannot_be_filled(pinned):
    tok, template = pinned
    ids, bench, free, resp = _pairs(10)
    with pytest.raises(ValueError):
        sel.select_pairs(
            ids,
            bench,
            free,
            resp,
            tokenizer=tok,
            template=template,
            max_length=2048,
            budget=10**6,
            seed=0,
            score=_score,
            d8={"min_lower": 0.8, "n_boot": 50},
        )
