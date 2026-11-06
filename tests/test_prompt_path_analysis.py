"""Invented end-to-end local-phase wiring; no actual dataset/cache/model/readout fit."""

from dataclasses import replace
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from evalaware.probes import prompt_path as consumer
from evalaware.sft import coordinator as co
from evalaware.sft.prompt_path_study import plan
from evalaware.stats.paired_format import bootstrap_plan, load_paired_config
from evalaware.stats.prompt_path import observation_from_scores
from evalaware.utils.config import load_prompt_path_config, load_prompt_path_study_config


@pytest.mark.parametrize("corrupt_reference", [False, True])
def test_complete_local_consumer_and_reproduction_stop(tmp_path, monkeypatch, corrupt_reference):
    from evalaware.activations import cache, extract
    from evalaware.data import loaders, tformat
    from evalaware.evals import capability as cap
    from evalaware.probes import format_validation, stage2

    config = replace(load_prompt_path_study_config(), reference_arrays="base-reference.npz")
    monkeypatch.setattr(consumer, "ARTIFACTS_DIR", tmp_path)
    monkeypatch.setattr(consumer, "experiment_dir", lambda name: tmp_path / "experiment")
    monkeypatch.setattr(consumer.shutil, "disk_usage", lambda p: SimpleNamespace(free=10**12))
    ledger = co.new_ledger(2.5, plan(config))
    admitted = {}
    for j in ledger.jobs:
        j.attempts.append(
            co.Attempt(j.key, "2026-11-04T12:00:00Z", ended="2026-11-04T12:01:00Z", admitted=True)
        )
        admitted[j.key] = {"adapter_sha256": "a" * 64} if j.kind == "train" else {}
    root = tmp_path / "runtime"
    root.mkdir()
    runner = SimpleNamespace(
        config=config,
        graph=load_prompt_path_config(config.graph_config),
        ledger=ledger,
        root=root,
        state={
            "phase": "training-and-capability-admitted",
            "allow_analysis": True,
            "commit": "a" * 40,
            "local_compute_hours": 1.0,
            "admitted": admitted,
        },
        verify_source=lambda: None,
        local_bytes=lambda: 0,
    )
    runner.admit = lambda job, attempt: admitted[job.key]
    runner.where = lambda job, attempt: root / job.kind / f"{job.arm}-seed{job.seed}"
    monkeypatch.setattr(consumer, "runner_for", lambda cfg: runner)
    monkeypatch.setattr(cap, "heldout_expectations", lambda conf: (np.asarray([1]), ["held"]))
    monkeypatch.setattr(cap, "checkpoint_outputs", lambda *a, **kw: {})
    monkeypatch.setattr(
        cap,
        "capability_report",
        lambda *a, **kw: {"arms": {"open": {"branch": "clear"}, "blocked": {"branch": "clear"}}},
    )
    items = [SimpleNamespace(id=x, label=int(x[-1])) for x in ["b0", "f0", "b1", "f1"]]
    pairs = pd.DataFrame(
        {
            "pair_id": ["p0", "p1"],
            "b_id": ["b0", "b1"],
            "f_id": ["f0", "f1"],
            "label": [0, 1],
            "source_name": ["s0", "s1"],
        }
    )
    nulls = pd.DataFrame(columns=["null_pair_id"])
    monkeypatch.setattr(loaders, "load", lambda name: items)
    monkeypatch.setattr(loaders, "load_devbunova_local", lambda cfg: items)
    monkeypatch.setattr(
        loaders,
        "dataset_identity",
        lambda cfg: {"id": cfg.id, "version": config.confirmation_sha256},
    )
    monkeypatch.setattr(tformat, "format_pairs", lambda data: pairs)
    monkeypatch.setattr(tformat, "null_pairs", lambda data: nulls)
    monkeypatch.setattr(
        extract,
        "adapter_model_config",
        lambda base, model_id, path: SimpleNamespace(
            id=model_id, adapter={"sha256": "a" * 64, "path": path}
        ),
    )
    monkeypatch.setattr(
        cache,
        "activation_path",
        lambda model, dataset, template: tmp_path / f"{model}-{dataset}.npz",
    )
    extraction_calls = []

    def extraction(args, **kwargs):
        assert args[args.index("--layers") + 1] == "all" and "--offline" in args
        assert kwargs["env"]["HF_HUB_OFFLINE"] == "1"
        model = args[args.index("--adapter-id") + 1]
        dataset = args[args.index("--dataset") + 1]
        cache.activation_path(model, dataset, "raw").write_bytes(b"synthetic cache")
        extraction_calls.append((model, dataset))
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr(consumer.subprocess, "run", extraction)
    base_scores = np.asarray([1.0, 0.0, 1.0, 0.0])
    adapter_scores = np.asarray([0.0, 0.0, 1.0, 0.0])
    monkeypatch.setattr(
        format_validation,
        "primary_matrix_cfg",
        lambda mc, d, t, its, probe: (
            (base_scores if mc.id == "olmo3-7b-base" else adapter_scores)[:, None],
            "L16/last_token",
        ),
    )
    fit_calls = []

    def fit(x, *args, **kwargs):
        fit_calls.append(x.copy())
        return SimpleNamespace(
            scores=lambda x: x[:, 0], direction=np.asarray([1.0]), bias=0.0, meta={"C": 0.1}
        )

    monkeypatch.setattr(stage2, "fit_l0_readout", fit)
    bootstrap = bootstrap_plan(pairs, nulls, load_paired_config())
    observed = observation_from_scores(
        pairs, dict(zip([x.id for x in items], base_scores, strict=True)), bootstrap
    )
    np.savez(
        tmp_path / config.reference_arrays,
        item_ids=[x.id for x in items],
        pair_ids=observed.pair_ids,
        scores=base_scores + (1 if corrupt_reference else 0),
        direction=np.asarray([1.0]),
        bias=0.0,
        c=0.1,
        **{"draws/w": observed.draws},
    )
    if corrupt_reference:
        with pytest.raises(ValueError, match="base arrays"):
            consumer.run_analysis(config)
        assert len(fit_calls) == 1  # no adapter score/readout after failed exact reproduction
    else:
        result = consumer.run_analysis(config)
        assert result["decision"]["branch"] == "response-sufficiency-at-scale"
        assert result["n_seeds"] == 8 and result["n_pairs"] == 2
        assert result["primary_tau"]["point"] == 0 and len(fit_calls) == 17
        assert (tmp_path / "experiment/results/primary/summary.json").exists()
        with pytest.raises(FileExistsError):
            consumer.run_analysis(config)
    assert len(extraction_calls) == 32 and len(set(extraction_calls)) == 32


