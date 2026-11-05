"""Actual native result consumer on invented metadata; no model/remote execution."""

import importlib.util
import json
import subprocess
from dataclasses import asdict
from pathlib import Path

import pytest

from evalaware.sft import coordinator as co
from evalaware.sft.recovery import digest, file_sha, load_recovery_config
from evalaware.sft.recovery_smoke import (
    admit_native,
    load_native_smoke,
    native_command,
    native_retention_script,
)


def _helper():
    path = Path(__file__).with_name("test_durable_runner.py")
    spec = importlib.util.spec_from_file_location("native_admission_fixture", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def fixture(tmp_path, monkeypatch):
    helpers = _helper()
    r, _, _ = helpers._runner(tmp_path, monkeypatch)
    r.test_lock_sha = "b" * 64
    monkeypatch.setattr(co, "lock_sha256", lambda _: r.test_lock_sha)
    config, operational = load_native_smoke(), load_recovery_config()
    commit = "a" * 40
    review = tmp_path / "preuse.json"
    helpers.put(
        review,
        dict(
            verdict="pass",
            allow_native_smoke=True,
            source_commit=commit,
            native_config_sha256=digest(asdict(config)),
        ),
    )
    inner, outer = native_command(
        r.config, name=config.run_name, commit=commit, preuse_sha256=file_sha(review)
    )
    folder = tmp_path / "fetched"
    helpers.host(folder, r, config.run_name, inner, outer, commit, seconds=config.max_wall_seconds)
    manifest = json.loads((folder / "manifest.json").read_text())
    manifest["inputs"]["native_preuse_review_sha256"] = file_sha(review)
    helpers.put(folder / "manifest.json", manifest)
    summary = dict(
        pass_=True,
        source_commit=commit,
        native_config_sha256=digest(asdict(config)),
        wall_seconds=90,
        retained_artifact_bytes=100,
        conditions={},
    )
    summary["pass"] = summary.pop("pass_")
    paths = {}
    for condition in config.conditions:
        summary["conditions"][condition] = dict(
            pass_=True,
            full_state_exact=True,
            continuous_full_state_exact=True,
            nominal_steps=config.steps,
            parameters=operational.trainable_parameters,
            trainable_dtype="float32",
            moment_dtypes=["torch.float32"],
            wrong_seed_rejected=True,
            state_bytes=operational.state_bytes,
            max_canonical_io_seconds=1.0,
            max_checkpoint_io_seconds=2.0,
            restore_io_seconds=1.0,
            max_physical_event_io_seconds=0.001,
        )
        summary["conditions"][condition]["pass"] = summary["conditions"][condition].pop("pass_")
        for phase in ("", "uninterrupted/"):
            headers = []
            for step in (config.committed_step, config.steps):
                proof = dict(path=f"canonical/step-{step}", sha256="c" * 64)
                headers.append(dict(step=step, identity_sha256="d" * 64, canonical=proof))
                paths[f"native/{condition}/{phase}{proof['path']}/adapter_model.safetensors"] = (
                    proof["sha256"]
                )
            helpers.put(
                folder / "native" / condition / phase / "recovery/retirement.json",
                dict(final_step=config.steps, identity_sha256="d" * 64, generation_headers=headers),
            )
        helpers.put(
            folder / "native" / condition / "managed-reference/retirement.json",
            dict(canonical=dict(sha256="c" * 64)),
        )
    helpers.put(folder / "native/summary.json", summary)
    kwargs = dict(
        commit=commit,
        preuse_review=review,
        remote_sha256=paths.__getitem__,
        managed_states_absent=True,
        retained_remote_bytes=101,
    )
    return folder, r.config, kwargs, summary, helpers.put


def test_native_admission_checks_actual_supervisor_host_retention_and_numerical_manifest(
    tmp_path, monkeypatch
):
    folder, study, kwargs, _, _ = fixture(tmp_path, monkeypatch)
    result = admit_native(folder, study, **kwargs)
    assert result["pass"] and len(result["canonical_weight_paths"]) == 4
    assert result["host_healthy"] and result["managed_payloads_retired"]
    (folder / "launch.sh").write_text("unreviewed launch")
    with pytest.raises(ValueError):
        admit_native(folder, study, **kwargs)


@pytest.mark.parametrize(
    "defect",
    [
        "negative-bytes",
        "short-state",
        "nan-io",
        "missing-parity",
        "future-wall",
        "missing-state-size",
        "retained",
        "wrong-weight",
    ],
)
def test_native_admission_refuses_malformed_or_incomplete_result(tmp_path, monkeypatch, defect):
    folder, study, kwargs, summary, put = fixture(tmp_path, monkeypatch)
    if defect == "negative-bytes":
        summary["retained_artifact_bytes"] = -1
    elif defect == "short-state":
        summary["conditions"]["open"]["state_bytes"] = 1
    elif defect == "nan-io":
        summary["conditions"]["open"]["max_checkpoint_io_seconds"] = float("nan")
    elif defect == "missing-parity":
        summary["conditions"]["blocked"]["continuous_full_state_exact"] = False
    elif defect == "future-wall":
        summary["wall_seconds"] = 101
    elif defect == "missing-state-size":
        del summary["conditions"]["open"]["state_bytes"]
    elif defect == "retained":
        kwargs["managed_states_absent"] = False
    else:
        kwargs["remote_sha256"] = lambda _: "e" * 64
    put(folder / "native/summary.json", summary)
    with pytest.raises(ValueError):
        admit_native(folder, study, **kwargs)


def test_native_retention_probe_never_certifies_failed_inspection_clean(tmp_path):
    fake = tmp_path / "find"
    fake.write_text("#!/bin/sh\nexit 1\n")
    fake.chmod(0o700)
    import os

    result = subprocess.run(
        ["bash", "-c", native_retention_script("native")],
        env={**os.environ, "PATH": str(tmp_path) + ":" + os.environ["PATH"]},
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=2,
    )
    assert result.returncode != 0 and "clean" not in result.stdout
    fake.write_text("#!/bin/sh\necho state.pt\n")
    result = subprocess.run(
        ["bash", "-c", native_retention_script("native")],
        env={**os.environ, "PATH": str(tmp_path) + ":" + os.environ["PATH"]},
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=2,
    )
    assert result.returncode == 0 and result.stdout.strip() == "retained"
