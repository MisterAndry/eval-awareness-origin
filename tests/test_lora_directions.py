"""Independent direction/merge/norm/ensemble oracles and actual failed-gate consumer."""

import copy
import dataclasses
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from evalaware.activations.lora_directions import merge_direction, norm_match, row_signs
from evalaware.probes.lora_directions import load_direction_config
from evalaware.stats.lora_components import cohort_plan
from evalaware.stats.lora_directions import direction_profile


def test_balanced_reproducible_module_specific_signs():
    a = row_signs(4096, "declared", 3, "model.layers.0.self_attn.q_proj")
    assert set(a) == {-1, 1} and (a == 1).sum() == 2048
    np.testing.assert_array_equal(
        a, row_signs(4096, "declared", 3, "model.layers.0.self_attn.q_proj")
    )
    assert not np.array_equal(a, row_signs(4096, "declared", 4, "model.layers.0.self_attn.q_proj"))
    assert not np.array_equal(a, row_signs(4096, "declared", 3, "model.layers.1.self_attn.q_proj"))
    with pytest.raises(ValueError):
        row_signs(3, "declared", 0, "module")


@pytest.mark.parametrize("dtype_name", ["float32", "bfloat16"])
def test_real_merge_independent_weights_postnorm_and_source_invariance(tmp_path, dtype_name):
    import torch
    from peft import LoraConfig, get_peft_model
    from transformers import Olmo3Config, Olmo3ForCausalLM

    from evalaware.data.assigned_context import digest_file
    from evalaware.probes.lora_components import load_component_config
    from evalaware.utils.config import load_model_config

    core = load_component_config(Path("configs/probe/lora-component.yaml"))
    torch.manual_seed(38)
    tiny = Olmo3ForCausalLM(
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
    adapted = get_peft_model(
        copy.deepcopy(tiny),
        LoraConfig(
            r=2,
            lora_alpha=4,
            use_rslora=True,
            target_modules=sum(core.modules.values(), []),
            bias="none",
        ),
    )
    for name, param in adapted.named_parameters():
        if "lora_B" in name:
            param.data.normal_(0, 0.03)
    root = tmp_path / "adapter"
    adapted.save_pretrained(root)
    sha = digest_file(root / "adapter_model.safetensors")
    mc = dataclasses.replace(
        load_model_config("olmo3-7b-base"),
        id="tiny",
        stage="custom-sft",
        adapter=dict(path="unused", sha256=sha),
    )
    import evalaware.activations.lora_directions as module

    original_dir = module.adapter_dir
    module.adapter_dir = lambda config: root
    try:
        base = tiny.to(getattr(torch, dtype_name)).eval()
        original = copy.deepcopy(base.state_dict())
        matrices = {}
        for name, layer in adapted.named_modules():
            if hasattr(layer, "lora_A"):
                canonical = name.removeprefix("base_model.model.")
                matrices[canonical] = (
                    layer.lora_A["default"].weight.detach().float().clone(),
                    layer.lora_B["default"].weight.detach().float().clone(),
                )
        for kind, seed in [("full", None), ("mirror", None), ("reflect", 0), ("reflect", 1)]:
            merged, audit = merge_direction(
                copy.deepcopy(base),
                mc,
                core.modules,
                kind=kind,
                namespace="test",
                seed=seed,
                chunk_rows=3,
            )
            if kind == "full":
                full_norms = audit["norm2"]
            else:
                assert norm_match(
                    full_norms,
                    audit["norm2"],
                    core.modules,
                    layer=1,
                    module_rtol=0.05,
                    aggregate_rtol=0.01,
                )["passed"]
            assert audit["cloned_base_bytes"] == sum(
                original[k].numel() * original[k].element_size() for k in audit["norm2"]
            )
            for name, weight in merged.state_dict().items():
                canonical = name.removesuffix(".weight")
                if canonical not in matrices:
                    torch.testing.assert_close(weight, original[name], atol=0, rtol=0)
                    continue
                a, b = matrices[canonical]
                if kind == "reflect":
                    signs = row_signs(b.shape[0], "test", seed, canonical)
                else:
                    signs = np.full(b.shape[0], -1 if kind == "mirror" else 1)
                delta = (torch.tensor(signs, dtype=b.dtype)[:, None] * b) @ a * (4 / np.sqrt(2))
                expected = (original[name].float() + delta).to(original[name].dtype)
                torch.testing.assert_close(
                    weight,
                    expected,
                    atol=1e-6 if dtype_name == "float32" else 0,
                    rtol=1e-6 if dtype_name == "float32" else 0,
                )
                difference = (
                    weight.float().detach().numpy().astype(float) - original[name].float().numpy()
                )
                assert audit["norm2"][name] == pytest.approx(
                    float((difference**2).sum()), rel=1e-12
                )
                # Orthogonal row reflection preserves singular values before bf16 merge.
                np.testing.assert_allclose(
                    np.linalg.svd(delta.numpy(), compute_uv=False),
                    np.linalg.svd((b @ a * (4 / np.sqrt(2))).numpy(), compute_uv=False),
                    rtol=1e-5,
                    atol=1e-7,
                )
            assert digest_file(root / "adapter_model.safetensors") == sha
    finally:
        module.adapter_dir = original_dir


def test_effective_norm_match_checks_modules_aggregates_and_zeros():
    groups = dict(attention=["q_proj"], mlp=["up_proj"])
    keys = [
        f"model.layers.{i}.{family}.{name}.weight"
        for i in range(2)
        for family, name in [("self_attn", "q_proj"), ("mlp", "up_proj")]
    ]
    full = dict.fromkeys(keys, 4.0)
    assert norm_match(full, full, groups, layer=1, module_rtol=0.05, aggregate_rtol=0.01)["passed"]
    changed = {k: 4 * 1.03**2 for k in keys}
    result = norm_match(full, changed, groups, layer=1, module_rtol=0.05, aggregate_rtol=0.01)
    assert not result["passed"] and all(s.startswith("aggregate:") for s in result["failures"])
    changed = dict(full)
    changed[keys[0]] = 4 * 1.06**2
    assert (
        keys[0]
        in norm_match(full, changed, groups, layer=1, module_rtol=0.05, aggregate_rtol=0.01)[
            "failures"
        ]
    )
    zero = dict(full)
    zero[keys[0]] = 0
    assert norm_match(zero, zero, groups, layer=1, module_rtol=0.05, aggregate_rtol=0.01)["passed"]
    assert (
        keys[0]
        in norm_match(zero, full, groups, layer=1, module_rtol=0.05, aggregate_rtol=0.01)[
            "failures"
        ]
    )


def test_all108_paired_bootstraps_and_mean_of_wins_not_mean_score():
    cfg = load_direction_config(Path("configs/probe/lora-direction.yaml"))
    pairs = pd.DataFrame(
        dict(
            pair_id=[str(i) for i in range(9)],
            label=[0, 0, 0, 0, 0, 1, 1, 1, 1],
            source_name=["a", "a", "b", "b", "b", "c", "c", "c", "c"],
        )
    )
    groups = [np.array([0, 1]), np.array([2, 3, 4]), np.array([5, 6, 7, 8])]
    weights = [0.25, 0.25, 0.5]
    rng = np.random.default_rng(11)
    scores = {s: rng.integers(-2, 3, 18).astype(float) for s in cfg.states}
    profile = direction_profile(pairs, scores, cohort_plan(pairs, 0, 1000), cfg.control_seeds, 0.05)
    rng = np.random.default_rng(0)
    draws = [[rng.choice(g, len(g), replace=True) for g in groups] for _ in range(1000)]
    values = {}
    for state, s in scores.items():
        diff = s[::2] - s[1::2]
        values[state] = {}
        for metric, x in [("w", (np.sign(diff) + 1) / 2), ("gap", diff)]:
            p = sum(w * x[g].mean() for w, g in zip(weights, groups, strict=True))
            d = np.array(
                [sum(w * x[g].mean() for w, g in zip(weights, ix, strict=True)) for ix in draws]
            )
            values[state][metric] = p, d
    coef = {s: {s: 1.0} for s in scores}
    coef.update({s + "-base": {s: 1.0, "base": -1.0} for s in scores if s != "base"})
    for arm in ["wild_free", "wild_bench"]:
        mean = {f"{arm}/reflect{i}": 1 / 8 for i in range(8)}
        coef[arm + "/reflection_mean"] = mean
        coef[arm + "/reflection_mean-base"] = {**mean, "base": -1.0}
        for part in ["full", "mirror"]:
            coef[arm + "/" + part + "-reflection_mean"] = {
                arm + "/" + part: 1.0,
                **{k: -v for k, v in mean.items()},
            }
        coef[arm + "/full-mirror"] = {arm + "/full": 1.0, arm + "/mirror": -1.0}
    for part in ["full", "mirror"]:
        coef["benchmark-free/" + part] = {"wild_bench/" + part: 1.0, "wild_free/" + part: -1.0}
    coef["benchmark-free/reflection_mean"] = {
        **{f"wild_bench/reflect{i}": 1 / 8 for i in range(8)},
        **{f"wild_free/reflect{i}": -1 / 8 for i in range(8)},
    }
    assert len(profile) == 108
    for name, terms in coef.items():
        for metric in ["w", "gap"]:
            p = sum(c * values[s][metric][0] for s, c in terms.items())
            d = sum(c * values[s][metric][1] for s, c in terms.items())
            actual = profile[name + "/" + metric]
            assert actual["point"] == pytest.approx(p, abs=1e-15)
            np.testing.assert_allclose(actual["draws"], d, rtol=0, atol=1e-15)
            np.testing.assert_allclose(
                actual["interval"], np.quantile(d, [0.025, 0.975]), atol=1e-15
            )
    for arm in ["wild_free", "wild_bench"]:
        for i in range(8):
            scores[f"{arm}/reflect{i}"] = np.tile([0.01 if i < 7 else -100.0, 0.0], 9)
    profile = direction_profile(pairs, scores, cohort_plan(pairs, 0, 1000), cfg.control_seeds, 0.05)
    assert profile["wild_free/reflection_mean/w"]["point"] == 0.875
    assert (np.mean([scores[f"wild_free/reflect{i}"] for i in range(8)], axis=0)[::2] < 0).all()


def test_actual_dirty_gate_before_source_and_peak_rss_guard(monkeypatch):
    import evalaware.probes.lora_directions as worker

    cfg = load_direction_config(Path("configs/probe/lora-direction.yaml"))
    monkeypatch.setattr(worker.subprocess, "check_output", lambda *a, **k: b"dirty")
    monkeypatch.setattr(worker, "source_bundle", lambda *a: pytest.fail("source before gate"))
    with pytest.raises(ValueError, match="clean committed"):
        worker.run(Path("configs/probe/lora-direction.yaml"), started=0)
    monkeypatch.setattr(worker, "guard", lambda *a: None)
    monkeypatch.setattr(worker, "max_rss_bytes", lambda: cfg.max_rss_bytes + 1)
    with pytest.raises(worker.ContextResourceLimitError, match="maxRSS"):
        worker.direction_guard(cfg, 0, 0)


def test_actual_failed_norm_control_has_no_forward(tmp_path, monkeypatch):
    import json
    from types import SimpleNamespace

    import torch
    import transformers

    import evalaware.probes.lora_directions as worker
    from evalaware.data.assigned_context import canonical_json, digest_bytes
    from evalaware.probes.linear import Probe

    cfg = load_direction_config(Path("configs/probe/lora-direction.yaml"))
    groups = dict(attention=["q_proj"], mlp=["up_proj"])
    keys = [
        f"model.layers.{i}.{family}.{name}.weight"
        for i in range(2)
        for family, name in [("self_attn", "q_proj"), ("mlp", "up_proj")]
    ]
    invariance = {k: dict(sign_sha256="fixed") for k in keys}
    sealed = digest_bytes(canonical_json({k: "fixed" for k in keys}))
    source = dict(
        reproduction=dict(tokens={"fake": True}),
        sign_inventory=dict(sign_sha256={p: sealed for p in ["full", "mirror"]}),
    )
    core = SimpleNamespace(
        batch_size=4,
        width=2,
        layer=1,
        max_tokens=1024,
        modules=groups,
        dtype="float32",
        device="cpu",
    )
    base = SimpleNamespace(hf_id="synthetic", revision="synthetic")
    bundle = dict(
        mcs={"base": base, "wild_free": base, "wild_bench": base},
        bank=dict(inputs=[dict(id=str(i), text="synthetic") for i in range(224)]),
        readout=Probe(np.ones(2), 0.0, "logreg"),
    )
    manifest = dict(source=source, identity={})

    class FakeModel:
        state = "base"

        def to(self, device):
            return self

        def eval(self):
            return self

    class Encoding(dict):
        def to(self, device):
            return self

    def tokenize(texts, **kwargs):
        return Encoding(
            input_ids=torch.ones((len(texts), 2), dtype=torch.long),
            attention_mask=torch.ones((len(texts), 2), dtype=torch.long),
        )

    forwards, stopped = [], []

    def hidden(model, encoded, layer):
        forwards.append(model.state)
        return torch.zeros((len(encoded["input_ids"]), 2))

    def merge(model, config, modules, **kwargs):
        model.state = kwargs["kind"]
        norm2 = dict.fromkeys(keys, 1.0 if model.state == "full" else 4.0)
        return model, dict(norm2=norm2, module_invariance=invariance)

    monkeypatch.setattr(worker, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(worker, "load_direction_config", lambda path: cfg)
    monkeypatch.setattr(worker, "admit", lambda *a: manifest)
    monkeypatch.setattr(worker, "source_bundle", lambda *a: (core, bundle, source, {}))
    monkeypatch.setattr(worker, "input_tokens", lambda *a: (tokenize, {"fake": True}))
    monkeypatch.setattr(worker, "local_identity", lambda *a: {})
    monkeypatch.setattr(worker, "direction_guard", lambda *a: None)
    monkeypatch.setattr(worker, "merge_direction", merge)
    monkeypatch.setattr(worker, "raw_hidden", hidden)
    monkeypatch.setattr(
        worker, "finish_direction", lambda cfg, report, started: stopped.append(report)
    )
    monkeypatch.setattr(worker.subprocess, "check_output", lambda *a, **k: "synthetic")
    monkeypatch.setattr(
        transformers.AutoModelForCausalLM, "from_pretrained", lambda *a, **k: FakeModel()
    )
    monkeypatch.setattr(torch.mps, "synchronize", lambda: None)
    monkeypatch.setattr(torch.mps, "driver_allocated_memory", lambda: 0)
    monkeypatch.setattr(torch.mps, "empty_cache", lambda: None)
    with pytest.raises(worker.NormMatchError):
        worker.run(Path("unused"), started=0)
    assert len(forwards) == 112 and set(forwards) == {"base", "full"}
    assert stopped[0]["forwards"] == 448
    assert stopped[0]["decision"] == "stop-norm-match-failure"
    sd = tmp_path / cfg.artifact_dir / "pilot/wild_free-mirror"
    assert not list(sd.glob("[0-9]*-intent.json"))
    assert json.loads((sd / "parameter-audit.json").read_text())["norm_match"]["passed"] is False
