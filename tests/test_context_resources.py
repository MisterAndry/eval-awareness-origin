"""Regressions for resource stops after the final control fit and terminal serialization."""

import dataclasses
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from evalaware.data.assigned_context import bank_payload, generate_bank, load_context_config
from evalaware.probes import context_assay as assay
from evalaware.probes.linear import Probe


@pytest.fixture
def consumer(tmp_path, monkeypatch):
    """Exercise the real pilot orchestration; only model/tokenizer/CV work is replaced."""
    import torch
    import transformers

    from evalaware.probes import linear

    original = load_context_config(Path("configs/evals/assigned-context.yaml"))
    cfg = SimpleNamespace(
        **dict(
            dataclasses.asdict(original),
            data_dir=str(tmp_path / "data"),
            artifact_dir=str(tmp_path / "artifacts"),
            device="cpu",
        )
    )
    data, artifacts = Path(cfg.data_dir), Path(cfg.artifact_dir)
    data.mkdir()
    (artifacts / "readouts").mkdir(parents=True)
    rows = generate_bank(original, "development")
    (data / "development.json").write_text(json.dumps(bank_payload(rows)))
    clock = [0.0]
    state = {"calls": 0, "selections": 0, "overrun_at": None, "feasible": True}
    manifest = {
        "identity": {},
        "tokens": {"development": {p: {"codes": [2, 3]} for p in cfg.procedures}},
    }
    (data / "manifest.json").write_text(json.dumps(manifest))
    probe = Probe(np.zeros(cfg.width, dtype=np.float32), 0.0, "test")

    class FakeModel:
        def to(self, device):
            return self

        def eval(self):
            return self

    class Tokenizer:
        def __call__(self, texts, **kwargs):
            return {
                "input_ids": torch.tensor([[int(t), 4] for t in texts]),
                "attention_mask": torch.ones((len(texts), 2), dtype=torch.long),
            }

    def forward(model, ids, mask, *, layer):
        state["calls"] += len(ids)
        logits = torch.zeros((len(ids), 8))
        for i, code in enumerate(ids[:, 0]):
            logits[i, int(code) + 2 if state["feasible"] else 0] = 10
        return torch.zeros((len(ids), cfg.width)), logits

    def select(*args, **kwargs):
        state["selections"] += 1
        if state["selections"] == state["overrun_at"]:
            clock[0] = cfg.max_compute_seconds + 1
        return cfg.c_grid[0]

    monkeypatch.setattr(assay, "admit_gate", lambda *a, **k: manifest)
    monkeypatch.setattr(
        assay,
        "models",
        lambda c: {
            arm: SimpleNamespace(hf_id="unused", revision="unused", adapter=None) for arm in c.arms
        },
    )
    monkeypatch.setattr(assay, "local_identity", lambda m: {})
    monkeypatch.setattr(assay, "offline_tokenizer", lambda m: Tokenizer())
    monkeypatch.setattr(assay, "token_audit", lambda *a: manifest["tokens"]["development"])
    monkeypatch.setattr(assay, "render_row", lambda row, *a: str(row.code))
    monkeypatch.setattr(assay, "load_readout", lambda path: probe)
    monkeypatch.setattr(assay, "experiment_dir", lambda name: tmp_path)
    monkeypatch.setattr(assay, "fused_forward", forward)
    monkeypatch.setattr(assay.time, "monotonic", lambda: clock[0])
    monkeypatch.setattr(
        transformers.AutoModelForCausalLM, "from_pretrained", lambda *a, **k: FakeModel()
    )
    monkeypatch.setattr(linear, "select_c", select)
    monkeypatch.setattr(linear, "train_probe", lambda *a, **k: probe)
    for name in ("synchronize", "empty_cache"):
        monkeypatch.setattr(torch.mps, name, lambda: None)
    monkeypatch.setattr(torch.mps, "driver_allocated_memory", lambda: 0)
    return cfg, state, clock, tmp_path


@pytest.mark.parametrize("at,feasible,forwards", [(1, False, 256), (6, True, 1536)])
def test_post_cv_ceiling_cannot_report_behavior_stop_or_completion(
    consumer, at, feasible, forwards
):
    cfg, state, clock, root = consumer
    state.update(overrun_at=at, feasible=feasible)
    with pytest.raises(assay.ContextResourceLimitError):
        assay.run_development(cfg, Path("unused.yaml"))
    receipt = json.loads((root / "results/finalization.json").read_text())
    checkpoint = json.loads((root / "results/development.json").read_text())
    assert receipt["decision"] == "stop-resource-failure"
    assert receipt["elapsed_seconds"] == 7201
    assert state["calls"] == receipt["forwards"] == forwards
    assert checkpoint["decision"] == "pending-terminal-budget-check"
    assert (
        checkpoint["cells"][f"{cfg.arms[at // 6 * 2]}/{cfg.procedures[(at - 1) % 2]}"][
            "context_control_status"
        ]
        == "pending"
    )
    assert receipt["new_artifact_bytes"] == assay.artifact_bytes(cfg)


def test_feasible_terminal_record_counts_both_summaries_and_its_own_bytes(consumer):
    cfg, state, clock, root = consumer
    result = assay.run_development(cfg, Path("unused.yaml"))
    assert result["decision"] == "development-complete; validation requires owner release"
    assert result["forwards"] == 1536
    assert result["new_artifact_bytes"] == assay.artifact_bytes(cfg)
    assert len(result["cells"]) == 6
    assert not (root / "results/resource-stop.json").exists()


@pytest.mark.parametrize("during", ["bulk", "final"])
def test_serialization_crossing_elapsed_ceiling_demotes_final_disposition(
    consumer, monkeypatch, during
):
    cfg, state, clock, root = consumer
    state["feasible"] = False
    actual = assay.write_once

    def delayed(path, value):
        actual(path, value)
        if path == root / f"results/{'development' if during == 'bulk' else 'finalization'}.json":
            clock[0] = 7201

    monkeypatch.setattr(assay, "write_once", delayed)
    result = assay.run_development(cfg, Path("unused.yaml"))
    assert result["decision"] == "stop-resource-failure"
    assert result["new_artifact_bytes"] == assay.artifact_bytes(cfg)
    name = "finalization" if during == "bulk" else "resource-stop"
    assert (
        json.loads((root / f"results/{name}.json").read_text())["decision"]
        == "stop-resource-failure"
    )
    assert state["calls"] == 256


def test_final_artifact_ceiling_includes_serialized_results(consumer, monkeypatch):
    cfg, state, clock, root = consumer
    state["feasible"] = False
    actual = assay._finish_development

    def finish(config, report, started):
        # All model work fits. Only the terminal summaries/receipt exhaust the remaining room.
        config.max_artifact_bytes = assay.artifact_bytes(config) + 1
        return actual(config, report, started)

    monkeypatch.setattr(assay, "_finish_development", finish)
    result = assay.run_development(cfg, Path("unused.yaml"))
    assert result["decision"] == "stop-resource-failure"
    assert result["new_artifact_bytes"] == assay.artifact_bytes(cfg)
    assert "artifact ceiling including terminal serialization" in result["resource_failures"]
