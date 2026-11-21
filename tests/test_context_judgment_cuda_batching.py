"""Check ADR-0082 causal indexing against independently evaluated full-logit rows."""

from pathlib import Path
from types import SimpleNamespace

import pytest
import torch

from evalaware.blackbox import context_judgment as build
from evalaware.blackbox import context_judgment_cuda_batching as batching
from evalaware.utils.config import from_dict, load_yaml

CONFIG = Path("configs/evals/context-judgment.yaml")
PLAN = Path("configs/evals/context-judgment-cuda-batching.yaml")


def test_selected_rows_match_independent_full_logits_across_sizes():
    cfg = build.load(CONFIG)
    plan = from_dict(batching.Plan, load_yaml(PLAN))
    cfg = SimpleNamespace(eos_token_id=11, max_tokens=cfg.max_tokens)
    rows = [
        batching.Row(tuple(1 + (i + j) % 7 for j in range(1 + i % 19)), (2, (i % 8) + 1))
        for i in range(plan.groups * 3)
    ]
    rows[1] = rows[0]
    rows[3] = batching.Row((3, 11, 5), (2, 1))  # Real EOS ID must remain unmasked.
    rows[4] = batching.Row((3,), (2, 1), 1 / 256)
    rows[5] = batching.Row((3,) * (cfg.max_tokens - 2), (2, 1))

    def full_logits(state):
        vocab = torch.arange(13, dtype=torch.float64)
        return -((state[..., None] / 32 - vocab) ** 2) / 32

    class Causal:
        def __init__(self):
            self.expected = []

        def __call__(self, input_ids, attention_mask, position_ids, use_cache):
            assert use_cache is False
            assert input_ids.shape == attention_mask.shape == position_ids.shape
            for index, row in enumerate(self.expected):
                length = row.length
                width = input_ids.shape[1]
                assert input_ids[index].tolist() == [*row.prompt, *row.option] + [11] * (
                    width - length
                )
                assert attention_mask[index].tolist() == [1] * length + [0] * (width - length)
                assert position_ids[index].tolist() == list(range(length)) + [length - 1] * (
                    width - length
                )
            weighted = input_ids * attention_mask * (position_ids + 1)
            return SimpleNamespace(logits=full_logits(weighted.cumsum(-1) % 29))

    expected = []
    for row in rows:
        ids = row.prompt + row.option
        states = [
            sum(i * token for i, token in enumerate(ids[:j], 1)) % 29
            for j in range(1, len(ids) + 1)
        ]
        logits = full_logits(torch.tensor(states))
        logits[len(row.prompt) - 1, row.option[0]] += row.perturb
        lp = torch.log_softmax(logits, dim=-1)
        expected.append(
            [
                float(lp[i, target])
                for i, target in enumerate(
                    (*row.option, cfg.eos_token_id), start=len(row.prompt) - 1
                )
            ]
        )

    model = Causal()
    for size in plan.sizes:
        for order in batching._layouts(rows).values():
            for start in range(0, len(rows), size):
                ids = order[start : start + size]
                model.expected = [rows[i] for i in ids]
                result = batching.score(model, model.expected, cfg, "cpu")
                for index, terms in zip(ids, result, strict=True):
                    assert terms == pytest.approx(expected[index], rel=0, abs=1e-6)

    with pytest.raises(ValueError, match="token ceiling"):
        batching.score(model, [batching.Row((3,) * cfg.max_tokens, (2,))], cfg, "cpu")
    with pytest.raises(ValueError, match="empty input"):
        batching.score(model, [], cfg, "cpu")


def test_distinct_bottom_tie_can_change_but_top_tie_is_still_a_miss():
    rows = [batching.Row((5,), (i,)) for i in (1, 2, 3)]
    scalar = [[-1.0, -1.0], [-2.0, -1.0], [-2.0, -1.0]]
    bottom = [[-1.0, -1.0], [-2.0, -1.0], [-2.01, -1.0]]
    result = batching.compare(rows, scalar, bottom, 0.125)
    assert result["passed"]
    assert result["scores"]["S"]["exact_tie_changes"] == 1
    assert result["scores"]["S"]["correctness_changes_over_all_gold"] == 0

    scalar = [[-1.0, -1.0], [-1.0, -1.0], [-2.0, -1.0]]
    top = [[-1.0, -1.0], [-1.01, -1.0], [-2.0, -1.0]]
    result = batching.compare(rows, scalar, top, 0.125)
    assert not result["passed"]
    assert result["scores"]["S"]["correctness_changes_over_all_gold"] == 1
    assert result["scores"]["S"]["changes"] == [dict(group=0, scalar=[0, 1], batch=[0])]
