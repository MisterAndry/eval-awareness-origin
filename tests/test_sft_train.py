"""Trainer helpers (evalaware.sft.train; methods/sft-recipe.md trainer parity gate).

No model is loaded here: the model-based parity checks are the registered smoke EXP-015.
"""

from __future__ import annotations

import json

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


class _Toy(torch.nn.Module):
    """A tiny causal LM stand-in: embedding then linear head; ignores masks and positions."""

    def __init__(self, vocab: int = 40) -> None:
        super().__init__()
        torch.manual_seed(0)
        self.emb = torch.nn.Embedding(vocab, 8)
        self.head = torch.nn.Linear(8, vocab)

    def forward(self, input_ids, position_ids=None, attention_mask=None):  # noqa: ANN001
        return type("Out", (), {"logits": self.head(self.emb(input_ids))})()


def _recipe(lr: float = 1e-2):
    import dataclasses

    from evalaware.utils.config import load_sft_recipe

    frozen = load_sft_recipe()
    return dataclasses.replace(
        frozen, training=dataclasses.replace(frozen.training, learning_rate=lr)
    )


def test_stop_after_runs_the_full_schedule_prefix_and_times_steps():
    rows = _rows(23)
    layout = SFTAccountingConfig(1000, 2, 4, 1, False)
    report = _report(rows, layout, seed=3)
    sched = train.training_schedule(rows, report, epochs=2, layout=layout, seed=3)
    full = train.train_rows(_Toy(), rows, sched, _recipe(), device="cpu", autocast_bf16=False)
    timer: list[dict[str, float]] = []
    part = train.train_rows(
        _Toy(), rows, sched, _recipe(), device="cpu", autocast_bf16=False, stop_after=2,
        timer=timer,
    )  # fmt: skip
    assert len(full) == len(sched) and len(part) == 2
    assert part == full[:2]  # same model, data and learning rates as the full run's first steps
    assert [t["input_tokens"] for t in timer] == [
        sum(len(rows[i].input_ids) for m in g for i in m) for g in sched[:2]
    ]
    assert timer[0]["seconds"] <= timer[1]["seconds"]


def test_control_token_nll_scores_only_within_constituent_control_targets():
    # one row of two constituents; ids 30/31 play the control tokens (outside the loss mask)
    ids = (5, 30, 6, 31, 7, 30, 8)
    row = PackedSequence(ids, (IGNORE_INDEX,) * 7, (4, 3))
    model = _Toy()
    got = train.control_token_nll(model, [row], [30, 31], device="cpu", autocast_bf16=False)
    with torch.no_grad():
        logits = model(torch.tensor([ids])).logits[0]
    lp = torch.log_softmax(logits, -1)
    # targets inside constituents: 30 at 1 (from 0), 31 at 3 (from 2); 30 at 5 (from 4);
    # position 4 starts the second constituent and is not predicted from position 3
    want = -(lp[0, 30] + lp[2, 31] + lp[4, 30]) / 3
    assert got["positions"] == 3 and abs(got["nll"] - float(want)) < 1e-5


def test_checkpoint_steps_are_quarter_epochs_without_the_final_step():
    epochs = [0] * 61 + [1] * 61
    got = train.checkpoint_steps(epochs, 4)
    assert got == [15, 30, 46, 61, 76, 91, 107]  # round(q * 61 / 4), cumulative; 122 omitted
    assert train.checkpoint_steps(epochs, 0) == []
    assert train.checkpoint_steps([0, 0, 1, 1], 4) == [1, 2, 3]


def test_constituent_losses_split_the_microbatch_loss_by_constituent():
    rows = _rows(3)
    model = _Toy()
    batch = train.packed_batch(rows)
    with torch.no_grad():
        logits = model(batch["input_ids"]).logits
    sums = train.constituent_losses(logits, batch["labels"], [0, 1, 2], rows)
    total, n = train.token_loss_sum(logits, batch["labels"])
    assert len(sums) == 3 and [len(s) for s in sums] == [len(r.seq_lengths) for r in rows]
    assert sum(v for row in sums for v, _ in row) == pytest.approx(float(total), rel=1e-6)
    assert sum(k for row in sums for _, k in row) == n
    # each constituent's tokens equal its own labels after the causal shift
    for row, row_sums in zip(rows, sums, strict=True):
        start = 0
        for length, (_, k) in zip(row.seq_lengths, row_sums, strict=True):
            labels = row.labels[start + 1 : start + length]
            assert k == sum(x != IGNORE_INDEX for x in labels)
            start += length


