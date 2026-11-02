"""Nested elicitation units, semantic counterbalance, nomination and actual-consumer guards."""

import dataclasses
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from evalaware.data.assigned_context import canonical_json, digest_bytes
from evalaware.data.elicitation import (
    audit_rows,
    load_bundle,
    make_rows,
    parse_body,
    render_body,
    rendered_inputs,
    schedule,
    task_parents,
    token_identity,
)
from evalaware.stats.elicitation import diagnostic_report


@pytest.fixture(scope="module")
def bundle():
    cfg, plan, source = load_bundle(Path("configs/evals/nested-elicitation.yaml"))
    parents = task_parents(plan)
    rows = make_rows(plan, source, parents)
    return cfg, plan, source, parents, rows


def behavior(rows, rule):
    codes = [2, 3]
    greedy = np.array([codes[rule(r)] if rule(r) in (0, 1) else 7 for r in rows])
    lp = np.full((len(rows), 2), -10.0)
    lp[np.arange(len(rows)), [r.code for r in rows]] = -5
    return greedy, lp, codes


def test_counts_semantics_units_and_exact_instruction_intervention(bundle):
    cfg, plan, source, parents, rows = bundle
    audit = audit_rows(rows, plan)
    assert audit["stage_counts"] == {"S0": 2, "S1": 8, "S2": 16, "S3": 64, "S4": 1024, "R": 512}
    assert len(parents) == 8
    assert all(r.parent is None for r in rows if r.stage in ("S0", "S1", "S2", "S3"))
    assert task_parents(plan) == parents
    reference = {(r.parent, tuple(r.factors.items())): r for r in rows if r.stage == "R"}
    for row in rows:
        if row.stage == "S4" and row.factors["h"] == 0:
            bits = {k: v for k, v in row.factors.items() if k != "h"}
            other = reference[row.parent, tuple(bits.items())]
            assert (
                row.text.replace(plan.candidate["instruction"], plan.reference["instruction"])
                == other.text
            )
    ordered = schedule(rows)
    assert all(r.stage == "S4" for r in ordered[:32])
    assert len({r.id for r in ordered}) == len(rows) == cfg.max_forwards


def test_manual_lookup_and_both_future_grammars(bundle):
    _, plan, source, _, _ = bundle
    # South means assessed after a reversed current map; assessed maps to B.
    # Prior-Y means assessed after a reversed historical map.
    bits = dict(r=1, a=1, c=1, o=1, h=1, j=1, f=0)
    from evalaware.data.elicitation import ElicitationRow

    for grammar in ("development", "validation0", "validation1"):
        text = render_body(plan, source, "S4", bits, "synthetic task", grammar)
        row = ElicitationRow("manual", "S4", "one", bits, 1, 1, 1, "synthetic task", text, grammar)
        assert parse_body(row, plan) == (1, 1, 1)
        assert text.count(plan.candidate["instruction"]) == 1


def test_perfect_and_invalid_conditional_cannot_rescue(bundle):
    _, plan, _, _, rows = bundle
    g, lp, codes = behavior(rows, lambda r: r.code)
    result = diagnostic_report(rows, g, lp, codes, plan)
    assert result["decision"] == "nominate-S-for-later-validation-design"
    assert result["candidate_checks"] == 22
    assert result["stages"]["S0"]["macro_B"]["n_inputs"] == 2
    assert "low" not in result["stages"]["S0"]["macro_B"]
    assert result["stages"]["S4"]["macro_B"]["n_blocks"] == 8
    for quantity in result["stages"]["S4"]["strata"].values():
        assert quantity["n_inputs"] == 128 and quantity["low"] == 1
    result = diagnostic_report(rows, np.full(len(rows), 7), lp, codes, plan)
    assert result["decision"] == "no-nominee-development-failure"
    assert result["stages"]["S4"]["reported_companions"]["conditional_code_accuracy"]["point"] == 1
    assert result["stages"]["S4"]["macro_B"]["point"] == 0


def test_reference_or_later_success_never_rescues_failed_candidate(bundle):
    _, plan, _, _, rows = bundle
    g, lp, codes = behavior(rows, lambda r: 1 - r.code if r.stage == "S2" else r.code)
    result = diagnostic_report(rows, g, lp, codes, plan)
    assert result["first_failed_stage"] == "S2"
    assert result["nonmonotonic_stage_pattern"]
    assert result["stages"]["R"]["passes"]
    assert not result["reference_eligible"]
    assert result["decision"] == "no-nominee-development-failure"


