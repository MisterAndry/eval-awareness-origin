"""ADR-0040 graph invariants with synthetic rows; no model weights or scientific data."""

from __future__ import annotations

from copy import deepcopy
from dataclasses import replace
from types import SimpleNamespace

import pytest
import torch
from torch.nn import functional

from evalaware.data.sft_accounting import (
    IGNORE_INDEX,
    AccountingReport,
    PackedSequence,
    simulate_optimizer_steps,
)
from evalaware.sft import train
from evalaware.sft.prompt_path import PromptPathBatch, header_boundaries, trainable_state_digest
from evalaware.sft.train import packed_batch, token_loss_sum, train_rows
from evalaware.utils.config import (
    load_prompt_path_config,
    load_sft_accounting_config,
    load_sft_recipe,
)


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


def test_run_sft_graph_wiring_records_condition_and_preserves_exposure(tmp_path, monkeypatch):
    import hashlib
    import json

    import evalaware.utils.config as configs

    cfg = _config()
    recipe = load_sft_recipe(cfg.recipe)
    recipe = replace(recipe, data=replace(recipe.data, assistant_token_budget=3))
    conf = configs.load_sft_arms_config(cfg.arms_config)
    conf = replace(
        conf, identity={**conf.identity, "a1_template_sha256": hashlib.sha256(b"").hexdigest()}
    )
    monkeypatch.setattr(configs, "load_sft_recipe", lambda name: recipe)
    monkeypatch.setattr(configs, "load_sft_arms_config", lambda name: conf)
    layout = load_sft_accounting_config()
    rows = (_row(),)
    steps, _, _ = simulate_optimizer_steps(
        rows, epochs=recipe.training.num_train_epochs, layout=layout, seed=0
    )
    fields = {key: 0 for key in AccountingReport.__dataclass_fields__}
    fields.update(
        version="synthetic",
        digest="synthetic",
        provenance={"packed_sha256": "synthetic"},
        steps=steps,
        seed=0,
        n_examples=1,
        n_candidates=1,
        used_tokens=3,
    )
    report = AccountingReport(**fields)
    monkeypatch.setattr(train, "lora_model", lambda m, r, lora_r=None: m)
    provenance = {
        "arm": cfg.source_arm,
        "config": cfg.arms_config,
        "conversations_sha256": cfg.conversations_sha256,
    }
    losses = []
    initial_hashes = []
    for condition in ("open", "blocked"):
        model = _AttentionToy()
        model.config = SimpleNamespace(sliding_window=None)
        model.gradient_checkpointing_enable = lambda **kw: None
        model.enable_input_require_grads = lambda: None
        folder = train.run_sft(
            recipe,
            [[{}]],
            0,
            tmp_path / condition,
            tokenizer=None,
            chat_template="",
            layout=layout,
            model=model,
            device="cpu",
            stop_after=1,
            account=lambda *a, **kw: (rows, report),
            provenance=provenance,
            prompt_path=cfg,
            prompt_path_condition=condition,
        )
        record = json.loads((folder / "run.json").read_text())
        assert record["provenance"]["prompt_path"]["condition"] == condition
        initial_hashes.append(record["provenance"]["prompt_path"]["initial_trainable_sha256"])
        assert f"prompt-path {condition}" in record["choices"]["attention"]
        step = json.loads((folder / "steps.json").read_text())[0]
        assert step["loss_tokens"] == 3
        losses.append(step["loss"])
    assert losses[0] != losses[1]
    assert initial_hashes[0] == initial_hashes[1]


def test_run_sft_rejects_unpinned_graph_source_before_model_loading(tmp_path):
    cfg = _config()
    with pytest.raises(ValueError, match="source provenance"):
        train.run_sft(
            load_sft_recipe(cfg.recipe),
            [],
            0,
            tmp_path,
            tokenizer=None,
            chat_template="",
            layout=load_sft_accounting_config(),
            prompt_path=cfg,
            prompt_path_condition="blocked",
        )


def test_initialization_digest_detects_parameter_change_without_mutation():
    model = _AttentionToy()
    model.register_parameter("scalar", torch.nn.Parameter(torch.tensor(0.1, dtype=torch.bfloat16)))
    before = {k: v.detach().clone() for k, v in model.named_parameters()}
    first = trainable_state_digest(model)
    assert first == trainable_state_digest(deepcopy(model))
    assert all(torch.equal(before[k], v) for k, v in model.named_parameters())
    with torch.no_grad():
        model.emb.weight[0, 0] += 1
    assert first != trainable_state_digest(model)


def test_graph_run_refuses_existing_output_before_accounting_or_loading(tmp_path, monkeypatch):
    import hashlib

    import evalaware.utils.config as configs

    cfg = _config()
    conf = configs.load_sft_arms_config(cfg.arms_config)
    conf = replace(
        conf, identity={**conf.identity, "a1_template_sha256": hashlib.sha256(b"").hexdigest()}
    )
    monkeypatch.setattr(configs, "load_sft_arms_config", lambda name: conf)
    with pytest.raises(FileExistsError, match="never overwrite"):
        train.run_sft(
            load_sft_recipe(cfg.recipe),
            [],
            0,
            tmp_path,
            tokenizer=None,
            chat_template="",
            layout=load_sft_accounting_config(),
            prompt_path=cfg,
            prompt_path_condition="blocked",
            provenance={
                "arm": cfg.source_arm,
                "config": cfg.arms_config,
                "conversations_sha256": cfg.conversations_sha256,
            },
        )


@pytest.mark.parametrize(
    "extra, message",
    [
        ([], "explicit condition"),
        (["--prompt-path-condition", "blocked", "--stop-after", "1"], "partial graph training"),
    ],
)
def test_graph_cli_rejects_incomplete_or_partial_primary_launch(monkeypatch, extra, message):
    import sys

    from scripts import run_sft as cli

    monkeypatch.setattr(
        sys,
        "argv",
        [
            "run_sft.py",
            "--config",
            "arms-wildchat-strengthen",
            "--arm",
            "wild_free",
            "--seed",
            "5",
            "--prompt-path-config",
            "prompt-path",
            *extra,
        ],
    )
    with pytest.raises(SystemExit, match=message):
        cli.main()


def test_graph_stops_nonfinite_updates_before_changing_parameters():
    model = _AttentionToy()
    before = deepcopy(model.state_dict())
    hook = model.emb.weight.register_hook(lambda grad: grad * float("nan"))
    with pytest.raises(RuntimeError, match="before optimizer update"):
        train_rows(
            model,
            [_row()],
            [[[0]]],
            load_sft_recipe(),
            device="cpu",
            autocast_bf16=False,
            batch_builder=PromptPathBatch(_config(), "blocked"),
        )
    hook.remove()
    assert all(torch.equal(v, before[k]) for k, v in model.state_dict().items())
