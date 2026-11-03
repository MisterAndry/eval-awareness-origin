"""Independent parameter arithmetic, hidden parity, ID-selection and paired oracles."""

import copy
import dataclasses
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from evalaware.probes.lora_components import load_component_config, select_pairs
from evalaware.stats.lora_components import cohort_plan, component_profile


def test_id_only_cohort_invariant_to_scores_lengths_and_row_order():
    frame = pd.DataFrame(
        [
            dict(pair_id=f"{label}-{i}", label=label, source_name=str(label), score=i, length=i)
            for label in (0, 1)
            for i in range(20)
        ]
    )
    selected = select_pairs(frame, tag="declared", seed=0, count=3)
    expected = [
        pid
        for label in (0, 1)
        for pid in sorted(
            [f"{label}-{i}" for i in range(20)],
            key=lambda pid: hashlib.sha256(f"declared:0:{pid}".encode()).hexdigest(),
        )[:3]
    ]
    assert list(selected.pair_id) == expected
    changed = frame.sample(frac=1, random_state=3).assign(score=-999, length=999)
    assert list(select_pairs(changed, tag="declared", seed=0, count=3).pair_id) == expected


def test_all44_independent_macro_rank_bootstrap_and_interaction_oracles():
    cfg = load_component_config(Path("configs/probe/lora-component.yaml"))
    labels = [0, 0, 0, 0, 0, 1, 1, 1, 1]
    sources = ["a", "a", "b", "b", "b", "c", "c", "c", "c"]
    pairs = pd.DataFrame(
        dict(pair_id=[str(i) for i in range(9)], label=labels, source_name=sources)
    )
    rng = np.random.default_rng(19)
    scores = {s: rng.integers(-2, 3, 18).astype(float) for s in cfg.states}
    result = component_profile(pairs, scores, cohort_plan(pairs, 0, 1000), 0.05)
    groups = [np.array([0, 1]), np.array([2, 3, 4]), np.array([5, 6, 7, 8])]
    weights = np.array([0.25, 0.25, 0.5])
    rng = np.random.default_rng(0)
    selections = [[rng.choice(g, len(g), replace=True) for g in groups] for _ in range(1000)]
    expected = {}
    for state, s in scores.items():
        gap = s[::2] - s[1::2]
        wins = (np.sign(gap) + 1) / 2
        expected[state] = {}
        for metric, values in [("w", wins), ("gap", gap)]:
            point = sum(w * values[g].mean() for w, g in zip(weights, groups, strict=True))
            draws = np.array(
                [
                    sum(w * values[g].mean() for w, g in zip(weights, selection, strict=True))
                    for selection in selections
                ]
            )
            expected[state][metric] = point, draws
    formula = {s: {s: 1} for s in cfg.states}
    for arm in ["wild_free", "wild_bench"]:
        f, a, m = [arm + "/" + p for p in ["full", "attention", "mlp"]]
        formula.update(
            {
                f + "-base": {f: 1, "base": -1},
                a + "-base": {a: 1, "base": -1},
                m + "-base": {m: 1, "base": -1},
                arm + "/full-attention": {f: 1, a: -1},
                arm + "/full-mlp": {f: 1, m: -1},
                arm + "/interaction": {f: 1, a: -1, m: -1, "base": 1},
            }
        )
    formula.update(
        {
            "benchmark-free/" + p: {"wild_bench/" + p: 1, "wild_free/" + p: -1}
            for p in ["full", "attention", "mlp"]
        }
    )
    assert len(result) == 44
    for name, terms in formula.items():
        for metric in ["w", "gap"]:
            point = sum(coef * expected[state][metric][0] for state, coef in terms.items())
            draws = sum(coef * expected[state][metric][1] for state, coef in terms.items())
            actual = result[name + "/" + metric]
            assert actual["point"] == pytest.approx(point, abs=1e-15)
            np.testing.assert_allclose(actual["draws"], draws, atol=1e-15, rtol=0)
            np.testing.assert_allclose(
                actual["interval"], np.quantile(draws, [0.025, 0.975]), atol=1e-15
            )


