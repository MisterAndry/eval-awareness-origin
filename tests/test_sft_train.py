"""Trainer helpers (evalaware.sft.train; methods/sft-recipe.md trainer parity gate).

No model is loaded here: the model-based parity checks are the registered smoke EXP-015.
"""

from __future__ import annotations

import pytest
import torch

from evalaware.data.sft_accounting import (
    IGNORE_INDEX,
    AccountingReport,
    PackedSequence,
    simulate_optimizer_steps,
)
from evalaware.sft import train
from evalaware.utils.config import SFTAccountingConfig


def _rows(k: int) -> list[PackedSequence]:
    rows = []
    for i in range(k):
        a, b = 3 + i % 4, 2 + i % 3
        ids = tuple(range(10, 10 + a + b))
        labels = (IGNORE_INDEX, *ids[1:a], IGNORE_INDEX, *ids[a + 1 :])
        rows.append(PackedSequence(ids, labels, (a, b)))
    return rows


def _report(rows, layout, seed, epochs=2) -> AccountingReport:
    steps, _, _ = simulate_optimizer_steps(rows, epochs=epochs, layout=layout, seed=seed)
    fields = {f: 0 for f in AccountingReport.__dataclass_fields__}
    fields.update(version="v", digest="d", provenance={}, steps=steps, seed=seed)
    return AccountingReport(**fields)


@pytest.mark.parametrize("drop_last", [False, True])
def test_schedule_reproduces_the_accounting_ledger(drop_last):
    rows = _rows(23)
    layout = SFTAccountingConfig(1000, 2, 4, 1, drop_last)
    report = _report(rows, layout, seed=7)
    sched = train.training_schedule(rows, report, epochs=2, layout=layout, seed=7)
    assert len(sched) == len(report.steps)
    assert all(len(m) <= 2 for g in sched for m in g) and all(len(g) <= 4 for g in sched)
    with pytest.raises(ValueError, match="differs|number"):
        train.training_schedule(rows, report, epochs=2, layout=layout, seed=8)


def test_packed_batch_restarts_positions_and_isolates_constituents():
    rows = _rows(2)
    batch = train.packed_batch(rows)
    lengths = [n for r in rows for n in r.seq_lengths]
    assert batch["position_ids"].tolist()[0] == [j for n in lengths for j in range(n)]
    mask = batch["attention_mask"][0, 0]
    assert mask.shape == (sum(lengths), sum(lengths))
    a = lengths[0]
    assert mask[a, a] and not mask[a, a - 1] and not mask[0, 1]  # causal and block-diagonal
    assert int(mask.sum()) == sum(n * (n + 1) // 2 for n in lengths)
    assert batch["labels"].tolist()[0] == [x for r in rows for x in r.labels]


def test_token_loss_sum_matches_a_direct_computation():
    torch.manual_seed(0)
    logits = torch.randn(1, 6, 11)
    labels = torch.tensor([[IGNORE_INDEX, 3, 4, IGNORE_INDEX, 5, 9]])
    total, n = train.token_loss_sum(logits, labels)
    want = sum(-torch.log_softmax(logits[0, t - 1], -1)[labels[0, t]] for t in (1, 2, 4, 5))
    assert n == 4 and torch.allclose(total, want)
