"""Offline resource/submission/reconnect/real-subprocess fake-Docker safety integration."""

from __future__ import annotations

import json
import os

import pytest

from evalaware.compute import watchdog
from evalaware.sft.durable_training import (
    DurableJob,
    admit_resources,
    guarded_command,
    verify_history,
)
from evalaware.sft.recovery import digest, load_recovery_config


def resources(config, **changes):
    values = dict(
        spent_spark_hours=17.2,
        spent_local_hours=0.1,
        remaining_job_seconds=72000,
        conservative_work_seconds=60000,
        recovery_io_seconds=500,
        local_new_bytes=0,
        local_free_bytes=100000000000,
        remote_new_bytes=0,
        remote_free_bytes=300000000000,
        next_artifact_bytes=15000000000,
    )
    values.update(changes)
    return admit_resources(config, **values)


def history(config, *, code=0, reason="command-exit", elapsed=100, run="open-seed1"):
    common = dict(container=f"evalaware-train-{run}", role="trainer")
    first = dict(
        event="start",
        time=1000.0,
        elapsed=0.0,
        available=100 * 2**30,
        oom=0,
        seconds=72000,
        cleanup_seconds=60,
        interval_seconds=config.watchdog_interval_seconds,
        floor=config.min_available_bytes,
        **common,
    )
    records = [first]
    for step in range(10, elapsed + 1, 10):
        records.append(
            dict(
                event="sample",
                time=1000.0 + step,
                elapsed=float(step),
                available=100 * 2**30,
                oom=0,
                **common,
            )
        )
    records.append(
        dict(
            event="end",
            time=1000.0 + elapsed,
            elapsed=float(elapsed),
            reason=reason,
            code=code,
            cleaned=True,
            **common,
        )
    )
    return records


def job(tmp_path):
    config = load_recovery_config()
    identity = dict(
        source_commit="a" * 40,
        seed=1,
        condition="open",
        base_sha256="b" * 64,
        recipe_sha256="c" * 64,
        input_sha256="d" * 64,
        schedule_sha256="e" * 64,
        platform_sha256="f" * 64,
    )
    gate = dict(
        verdict="pass",
        allow_future_source=True,
        source_commit="a" * 40,
        recovery_config_sha256=digest(config.__dict__),
        native_smoke_pass=True,
        native_smoke_sha256="0" * 64,
    )
    return DurableJob.create(
        tmp_path / "job.json",
        config,
        identity=identity,
        gate=gate,
        previous_charged_spark_hours=17.2,
    )


def test_unknown_submission_disconnect_and_reconnect_never_resubmit(tmp_path):
    controller = job(tmp_path)
    called = []

    def fake_transport():
        saved = json.loads(controller.path.read_text())
        assert saved["phase"] == "submitted-unknown"
        assert len(saved["segments"]) == 1
        called.append("ssh-timeout-after-remote-acceptance")
        raise ConnectionError("synthetic lost reply")

    with pytest.raises(ConnectionError):
        controller.submit(
            "open-seed1",
            "pinned Docker + watchdog",
            fake_transport,
            resource_receipt=resources(controller.config),
        )
    controller.disconnected()
    assert controller.state["phase"] == "paused-disconnected"
    with pytest.raises(ValueError, match="pending"):
        controller.submit(
            "open-seed1", "anything", fake_transport, resource_receipt=resources(controller.config)
        )
    assert controller.reconnect(lambda: {"up": 1, "exit": None}) == "poll-only"
    assert controller.reconnect(lambda: {"up": 0, "exit": 0}) == "paused-unknown"
    assert controller.reconnect(lambda: {"up": 0, "exit": 0}, history(controller.config)) == (
        "ended-needs-normal-admission"
    )
    assert called == ["ssh-timeout-after-remote-acceptance"]
    assert controller.remaining_seconds() == 71900