def test_actual_partial_merge_arithmetic_base_full_and_raw_hidden_parity(tmp_path, monkeypatch):
    import torch
    from peft import LoraConfig, get_peft_model
    from transformers import Olmo3Config, Olmo3ForCausalLM

    import evalaware.activations.extract as extract
    from evalaware.activations.lora_components import merge_components, raw_hidden
    from evalaware.data.assigned_context import digest_file
    from evalaware.utils.config import load_model_config

    cfg = load_component_config(Path("configs/probe/lora-component.yaml"))
    torch.manual_seed(73)
    base = (
        Olmo3ForCausalLM(
            Olmo3Config(
                vocab_size=32,
                hidden_size=16,
                intermediate_size=24,
                num_hidden_layers=2,
                num_attention_heads=2,
                num_key_value_heads=2,
                eos_token_id=1,
                pad_token_id=0,
            )
        )
        .float()
        .eval()
    )
    original = copy.deepcopy(base.state_dict())
    adapted = get_peft_model(
        copy.deepcopy(base),
        LoraConfig(
            r=2,
            lora_alpha=4,
            use_rslora=True,
            target_modules=sum(cfg.modules.values(), []),
            bias="none",
        ),
    )
    for name, param in adapted.named_parameters():
        if "lora_B" in name:
            param.data.normal_(0, 0.1)
    # Independent expected W+BA*(alpha/sqrt(r)) for each chosen target.
    deltas = {}
    for name, mod in adapted.named_modules():
        if hasattr(mod, "lora_A"):
            key = name.removeprefix("base_model.model.") + ".weight"
            deltas[key] = (mod.lora_B["default"].weight @ mod.lora_A["default"].weight) * (
                4 / np.sqrt(2)
            )
    adapted.save_pretrained(tmp_path / "tiny")
    monkeypatch.setattr(extract, "adapter_dir", lambda config: tmp_path / "tiny")
    import evalaware.activations.lora_components as component

    monkeypatch.setattr(component, "adapter_dir", lambda config: tmp_path / "tiny")
    mc = dataclasses.replace(
        load_model_config("olmo3-7b-base"),
        id="tiny",
        stage="custom-sft",
        adapter=dict(path="tiny", sha256=digest_file(tmp_path / "tiny/adapter_model.safetensors")),
    )
    encoded = dict(
        input_ids=torch.tensor([[0, 0, 5, 6], [2, 3, 4, 5]]),
        attention_mask=torch.tensor([[0, 0, 1, 1], [1, 1, 1, 1]]),
    )
    for keep in ["none", "attention", "mlp", "full"]:
        merged = merge_components(copy.deepcopy(base), mc, cfg.modules, keep).eval()
        for name, value in merged.state_dict().items():
            leaf = name.split(".")[-2]
            retained = keep == "full" or (keep != "none" and leaf in cfg.modules[keep])
            expected = (
                original[name] + deltas[name] if name in deltas and retained else original[name]
            )
            torch.testing.assert_close(value, expected, atol=1e-6, rtol=1e-6)
        with torch.no_grad():
            full = merged(**encoded, output_hidden_states=True, use_cache=False).hidden_states[1][
                :, -1
            ]
        torch.testing.assert_close(raw_hidden(merged, encoded, 1), full, atol=1e-6, rtol=1e-6)


def test_actual_run_stops_at_dirty_admission_before_source_or_model(monkeypatch):
    import evalaware.probes.lora_components as worker

    monkeypatch.setattr(worker.subprocess, "check_output", lambda *a, **k: b"dirty")
    monkeypatch.setattr(worker, "source_inputs", lambda *a: pytest.fail("source before gate"))
    with pytest.raises(ValueError, match="clean committed"):
        worker.run(Path("configs/probe/lora-component.yaml"), started=0)
