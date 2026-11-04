"""EXP-037 metadata/launch admission tests; no pretrained or random model loading."""

from __future__ import annotations

import json
import os
import subprocess
import time
from dataclasses import asdict, replace

import pytest

from evalaware.sft.prompt_path_7b import (
    admit_next_job,
    check_attempt,
    check_pair,
    check_prefix,
    limited_command,
    training_command,
)
from evalaware.utils.config import (
    load_model_config,
    load_prompt_path_7b_smoke_config,
    load_prompt_path_config,
    load_sft_accounting_config,
    load_sft_arms_config,
    load_sft_recipe,
    load_spark_config,
)


def _prefix(folder, condition):
    config = load_prompt_path_7b_smoke_config()
    graph = load_prompt_path_config(config.graph_config)
    recipe = load_sft_recipe(graph.recipe)
    conf = load_sft_arms_config(graph.arms_config)
    spark = load_spark_config(config.spark)
    q, r = divmod(recipe.data.assistant_token_budget, 122)
    counts = ([q + 1] * r + [q] * (122 - r)) * 2
    ledger = {
        "steps": [{"loss_tokens": x} for x in counts],
        "used_tokens": recipe.data.assistant_token_budget,
        "trained_loss_tokens": sum(counts),
        "dropped_loss_tokens": 0,
        "n_zero_loss": 0,
        "candidate_truncated_tokens": 0,
    }
    steps = [
        {"loss": 2.0, "lr": 0.0001, "grad_norm": 0.5, "loss_tokens": n}
        for n in counts[: config.steps]
    ]
    provenance = {
        "prompt_path": {
            "condition": condition,
            "config": asdict(graph),
            "initial_trainable_sha256": "initial",
            "initial_trainable_parameters": config.expected_trainable_parameters,
        },
        "git_commit": "a" * 40,
        "conversations_sha256": graph.conversations_sha256,
        "template_sha256": conf.identity["a1_template_sha256"],
        "base_revision": load_model_config(recipe.base_model).revision,
        "base_shard_sha256": config.base_shard_sha256,
        "trainer_freeze_sha256": spark.images["trainer"]["pip_freeze_sha256"],
        "torch": "torch",
        "transformers": "transformers",
        "peft": "peft",
        "gpu_mask_preflight": {"pass": True} if condition == "open" else None,
    }
    run = {
        "provenance": provenance,
        "seed": graph.seeds[0],
        "lora_r": recipe.lora.r,
        "layout": asdict(load_sft_accounting_config()),
        "choices": {"optimizer_steps": len(counts), "stop_after": config.steps, "warmup_steps": 8},
        "packed_sha256": "packed",
        "measurements": {"optimizer_steps_run": config.steps},
    }
    folder.mkdir()
    for name, value in [("run", run), ("steps", steps), ("accounting", ledger)]:
        (folder / f"{name}.json").write_text(json.dumps(value))
    return config


def test_paired_metadata_accepts_only_equal_initialization_and_exposure(tmp_path):
    config = _prefix(tmp_path / "open", "open")
    _prefix(tmp_path / "blocked", "blocked")
    a = check_prefix(tmp_path / "open", config=config, condition="open")
    b = check_prefix(tmp_path / "blocked", config=config, condition="blocked")
    check_pair(a, b)
    for key in (
        "seed",
        "packed_sha256",
        "initial_trainable_sha256",
        "actual_loss_tokens",
        "learning_rates",
        "step_loss_tokens",
        "git_commit",
        "identity",
    ):
        bad = {**b, key: "wrong"}
        with pytest.raises(ValueError, match=key):
            check_pair(a, bad)


@pytest.mark.parametrize("failure", ["nan", "targets", "full_scheduler", "source_weights"])
def test_prefix_rejects_numerical_or_schedule_admission_failure(tmp_path, failure):
    folder = tmp_path / "open"
    config = _prefix(folder, "open")
    run = json.loads((folder / "run.json").read_text())
    steps = json.loads((folder / "steps.json").read_text())
    if failure == "nan":
        steps[0]["loss"] = float("nan")
    elif failure == "targets":
        steps[0]["loss_tokens"] += 1
    elif failure == "full_scheduler":
        run["choices"]["optimizer_steps"] = config.steps
    else:
        run["provenance"]["base_shard_sha256"] = {}
    (folder / "run.json").write_text(json.dumps(run))
    (folder / "steps.json").write_text(json.dumps(steps))
    with pytest.raises(ValueError):
        check_prefix(folder, config=config, condition="open")