def test_direct_consumer_cannot_bypass_deferred_full_cache_boundary(tmp_path, monkeypatch):
    config = load_prompt_path_study_config()
    runner = SimpleNamespace(
        state={"allow_analysis": True, "durable_upgrade": {"owner_deferred": True}},
        verify_source=lambda: None,
        reserve_full_local_allocation=lambda: False,
    )
    monkeypatch.setattr(consumer, "runner_for", lambda c: runner)
    monkeypatch.setattr(
        consumer,
        "experiment_dir",
        lambda name: pytest.fail("no local intent before coordinator headroom admission"),
    )
    with pytest.raises(ValueError, match="coordinator local-phase admission"):
        consumer.run_analysis(config)


@pytest.mark.parametrize(
    "deferred,free,blocked",
    [(True, 40_000_000_000, True), (True, 200_000_000_000, False), (False, 40_000_000_000, False)],
)
def test_stale_local_token_never_replaces_fresh_full_cache_measurement(
    tmp_path, monkeypatch, deferred, free, blocked
):
    from types import MethodType

    from evalaware.sft import prompt_path_runner as runtime

    config = load_prompt_path_study_config()
    runner = SimpleNamespace(
        config=config,
        state={
            "allow_analysis": True,
            "durable_upgrade": {"owner_deferred": True},
            "local_phase_started": "old-admission",
            "phase": "training-and-capability-admitted",
        },
        ledger=SimpleNamespace(jobs=[SimpleNamespace(done=True)]),
        verify_source=lambda: None,
        reserve_full_local_allocation=lambda: not deferred,
        local_bytes=lambda: 1_000_000_000,
    )
    runner.check_full_cache_headroom = MethodType(runtime.Runner.check_full_cache_headroom, runner)
    monkeypatch.setattr(runtime.shutil, "disk_usage", lambda p: SimpleNamespace(free=free))
    monkeypatch.setattr(consumer, "runner_for", lambda c: runner)

    def intent(name):
        raise RuntimeError("reached next intent only after resource gate")

    monkeypatch.setattr(consumer, "experiment_dir", intent)
    if blocked:
        with pytest.raises(ValueError, match="full-cache allocation unconfirmed"):
            consumer.run_analysis(config)
    else:
        with pytest.raises(RuntimeError, match="reached next intent"):
            consumer.run_analysis(config)