def test_exactly_one_full_state_continuation_cumulative_cap_and_charge(tmp_path):
    controller = job(tmp_path)
    cfg = controller.config
    controller.submit("open-seed1", "first", lambda: None, resource_receipt=resources(cfg))
    records = history(cfg, code=75, reason="command-exit")
    controller.reconnect(lambda: {"up": 0, "exit": 75}, records)
    checkpoint = {"step": 2, "state_sha256": "a" * 64}
    inspection = dict(
        infrastructure_only=True,
        previous_history_sha256=digest(records),
        checkpoint_sha256=digest(checkpoint),
        numerical_identity_pass=True,
    )
    controller.submit(
        "open-seed1-recovery1",
        "exact full-state continuation",
        lambda: None,
        resource_receipt=resources(
            cfg, remaining_job_seconds=71900, spent_spark_hours=17.2 + 100 / 3600
        ),
        resume_header=checkpoint,
        inspected_failure=inspection,
    )
    assert controller.state["segments"][0]["elapsed_seconds"] == 100
    assert controller.state["segments"][1]["resume_header"]["step"] == 2
    records2 = history(cfg, code=75, run="open-seed1-recovery1")
    records2[0]["seconds"] = 71900
    controller.reconnect(lambda: {"up": 0, "exit": 75}, records2)
    with pytest.raises(ValueError, match="exhausted"):
        controller.submit(
            "recovery2",
            "never",
            lambda: pytest.fail("repeated"),
            resource_receipt=resources(cfg, remaining_job_seconds=71800),
            resume_header=checkpoint,
            inspected_failure=inspection,
        )
    assert controller.remaining_seconds() == 71800


@pytest.mark.parametrize(
    "change",
    [
        dict(remote_new_bytes=190000000000),
        dict(local_free_bytes=30000000000),
        dict(spent_spark_hours=399),
        dict(remaining_job_seconds=1000),
        dict(recovery_io_seconds=0),
    ],
)
def test_recovery_admission_rejects_io_peak_or_exhausted_budget(change):
    with pytest.raises(ValueError):
        resources(load_recovery_config(), **change)


def test_complete_history_retains_adverse_samples_and_gaps():
    cfg = load_recovery_config()
    clean = history(cfg)
    assert verify_history(
        clean, config=cfg, container="evalaware-train-open-seed1", role="trainer", seconds=72000
    )["healthy"]
    for mutation in ("ram", "oom", "gap", "role", "cleanup", "no-end"):
        records = json.loads(json.dumps(clean))
        if mutation == "ram":
            records[1]["available"] = 1
        elif mutation == "oom":
            records[1]["oom"] = 1
        elif mutation == "gap":
            records = [records[0], records[-2], records[-1]]
        elif mutation == "role":
            records[1]["role"] = "other"
        elif mutation == "cleanup":
            records[-1]["cleaned"] = False
        else:
            records.pop()
        with pytest.raises(ValueError):
            verify_history(
                records,
                config=cfg,
                container="evalaware-train-open-seed1",
                role="trainer",
                seconds=72000,
            )


def test_guarded_command_uses_separate_stdlib_watchdog_and_remaining_cap():
    cfg = load_recovery_config()
    command = guarded_command(
        "docker run offline",
        code_rel="project/code/" + "a" * 40,
        host_python="/usr/bin/python3",
        run_rel="project/runs/test",
        container="evalaware-train-test",
        role="trainer",
        remaining_seconds=3600,
        config=cfg,
    )
    assert "guard_spark_command.py" in command and "--seconds 3600" in command
    assert "--min-available-bytes 8589934592" in command
    assert "watchdog.jsonl" in command
    with pytest.raises(ValueError):
        guarded_command(
            "anything",
            code_rel="project",
            host_python="python3",
            run_rel="runs",
            container="some-user-container",
            role="trainer",
            remaining_seconds=72001,
            config=cfg,
        )


