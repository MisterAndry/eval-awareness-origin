"""Submission/flush/incident counterexamples through the actual coordinator consumer."""

import json
import subprocess
import time
from dataclasses import replace
from types import SimpleNamespace

import pytest

from evalaware.sft import coordinator as co
from evalaware.sft import prompt_path_runner as runtime
from evalaware.sft.prompt_path_study import plan
from evalaware.utils.config import (
    load_prompt_path_config,
    load_prompt_path_study_config,
    load_spark_config,
)


def _runner(tmp_path, monkeypatch):
    config = load_prompt_path_study_config()
    r = runtime.Runner.__new__(runtime.Runner)
    r.config = config
    r.plan = plan(config)
    r.spark = load_spark_config(config.spark)
    r.graph = load_prompt_path_config(config.graph_config)
    r.root = tmp_path
    r.path = tmp_path / "ledger.json"
    r.receipts = tmp_path / "receipts"
    r.ledger = co.new_ledger(2.5, r.plan)
    platform = {"driver": "610.57.04", "dgx_os": "7.2.3", "kernel": "kernel"}
    r.state = {
        "commit": "a" * 40,
        "config_sha256": runtime.config_sha(config),
        "source_contract": {},
        "reference_platform": platform,
        "local_compute_hours": 1.0,
        "resources": {},
        "admitted": {},
    }
    poll = {
        "present": 1,
        "wrapper": 1,
        "finalising": None,
        "exit": None,
        "up": 1,
        "now": co.epoch(runtime.now()),
        "samples": 1,
        "last_sample": co.epoch(runtime.now()),
        "min_mem": 40 * 2**30,
        "oom_now": 0,
        "oom_start": 0,
        "oom_end": None,
    }
    seen = []

    def run(script, **kwargs):
        seen.append(script)
        if "image_trainer" in script:
            text = "gpu 610.57.04, 40\ndgx_os 7.2.3\nkernel kernel\n"
            text += "".join(
                f"image_{k} {r.spark.images[k]['image_id']}\n" for k in ("trainer", "eval")
            )
        elif "docker stop" in script:
            text = "stopped\n"
        else:
            text = "".join(f"{k} {v if v is not None else 'none'}\n" for k, v in poll.items())
        result = SimpleNamespace(stdout=text)
        result.check = lambda: result
        return result

    r.acc = SimpleNamespace(run=run, probe=lambda: SimpleNamespace())
    r.local_bytes = lambda: 0
    r.remote_bytes = lambda: 100
    monkeypatch.setattr(runtime, "free_machine_failures", lambda *a, **k: [])
    monkeypatch.setattr(
        runtime.shutil, "disk_usage", lambda p: SimpleNamespace(free=157_000_000_000)
    )
    return r, poll, seen


def test_unknown_submission_is_persisted_before_transport_and_never_launched_twice(
    tmp_path, monkeypatch
):
    r, poll, seen = _runner(tmp_path, monkeypatch)
    calls = []

    def child(*args):
        saved = json.loads(r.path.read_text())
        assert saved["ledger"]["jobs"][0]["attempts"][0]["run"] == "open-seed0-exp038"
        assert saved["resources"]["open-seed0-exp038"]["job_wall_seconds"] == 72000
        calls.append(args)
        return subprocess.CompletedProcess(args, 75, "", "transport unavailable")

    r.child = child
    assert r.step() == 0
    assert len(calls) == 1 and len(r.ledger.jobs[0].attempts) == 1
    assert r.step() == 0  # real active-attempt poll path, not a second submission
    assert len(calls) == 1 and any("present" in x for x in seen)


def test_unverified_flush_is_durable_and_blocks_all_later_launches(tmp_path, monkeypatch):
    r, poll, seen = _runner(tmp_path, monkeypatch)
    monkeypatch.setattr(runtime, "free_machine_failures", lambda *a, **k: ["memory"])
    monkeypatch.setattr(runtime, "memory_only", lambda failures: True)
    calls = []

    def child(*args):
        saved = json.loads(r.path.read_text())
        assert saved["ledger"]["flush_pending"] is not None
        assert args[0] == "flush"
        calls.append(args)
        return subprocess.CompletedProcess(args, 3, "unverified", "")

    r.child = child
    assert r.step() == 3 and r.ledger.flush_pending is not None
    assert r.step() == 3 and len(calls) == 1
    assert not any(j.attempts for j in r.ledger.jobs)