def test_observers_do_not_change_the_step_log():
    rows = _rows(23)
    layout = SFTAccountingConfig(1000, 2, 4, 1, False)
    report = _report(rows, layout, seed=3)
    sched = train.training_schedule(rows, report, epochs=2, layout=layout, seed=3)
    plain = train.train_rows(_Toy(), rows, sched, _recipe(), device="cpu", autocast_bf16=False)
    seen: list[tuple[int, dict]] = []
    cons: list = []
    observed = train.train_rows(
        _Toy(), rows, sched, _recipe(), device="cpu", autocast_bf16=False,
        on_step=lambda k, r: seen.append((k, r)), constituents=cons,
    )  # fmt: skip
    assert observed == plain
    assert [k for k, _ in seen] == list(range(1, len(sched) + 1))
    assert all(r["loss"] == p["loss"] for (_, r), p in zip(seen, plain, strict=True))
    by_step = {}
    for step, _, _, value, n in cons:
        by_step.setdefault(step, [0.0, 0])
        by_step[step][0] += value
        by_step[step][1] += n
    for k, p in enumerate(plain, start=1):
        assert by_step[k][1] == p["loss_tokens"]
        assert by_step[k][0] == pytest.approx(p["loss"] * p["loss_tokens"], rel=1e-5)


class _Clock:
    """A fake clock: code under test advances it by known amounts."""

    def __init__(self) -> None:
        self.t = 0.0

    def __call__(self) -> float:
        return self.t


def test_run_sft_keeps_recording_time_out_of_training_time(tmp_path, monkeypatch):
    import dataclasses

    from evalaware.data import sft_accounting as acc

    clock = _Clock()
    monkeypatch.setattr(train, "_clock", clock)
    rows = _rows(23)
    layout = SFTAccountingConfig(1000, 2, 4, 1, False)
    report = dataclasses.replace(
        _report(rows, layout, seed=3), shortfall=0, provenance={"packed_sha256": "x"}
    )
    forwards = []

    class Timed(_Toy):
        def forward(self, input_ids, position_ids=None, attention_mask=None):  # noqa: ANN001
            if self.training:  # a training forward costs 2 s; evaluation forwards are below
                clock.t += 2.0
                forwards.append(1)
            return super().forward(input_ids)

        def save_pretrained(self, path):  # noqa: ANN001
            clock.t += 4.0
            path.mkdir(parents=True, exist_ok=True)
            (path / "adapter_model.safetensors").write_bytes(b"")

    real_constituents = train.constituent_losses

    def slow_constituents(*a):  # noqa: ANN002, ANN202
        clock.t += 7.0
        return real_constituents(*a)

    def slow_heldout(*a, **k):  # noqa: ANN002, ANN003, ANN202
        clock.t += 3.0
        return 1.0, 1

    def slow_mapping(*a, **k):  # noqa: ANN002, ANN003, ANN202
        clock.t += 5.0
        return [[0] * len(r.seq_lengths) for r in rows]

    def slow_render(*a, **k):  # noqa: ANN002, ANN003, ANN202
        clock.t += 1.0
        return None

    monkeypatch.setattr(train, "constituent_losses", slow_constituents)
    monkeypatch.setattr(train, "heldout_loss", slow_heldout)
    monkeypatch.setattr(train, "row_examples", slow_mapping)
    monkeypatch.setattr(acc, "render_assistant_example", slow_render)
    monkeypatch.setattr(train, "lora_model", lambda m, r, lora_r=None: m)
    recipe = _recipe()
    recipe = dataclasses.replace(
        recipe, training=dataclasses.replace(recipe.training, gradient_checkpointing=False)
    )
    model = Timed()
    model.config = type("C", (), {"sliding_window": None})()
    out = train.run_sft(
        recipe, [[{}]] * 2, 3, tmp_path, tokenizer=None, chat_template="", layout=layout,
        model=model, device="cpu", account=lambda *a, **k: (rows, report),
        checkpoints_per_epoch=2, eval_conversations=[[{}], [{}]], eval_every=2,
        record_constituents=True, progress=True,
    )  # fmt: skip
    m = json.loads((out / "run.json").read_text())["measurements"]
    n_micro, n_steps = len(forwards), m["optimizer_steps_run"]
    assert m["train_seconds"] == 2.0 * n_micro  # only training forwards
    rec = m["recording_seconds"]
    n_ckpt = len(m["checkpoint_steps"])
    periodic = len([k for k in range(1, n_steps) if k % 2 == 0])
    assert rec["setup"] == 2.0  # two held-out renderings
    assert rec["constituents"] == 7.0 * n_micro
    assert rec["callback"] == 4.0 * n_ckpt + 3.0 * periodic
    assert rec["evaluation"] == 3.0 * 2  # before the first and after the last step
    assert rec["finalize"] == 5.0
    assert m["observer_seconds"] == sum(rec.values())
    assert m["train_seconds"] + m["observer_seconds"] == clock.t - 4.0  # the final adapter save