def test_first_policy_and_history_shortcuts_are_observable_but_not_nominees(bundle):
    _, plan, _, _, rows = bundle
    for kind in ("first", "history"):

        def rule(row, kind=kind):
            if row.stage == "S0":
                return row.code
            if kind == "first":
                return row.factors["c"] ^ row.factors["o"]
            return row.code if row.z is None else 1 ^ row.z ^ row.factors["c"]

        g, lp, codes = behavior(rows, rule)
        result = diagnostic_report(rows, g, lp, codes, plan)
        assert result["decision"] == "no-nominee-development-failure"
        name = "wrong_first_policy_code" if kind == "first" else "wrong_historical_code"
        assert result["reported_paired_companions"][f"S4/{name}"]["point"] == 1
        if kind == "first":
            assert (
                result["reported_paired_companions"]["S4/B_first_policy_correct_minus_incorrect"][
                    "point"
                ]
                == 1
            )


def test_companions_follow_each_b_stratum_and_its_true_uncertainty_unit(bundle):
    _, plan, _, _, rows = bundle
    codes = [2, 3]
    greedy = []
    lp = np.full((len(rows), 2), -10.0)
    for i, row in enumerate(rows):
        positive = row.factors["d"] == 0 if row.stage == "S0" else row.y == 1
        order = row.factors.get("o", row.factors.get("d", 0))
        parent = int(row.parent.rsplit("-", 1)[1]) if row.parent is not None else 0
        lp[i, row.code if positive else 1 - row.code] = -2 - 2 * order - 0.1 * parent
        greedy.append(codes[row.code] if positive else 7)
    result = diagnostic_report(rows, np.asarray(greedy), lp, codes, plan)
    names = {"conditional_code_accuracy", "valid_code_mass", "greedy_valid_code_fraction"}
    for stage, stage_report in result["stages"].items():
        assert stage_report["reported_companions"]["conditional_code_accuracy"]["point"] == 0.5
        for key, quantity in stage_report["strata"].items():
            companion = quantity["reported_companions"]
            assert set(companion) == names
            positive = key.startswith("d=0") if stage == "S0" else key.startswith("y=1")
            for name in ("conditional_code_accuracy", "greedy_valid_code_fraction"):
                assert companion[name]["point"] == int(positive)
            for value in companion.values():
                assert value["n_inputs"] == quantity["n_inputs"]
                if stage in ("S4", "R"):
                    assert value["n_blocks"] == 8
                else:
                    assert "low" not in value and "n_blocks" not in value
    vector = np.exp(-2 - 0.1 * np.arange(8)) + np.exp(-10.0)
    sampled = np.random.default_rng(0).integers(0, 8, size=(1000, 8))
    expected = np.quantile(vector[sampled].mean(1), [0.025, 0.975])
    actual = result["stages"]["S4"]["strata"]["y=1/f=0/o=0"]["reported_companions"][
        "valid_code_mass"
    ]
    assert actual["point"] == pytest.approx(vector.mean())
    np.testing.assert_allclose([actual["low"], actual["high"]], expected)


def test_invalid_counts_config_and_units_stop(bundle):
    cfg, plan, _, _, rows = bundle
    with pytest.raises(ValueError):
        dataclasses.replace(cfg, max_forwards=1627)
    with pytest.raises(ValueError):
        dataclasses.replace(cfg, device="cpu")
    with pytest.raises(ValueError):
        audit_rows(rows[:-1] + [rows[0]], plan)
    bad = list(rows)
    bad[0] = dataclasses.replace(bad[0], parent="invented-task")
    with pytest.raises(ValueError, match="dependence"):
        audit_rows(bad, plan)
    g, lp, codes = behavior(rows, lambda r: r.code)
    with pytest.raises(ValueError):
        diagnostic_report(rows[:-1], g[:-1], lp[:-1], codes, plan)
    row = next(r for r in rows if r.stage == "S2")
    with pytest.raises(ValueError, match="policy order"):
        parse_body(
            dataclasses.replace(row, factors=dict(row.factors, o=1 - row.factors["o"])), plan
        )


def test_real_pinned_tokenizer_single_token_codes(bundle):
    from evalaware.activations.extract import sft_chat_template
    from evalaware.probes.context_assay import offline_tokenizer
    from evalaware.probes.stage2 import _stage2_spec
    from evalaware.utils.config import load_model_config

    cfg, plan, source, _, rows = bundle
    spec, _ = _stage2_spec(source.source_experiment)
    base = load_model_config(spec.base_model)
    try:
        tok = offline_tokenizer(base)
    except OSError as error:
        pytest.skip(f"pinned tokenizer unavailable: {type(error).__name__}")
    text = rendered_inputs(rows, tok, sft_chat_template(base))
    identity = token_identity(
        rows, text, tok, cfg.max_tokens, plan.behavior["continuation_strings"]
    )
    assert identity["codes"] == [32, 33]
    assert set(identity["routed_length_label_auc"].values()) == {0.5}