@pytest.mark.parametrize("incident", ["healthy", "ram", "oom", "timeout", "wrong-role"])
def test_real_subprocess_fake_docker_watchdog_without_mac(tmp_path, monkeypatch, incident):
    # Actual deadline._docker subprocess interface; stand-in executable never contacts Docker.
    docker = tmp_path / "docker"
    log = tmp_path / "docker.log"
    running = tmp_path / "running"
    running.touch()
    docker.write_text("""#!/bin/sh
printf '%s\\n' "$*" >> "$FAKE_DOCKER_LOG"
case "$1" in
  ps) if [ -e "$FAKE_DOCKER_RUNNING" ]; then echo owned; fi ;;
  inspect) echo "$FAKE_DOCKER_ROLE" ;;
  kill) rm "$FAKE_DOCKER_RUNNING" ;;
esac
""")
    docker.chmod(0o700)
    monkeypatch.setenv("PATH", str(tmp_path) + os.pathsep + os.environ["PATH"])
    monkeypatch.setenv("FAKE_DOCKER_LOG", str(log))
    monkeypatch.setenv("FAKE_DOCKER_RUNNING", str(running))
    monkeypatch.setenv("FAKE_DOCKER_ROLE", "other" if incident == "wrong-role" else "trainer")
    monkeypatch.setattr(
        watchdog, "_kill_group", lambda process: process.kill() if process.poll() is None else None
    )
    samples = iter(
        [(100 * 2**30, 0), (1 if incident == "ram" else 100 * 2**30, 1 if incident == "oom" else 0)]
    )
    monkeypatch.setattr(watchdog, "host_health", lambda: next(samples, (100 * 2**30, 0)))
    result = watchdog.run_guarded(
        "sleep .02",
        container="evalaware-train-test",
        expected_role="trainer",
        seconds=0.005 if incident == "timeout" else 1,
        cleanup_seconds=5,
        interval_seconds=0.01,
        min_available_bytes=8 * 2**30,
        journal=tmp_path / "watch.jsonl",
    )
    records = [json.loads(line) for line in (tmp_path / "watch.jsonl").read_text().splitlines()]
    assert records[0]["event"] == "start" and records[-1]["event"] == "end"
    assert result == (0 if incident == "healthy" else 124 if incident == "timeout" else 3)
    calls = log.read_text()
    assert "name=^/evalaware-train-test$" in calls
    if incident == "wrong-role":
        assert "kill " not in calls and running.exists()
    else:
        assert "kill evalaware-train-test" in calls and not running.exists()


@pytest.mark.parametrize("role", ["trainer", "eval"])
def test_actual_shell_expands_remote_home_for_watchdog_journal(tmp_path, role):
    import subprocess
    import sys

    fake_python = tmp_path / "fake host python"
    fake_python.write_text(
        "#!"
        + sys.executable
        + "\nimport json,os,sys\n"
        + 'print(json.dumps({"args":sys.argv[1:],"pythonpath":os.environ["PYTHONPATH"]}))\n'
    )
    fake_python.chmod(0o700)
    command = guarded_command(
        "echo safe",
        code_rel="evalaware/code/exact",
        host_python=str(fake_python),
        run_rel="evalaware/runs/actual",
        container="evalaware-train-actual",
        role=role,
        remaining_seconds=30,
        config=load_recovery_config(),
    )
    output = subprocess.run(
        ["bash", "-c", command], check=True, capture_output=True, text=True, timeout=5
    )
    reading = json.loads(output.stdout)
    journal = reading["args"][reading["args"].index("--journal") + 1]
    assert journal == os.environ["HOME"] + "/evalaware/runs/actual/watchdog.jsonl"
    assert "$HOME" not in journal
    assert reading["pythonpath"] == os.environ["HOME"] + "/evalaware/code/exact/src"
    assert (
        reading["args"][0]
        == os.environ["HOME"] + "/evalaware/code/exact/scripts/guard_spark_command.py"
    )
    assert reading["args"][reading["args"].index("--command") + 1] == "echo safe"


def test_deferred_future_cache_policy_requires_explicit_bool():
    from dataclasses import replace

    cfg = load_recovery_config()
    assert cfg.defer_future_cache_headroom is True
    assert replace(cfg, defer_future_cache_headroom=False).defer_future_cache_headroom is False
    with pytest.raises(ValueError, match="future-cache headroom timing"):
        replace(cfg, defer_future_cache_headroom="later")