@pytest.mark.parametrize("role, killed, code", [("trainer", True, 124), ("other", False, 3)])
def test_timeout_cleanup_targets_only_trainer_and_preserves_parent_exit_recording(
    tmp_path, role, killed, code
):
    marker = tmp_path / "killed"
    docker = tmp_path / "docker"
    docker.write_text(
        f'#!/bin/sh\ncase "$1" in\nps) [ -f "{marker}" ] || echo running;;\n'
        f'inspect) echo {role};;\nkill) touch "{marker}";;\nesac\nexit 0\n'
    )
    docker.chmod(0o700)
    from evalaware.utils.paths import REPO_ROOT

    # Exercise the actual staged-host CLI, including its parent exit-code recording.
    wrapper = limited_command(
        "sleep 5",
        container="evalaware-train-exp037",
        seconds=1,
        cleanup_seconds=1,
        code_rel="code",
        host_python="/usr/bin/python3",
    )
    wrapper = wrapper.replace("$HOME/code", str(REPO_ROOT))
    out = subprocess.run(
        ["bash", "-c", wrapper + '\nrc=$?\necho "parent-records $rc"\n'],
        env={**os.environ, "PATH": f"{tmp_path}:{os.environ['PATH']}"},
        capture_output=True,
        text=True,
        check=True,
    )
    assert f"parent-records {code}" in out.stdout
    assert marker.exists() == killed
    with pytest.raises(ValueError):
        limited_command(
            "unused",
            container="bad;name",
            seconds=7200,
            cleanup_seconds=60,
            code_rel="code",
            host_python="/usr/bin/python3",
        )


@pytest.mark.parametrize("stall", ["ps", "inspect", "kill"])
def test_shared_deadline_bounds_stalled_cleanup_and_descendant_pipes(tmp_path, monkeypatch, stall):
    from evalaware.compute.deadline import run_limited

    docker = tmp_path / "docker"
    docker.write_text(
        f'#!/bin/sh\n[ "$1" != {stall} ] || sleep 5\n'
        'case "$1" in\nps) echo running;;\ninspect) echo trainer;;\nesac\n'
    )
    docker.chmod(0o700)
    monkeypatch.setenv("PATH", f"{tmp_path}:{os.environ['PATH']}")
    begin = time.monotonic()
    assert (
        run_limited("sleep 5", container="evalaware-train-exp037", seconds=0.1, cleanup_seconds=0.2)
        == 3
    )
    assert time.monotonic() - begin < 0.8


def test_command_keeps_offline_pins_dedicated_script_and_caps():
    config = load_prompt_path_7b_smoke_config()
    command = training_command(
        load_spark_config(config.spark),
        config,
        code_rel="evalaware/code/commit",
        arms_rel="evalaware/arms/source",
        run_rel="evalaware/runs/smoke",
        container="evalaware-train-exp037",
        condition="open",
        commit="a" * 40,
        smoke_config_name="prompt-path-7b-smoke",
    )
    assert "--network none" in command and "HF_HUB_OFFLINE=1" in command
    assert "scripts/run_prompt_path_7b_smoke.py" in command
    assert "--cleanup-seconds 60" in command and "--seconds 7200" in command
    assert "limit_prompt_path_command.py" in command and "--released" in command
    with pytest.raises(ValueError):
        replace(config, total_wall_seconds=1)


def test_engineering_graph_has_one_excluded_seed_without_weakening_primary_minimum():
    assert load_prompt_path_config("prompt-path-7b-smoke").seeds == [1000]
    with pytest.raises(ValueError):
        replace(load_prompt_path_config(), seeds=[1000])


def test_remaining_resource_admission_has_finite_caps():
    config = load_prompt_path_7b_smoke_config()
    admit_next_job(config, elapsed_seconds=0, remote_bytes=0, planned_bytes=100)
    for kwargs in (
        {"elapsed_seconds": config.total_wall_seconds, "remote_bytes": 0, "planned_bytes": 0},
        {"elapsed_seconds": 0, "remote_bytes": config.remote_bytes_cap, "planned_bytes": 1},
        {"elapsed_seconds": float("nan"), "remote_bytes": 0, "planned_bytes": 0},
    ):
        with pytest.raises(ValueError):
            admit_next_job(config, **kwargs)