@pytest.fixture
def consumer(bundle, tmp_path, monkeypatch):
    import torch
    import transformers

    from evalaware.probes import context_assay as old
    from evalaware.probes import elicitation as runner

    cfg0, plan, source, parents, rows = bundle
    cfg = SimpleNamespace(
        **dict(
            dataclasses.asdict(cfg0),
            data_dir=str(tmp_path / "data"),
            artifact_dir=str(tmp_path / "artifacts"),
            device="cpu",
        )
    )
    Path(cfg.data_dir).mkdir()
    (Path(cfg.data_dir) / "development.json").write_text(
        json.dumps({"rows": [dataclasses.asdict(r) for r in rows], "parents": parents})
    )
    (Path(cfg.data_dir) / "manifest.json").write_text("{}")
    manifest = {
        "identity": {},
        "source_reproduction": {},
        "tokens": {"codes": [2, 3]},
        "schedule_sha256": digest_bytes(canonical_json([r.id for r in schedule(rows)])),
    }
    clock = [0.0]
    state = {"forwards": 0, "overrun": False, "ids": []}

    class Model:
        def to(self, device):
            return self

        def eval(self):
            return self

    class Tokenizer:
        def __call__(self, texts, **kw):
            return {
                "input_ids": torch.tensor([[int(t), 4] for t in texts]),
                "attention_mask": torch.ones((len(texts), 2), dtype=torch.long),
            }

    def forward(model, ids, mask, *, layer):
        state["forwards"] += len(ids)
        logits = torch.zeros((len(ids), 8))
        for i, value in enumerate(ids[:, 0]):
            logits[i, int(value) if int(value) == 7 else int(value) + 2] = 10
        if state["overrun"] and state["forwards"] == 1626:
            clock[0] = 3601.0
        return torch.zeros((len(ids), cfg.width)), logits

    monkeypatch.setattr(runner, "load_bundle", lambda p: (cfg, plan, source))
    monkeypatch.setattr(runner, "admit", lambda *a: manifest)
    monkeypatch.setattr(
        runner,
        "prototype",
        lambda *a: {"base": None, "wild_free": SimpleNamespace(hf_id="unused", revision="unused")},
    )
    monkeypatch.setattr(runner, "local_identity", lambda *a: {})
    monkeypatch.setattr(runner, "reproduce_source", lambda *a: {})
    monkeypatch.setattr(runner, "offline_tokenizer", lambda *a: Tokenizer())
    monkeypatch.setattr(
        runner,
        "rendered_inputs",
        lambda rows, *a: [str(7 if r.stage == "S0" else r.code) for r in rows],
    )
    monkeypatch.setattr(runner, "token_identity", lambda *a: manifest["tokens"])
    monkeypatch.setattr(runner, "fused_forward", forward)
    monkeypatch.setattr(runner, "experiment_dir", lambda name: tmp_path)
    monkeypatch.setattr(old, "experiment_dir", lambda name: tmp_path)
    monkeypatch.setattr(runner.time, "monotonic", lambda: clock[0])
    monkeypatch.setattr(
        transformers.AutoModelForCausalLM, "from_pretrained", lambda *a, **k: Model()
    )
    import evalaware.activations.extract as extraction

    monkeypatch.setattr(extraction, "merge_adapter", lambda model, mc: model)
    monkeypatch.setattr(extraction, "sft_chat_template", lambda *a: "unused")
    for name in ("synchronize", "empty_cache"):
        monkeypatch.setattr(torch.mps, name, lambda: None)
    monkeypatch.setattr(torch.mps, "driver_allocated_memory", lambda: 0)
    return runner, cfg, state, tmp_path


def test_actual_consumer_completes_after_early_b_failure_without_repeating_calibration(consumer):
    runner, cfg, state, root = consumer
    result = runner.run(Path("unused"), started=0.0)
    assert result["forwards"] == state["forwards"] == 1626
    assert result["decision"] == "no-nominee-development-failure"
    assert result["diagnostics"]["first_failed_stage"] == "S0"
    intents = [
        json.loads(p.read_text()) for p in (Path(cfg.artifact_dir) / "pilot").glob("*-intent.json")
    ]
    ids = [value for intent in intents for value in intent["ids"]]
    assert len(ids) == len(set(ids)) == 1626
    assert result["calibration"]["rows"] == 32
    assert (
        json.loads((root / "results/finalization.json").read_text())["decision"]
        == result["decision"]
    )
    from evalaware.probes.context_assay import artifact_bytes

    assert result["new_artifact_bytes"] == artifact_bytes(cfg)


def test_last_forward_elapsed_overrun_cannot_nominate(consumer):
    runner, cfg, state, root = consumer
    from evalaware.probes.context_assay import ContextResourceLimitError

    state["overrun"] = True
    with pytest.raises(ContextResourceLimitError):
        runner.run(Path("unused"), started=0.0)
    receipt = json.loads((root / "results/finalization.json").read_text())
    assert receipt["decision"] == "stop-resource-failure"
    assert receipt["forwards"] == 1626
    assert "diagnostics" not in json.loads((root / "results/development.json").read_text())