def test_verified_flush_not_repeated_when_it_does_not_restore_resource_admission(
    tmp_path, monkeypatch
):
    r, poll, seen = _runner(tmp_path, monkeypatch)
    monkeypatch.setattr(runtime, "free_machine_failures", lambda *a, **k: ["memory"])
    monkeypatch.setattr(runtime, "memory_only", lambda failures: bool(failures))
    calls = []
    r.child = lambda *args: calls.append(args) or subprocess.CompletedProcess(args, 0, "ok", "")
    assert r.step() == 0 and len(calls) == 1
    assert r.step() == 0 and len(calls) == 1
    monkeypatch.setattr(runtime, "now", lambda: "2099-01-01T00:00:00Z")
    assert r.step() == 3 and len(calls) == 1


def test_memory_incident_stops_only_the_named_owned_container(tmp_path, monkeypatch):
    r, poll, seen = _runner(tmp_path, monkeypatch)
    a = co.Attempt("open-seed0-exp038", runtime.now())
    r.ledger.jobs[0].attempts.append(a)
    poll["min_mem"] = 7 * 2**30
    r.child = lambda *a: pytest.fail("must not launch/fetch another job")
    assert r.step() == 3
    stop = [s for s in seen if "docker stop" in s]
    assert len(stop) == 1 and "evalaware-train-open-seed0-exp038" in stop[0]
    assert "label=evalaware.role" in stop[0]
    assert r.ledger.pending_stop is None and r.ledger.stopped


def test_cli_timeout_kills_descendants_and_preserves_unknown_outcome(tmp_path, monkeypatch):
    r, _, _ = _runner(tmp_path, monkeypatch)
    r.config = replace(r.config, operation_timeout_seconds=1, cleanup_seconds=1)
    fake = tmp_path / "uv"
    fake.write_text("#!/bin/sh\nsleep 5\n")
    fake.chmod(0o700)
    import os

    monkeypatch.setenv("PATH", str(tmp_path) + ":" + os.environ["PATH"])
    begin = time.monotonic()
    assert r.child("check").returncode == 75
    assert time.monotonic() - begin < 2.5


def test_completion_hands_off_without_scoring_w_or_launching_successors(tmp_path, monkeypatch):
    r, _, _ = _runner(tmp_path, monkeypatch)
    for j in r.ledger.jobs:
        j.attempts.append(
            co.Attempt(j.key, "2026-11-04T12:00:00Z", ended="2026-11-04T12:01:00Z", admitted=True)
        )
    r.child = lambda *a: pytest.fail("must not score or start another family")
    assert r.step() == 4 and r.state["phase"] == "training-and-capability-admitted"
    r.state["phase"] = "awaiting-independent-result-review"
    assert r.step() == 4 and r.state["phase"] == "awaiting-independent-result-review"


def test_local_phase_refuses_missing_gate_and_bounds_its_entire_child_group(tmp_path, monkeypatch):
    import os

    r, _, _ = _runner(tmp_path, monkeypatch)
    r.state["phase"] = "training-and-capability-admitted"
    assert r.local_phase() == 3
    r.ledger.stopped = None
    r.state["allow_analysis"] = True
    r.state["local_compute_hours"] = 0.0
    r.config = replace(
        r.config, local_compute_hours=0.0006, analysis_reserve_hours=0.00001, cleanup_seconds=1
    )
    r.state["config_sha256"] = runtime.config_sha(r.config)
    fake = tmp_path / "uv"
    fake.write_text('#!/bin/sh\ntrap "" TERM\nsleep 5\n')
    fake.chmod(0o700)
    monkeypatch.setenv("PATH", str(tmp_path) + ":" + os.environ["PATH"])
    resultdir = tmp_path / "experiment"
    (resultdir / "results").mkdir(parents=True)
    monkeypatch.setattr(runtime, "experiment_dir", lambda name: resultdir)
    begin = time.monotonic()
    assert r.local_phase() == 3
    assert time.monotonic() - begin < 3.5
    outcome = json.loads((resultdir / "results/local-phase-outcome.json").read_text())
    assert outcome["exit_code"] == 124 and not outcome["admitted"]
    assert r.local_phase() == 3  # an existing intent never becomes another final check