@pytest.mark.parametrize(
    "failure",
    [
        None,
        "memory",
        "oom",
        "image",
        "s3",
        "missing_sample",
        "single_long_run",
        "gap",
        "tail",
        "late_first",
        "duplicate",
        "backward",
        "bad_time",
        "no_snapshot_time",
    ],
)
def test_attempt_admission_checks_platform_exit_and_every_memory_sample(tmp_path, failure):
    config = _prefix(tmp_path / "result", "open")
    snapshot = "gpu 610.57.04, 39, 10 W, 2411 MHz\ndgx_os test\nkernel test\noom_kill 0\n"
    (tmp_path / "start.txt").write_text(
        snapshot if failure == "no_snapshot_time" else "time 2000-01-01T00:00:00Z\n" + snapshot
    )
    finish = "01:59:00" if failure == "single_long_run" else "00:04:00"
    (tmp_path / "end.txt").write_text(
        f"time 2000-01-01T{finish}Z\n"
        + (snapshot.replace("oom_kill 0", "oom_kill 1") if failure == "oom" else snapshot)
    )
    (tmp_path / "exit_code").write_text("0")
    mem = 1 if failure == "memory" else 64 * 2**30
    stamps = [946684800 + x for x in (0, 60, 120, 180, 240)]
    if failure == "single_long_run":
        stamps = stamps[:1]
    elif failure == "gap":
        stamps.pop(2)
    elif failure == "tail":
        stamps = stamps[:2]
    elif failure == "late_first":
        stamps = stamps[2:]
    elif failure == "duplicate":
        stamps[2] = stamps[1]
    elif failure == "backward":
        stamps[2] = stamps[1] - 1
    elif failure == "bad_time":
        stamps[2] = "bad"
    monitor = "".join(f"{x}\t{mem}\t39, 10 W, 2411 MHz\n" for x in stamps)
    if failure == "missing_sample":
        monitor += "unreadable\n"
    (tmp_path / "monitor.tsv").write_text(monitor)
    image = load_spark_config(config.spark).images["trainer"]["image_id"]
    (tmp_path / "manifest.json").write_text(
        json.dumps(
            {
                "git_commit": "a" * 40,
                "image_id": "wrong" if failure == "image" else image,
                "s3_receipt": {"passed": failure != "s3"},
            }
        )
    )
    if failure is None:
        assert (
            check_attempt(tmp_path, config=config, condition="open")["platform"]["image_id"]
            == image
        )
    else:
        with pytest.raises(ValueError):
            check_attempt(tmp_path, config=config, condition="open")


@pytest.mark.parametrize("condition", ["open", "blocked"])
def test_prefix_runner_pins_inputs_and_passes_full_schedule_prefix_without_model_load(
    tmp_path, monkeypatch, condition
):
    import hashlib
    from pathlib import Path
    from types import SimpleNamespace

    import huggingface_hub
    import torch

    import evalaware.sft.prompt_path_smoke as sentinel
    import evalaware.utils.config as configs
    from evalaware.sft import arms, template, train
    from evalaware.sft.prompt_path_7b import run_training_prefix

    config = load_prompt_path_7b_smoke_config()
    graph = load_prompt_path_config(config.graph_config)
    conf = configs.load_sft_arms_config(graph.arms_config)
    text = "synthetic template"
    conf = replace(
        conf,
        identity={**conf.identity, "a1_template_sha256": hashlib.sha256(text.encode()).hexdigest()},
    )
    monkeypatch.setattr(configs, "load_sft_arms_config", lambda name: conf)
    tfile = tmp_path / "template"
    tfile.write_text(text)
    payload = b"synthetic weights"
    wfile = tmp_path / "weights"
    wfile.write_bytes(payload)
    hashes = {name: hashlib.sha256(payload).hexdigest() for name in config.base_shard_sha256}
    config = replace(config, base_shard_sha256=hashes)
    monkeypatch.setattr(huggingface_hub, "try_to_load_from_cache", lambda *a, **k: str(wfile))
    freeze = b"synthetic freeze"
    old_read = Path.read_bytes
    monkeypatch.setattr(
        Path, "read_bytes", lambda p: freeze if str(p) == "/opt/trainer-freeze.txt" else old_read(p)
    )
    spark = load_spark_config(config.spark)
    spark = replace(
        spark,
        images={
            **spark.images,
            "trainer": {
                **spark.images["trainer"],
                "pip_freeze_sha256": hashlib.sha256(freeze).hexdigest(),
            },
        },
    )
    monkeypatch.setattr(configs, "load_spark_config", lambda name: spark)
    monkeypatch.setattr(arms, "load_arm", lambda path, sha: [{"synthetic": True}])
    monkeypatch.setattr(template, "base_tokenizer", lambda cfg: "synthetic tokenizer")
    called = {}

    def gpu(*args, **kwargs):
        assert kwargs == {"device": "cuda", "bf16": True}
        return {"pass": True}

    monkeypatch.setattr(sentinel, "run_smoke", gpu)
    monkeypatch.setattr(torch.cuda, "empty_cache", lambda: None)
    monkeypatch.setattr(
        arms, "account_arm", lambda *a, **k: ((), SimpleNamespace(optimizer_steps=244))
    )

    def fake_train(recipe, selected, seed, out, **kwargs):
        called.update(kwargs)
        assert seed == 1000 and selected == [{"synthetic": True}]
        assert kwargs["account"]()[1].optimizer_steps == 244
        return out

    monkeypatch.setattr(train, "run_sft", fake_train)
    out = run_training_prefix(
        config,
        condition=condition,
        conversations=tmp_path / "input",
        template_file=tfile,
        output=tmp_path / "out",
        commit="a" * 40,
    )
    assert out == tmp_path / "out" and called["stop_after"] == 15
    assert called["prompt_path"].smoke_only
    assert called["provenance"]["base_shard_sha256"] == hashes
    assert called["provenance"]["gpu_mask_preflight"] == (
        {"pass": True} if condition == "open" else None
    )
    with pytest.raises(ValueError, match="full schedule"):
        monkeypatch.setattr(
            arms, "account_arm", lambda *a, **k: ((), SimpleNamespace(optimizer_steps=15))
        )
        called["account"]()
