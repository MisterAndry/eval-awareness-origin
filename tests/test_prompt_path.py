"""ADR-0040 graph invariants with synthetic rows; no model weights or scientific data."""

from __future__ import annotations

from copy import deepcopy
from dataclasses import replace
from types import SimpleNamespace

import pytest
import torch
from torch.nn import functional

from evalaware.data.sft_accounting import IGNORE_INDEX, PackedSequence
from evalaware.sft.prompt_path import PromptPathBatch, header_boundaries
from evalaware.sft.train import packed_batch, token_loss_sum, train_rows
from evalaware.utils.config import load_prompt_path_config, load_sft_recipe


def _config():
    return replace(load_prompt_path_config(), header_token_ids=[11, 12])


def _row(prompt=(1, 2), answer=(21, 22, 23)):
    ids = (*prompt, 11, 12, *answer)
    return PackedSequence(ids, (IGNORE_INDEX,) * (len(prompt) + 2) + answer, (len(ids),))


def test_config_rejects_changed_cache_policy_or_invalid_ids():
    with pytest.raises(ValueError, match="all layers"):
        replace(_config(), cache_layers="16")
    with pytest.raises(ValueError, match="nonnegative"):
        replace(_config(), header_token_ids=[-1])
    with pytest.raises(ValueError, match="distinct"):
        replace(_config(), seeds=[0, 0])


def test_mask_matches_independent_two_island_oracle_in_packed_microbatch():
    a, b = _row(), _row((3, 4, 5), (24, 25))
    joined = PackedSequence(a.input_ids + b.input_ids, a.labels + b.labels, (7, 7))
    rows = [joined, _row((6,), (26, 27))]
    ref = packed_batch(rows)
    opened = PromptPathBatch(_config(), "open")(rows)
    blocked = PromptPathBatch(_config(), "blocked")(rows)
    assert all(torch.equal(v, opened[k]) for k, v in ref.items())
    assert all(torch.equal(ref[k], blocked[k]) for k in ("input_ids", "labels", "position_ids"))
    # Independent island membership oracle: prefixes and assistant suffixes are distinct.
    lengths, prefixes = (7, 7, 5), (2, 3, 1)
    membership = []
    for i, (length, prefix) in enumerate(zip(lengths, prefixes, strict=True)):
        membership += [(i, "p")] * prefix + [(i, "a")] * (length - prefix)
    mask = blocked["attention_mask"][0, 0]
    for q in range(len(membership)):
        for k in range(len(membership)):
            assert bool(mask[q, k]) == (q >= k and membership[q] == membership[k])


@pytest.mark.parametrize(
    "row",
    [
        PackedSequence((1, 11, 12, 21), (-100, -100, 21, 21), (4,)),  # merged/misaligned
        PackedSequence((1, 11, 12, 21), (-100,) * 4, (4,)),  # no loss
        PackedSequence((1, 11, 12, 21), (-100, -100, -100, 22), (4,)),  # changed target
        PackedSequence((11, 12, 21), (-100, -100, 21), (3,)),  # no prompt
        PackedSequence((1, 11, 12, 11, 12, 21), (-100,) * 5 + (21,), (6,)),  # two headers
        PackedSequence((1, 11, 12, 21, 22), (-100, -100, -100, 21, -100), (5,)),
    ],
)
def test_both_conditions_reject_bad_boundaries(row):
    for condition in ("open", "blocked"):
        with pytest.raises(ValueError):
            PromptPathBatch(_config(), condition)([row])


class _AttentionToy(torch.nn.Module):
    """Two residual SDPA layers to catch indirect header leakage and test the real loop."""

    def __init__(self):
        super().__init__()
        torch.manual_seed(7)
        self.emb = torch.nn.Embedding(40, 8)
        self.head = torch.nn.Linear(8, 40)
        self.inputs = None

    def forward(self, input_ids, attention_mask, position_ids=None, labels=None):
        x = self.emb(input_ids)
        x.retain_grad()
        self.inputs = x
        for _ in range(2):
            q = x.unsqueeze(1)
            x = x + functional.scaled_dot_product_attention(
                q, q, q, attn_mask=attention_mask
            ).squeeze(1)
        return SimpleNamespace(logits=self.head(x))


def test_first_answer_and_all_targets_ignore_replaced_prompt_only_when_blocked():
    model = _AttentionToy()
    outputs = {}
    for condition in ("open", "blocked"):
        outputs[condition] = []
        for prompt in ((1, 2), (3, 4)):
            batch = PromptPathBatch(_config(), condition)([_row(prompt)])
            outputs[condition].append(model(**batch).logits[:, 3:6])
    assert torch.equal(*outputs["blocked"])
    assert not torch.allclose(*outputs["open"])
    for condition in ("open", "blocked"):
        model.zero_grad()
        batch = PromptPathBatch(_config(), condition)([_row()])
        loss, n = token_loss_sum(model(**batch).logits, batch["labels"])
        assert n == 3
        loss.backward()
        prompt_gradient = model.inputs.grad[:, :2].abs().sum()
        assert float(prompt_gradient) == 0 if condition == "blocked" else float(prompt_gradient) > 0


def test_real_training_loop_open_parity_and_identical_target_exposure():
    model = _AttentionToy()
    rows = [_row(), _row((3, 4))]
    schedule = [[[0]], [[1]]]
    kwargs = dict(recipe=load_sft_recipe(), device="cpu", autocast_bf16=False)
    default = train_rows(deepcopy(model), rows, schedule, **kwargs)
    opened = train_rows(
        deepcopy(model), rows, schedule, **kwargs, batch_builder=PromptPathBatch(_config(), "open")
    )
    blocked = train_rows(
        deepcopy(model),
        rows,
        schedule,
        **kwargs,
        batch_builder=PromptPathBatch(_config(), "blocked"),
    )
    assert default == opened
    assert [r["loss_tokens"] for r in default] == [r["loss_tokens"] for r in blocked] == [3, 3]
    assert [r["lr"] for r in default] == [r["lr"] for r in blocked]
    assert all(torch.isfinite(torch.tensor(r["loss"])) for r in blocked)


def test_boundary_coordinates_cover_multiple_rows():
    assert header_boundaries([_row(), _row((3,))], [11, 12]) == ((0, 2, 7), (7, 8, 13))
