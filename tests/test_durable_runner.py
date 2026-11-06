"""Real legacy/new coordinator/CLI/admission joins, with fake transport and no models/W."""

from __future__ import annotations

import contextlib
import datetime as dt
import hashlib
import io
import json
import subprocess
import sys
import time
from dataclasses import asdict, replace
from pathlib import Path

import pytest

from evalaware.compute.spark import RemoteResult, SparkUnreachableError
from evalaware.sft import coordinator as co
from evalaware.sft import durable_runner as future
from evalaware.sft import prompt_path_runner as runtime
from evalaware.sft import spark_run as sr
from evalaware.sft.durable_training import DurableJob
from evalaware.sft.prompt_path_training import command, supervise
from evalaware.sft.recovery import (
    RecoveryStore,
    archive_physical_tail,
    digest,
    load_recovery_config,
)
from evalaware.sft.recovery_smoke import load_native_smoke
from evalaware.utils.config import (
    load_capability_config,
    load_model_config,
    load_prompt_path_7b_smoke_config,
    load_sft_accounting_config,
    load_sft_arms_config,
    load_sft_recipe,
)


def helper(filename, name):
    import importlib.util

    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(filename))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


_runner = helper("test_prompt_path_runner.py", "durable_test_runner_base")._runner
_driver = helper("test_sft_spark_run.py", "durable_test_driver_base")._driver

LEGACY = "4a2d6ba38430bdb318c99e8dad747489dc4a6323"


def put(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value))


def stamp(value):
    return dt.datetime.fromtimestamp(value, dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def host(folder, runner, run, inner, outer, source, *, code=0, start=None, seconds=72000):
    start = int(time.time()) - 102 if start is None else start
    folder.mkdir(parents=True, exist_ok=True)
    platform = runner.state["reference_platform"]
    snapshot = (
        f"gpu {platform['driver']}, 39, 10 W, 2411 MHz\n"
        f"dgx_os {platform['dgx_os']}\nkernel {platform['kernel']}\noom_kill 0\n"
    )
    (folder / "start.txt").write_text("time " + stamp(start) + "\n" + snapshot)
    (folder / "end.txt").write_text("time " + stamp(start + 100) + "\n" + snapshot)
    (folder / "exit_code").write_text(str(code))
    (folder / "monitor.tsv").write_text(
        "".join(f"{start + second}\t{100 * 2**30}\t39, 10 W, 2411 MHz\n" for second in (0, 60, 100))
    )
    (folder / "train.log").write_text("immutable physical output\n")
    manifest = dict(
        run=run,
        git_commit=source,
        uv_lock_sha256=runner.test_lock_sha,
        command=inner,
        supervised_command=outer,
        s3_receipt={"passed": True},
        image_id=runner.spark.images["trainer"]["image_id"],
        inputs={
            "code_archive": source,
            "conversations_sha256": runner.graph.conversations_sha256,
            "eval_items_sha256": load_capability_config(
                runner.config.capability_config
            ).heldout_nll["file_sha256"],
        },
    )
    put(folder / "manifest.json", manifest)
    rel = sr.sft_root(runner.spark) + "/runs/" + run
    body = (
        sr.launch_script(outer, rel)
        .split("<<'EVALAWARE_EOF'\n", 1)[1]
        .split("EVALAWARE_EOF\n", 1)[0]
    )
    (folder / "launch.sh").write_text(body)
    if "guard_spark_command" in outer:
        cfg = load_recovery_config()
        common = dict(container="evalaware-train-" + run, role="trainer")
        records = [
            dict(
                event="start",
                time=float(start),
                elapsed=0.0,
                available=100 * 2**30,
                oom=0,
                seconds=seconds,
                cleanup_seconds=60,
                interval_seconds=cfg.watchdog_interval_seconds,
                floor=cfg.min_available_bytes,
                **common,
            )
        ]
        records += [
            dict(
                event="sample",
                time=float(start + k),
                elapsed=float(k),
                available=100 * 2**30,
                oom=0,
                **common,
            )
            for k in range(10, 101, 10)
        ]
        records += [
            dict(
                event="end",
                time=float(start + 100),
                elapsed=100.0,
                reason="command-exit",
                code=code,
                cleaned=True,
                **common,
            )
        ]
        (folder / "watchdog.jsonl").write_text("".join(json.dumps(row) + "\n" for row in records))


def result(folder, runner, source, *, resumed=None, identity_sha=None):
    recipe = load_sft_recipe(runner.graph.recipe)
    pins = load_prompt_path_7b_smoke_config(runner.config.smoke_config)
    conf = load_sft_arms_config(runner.graph.arms_config)
    cap = load_capability_config(runner.config.capability_config)
    accounting = {
        "digest": "synthetic accounting",
        "seed": 0,
        "steps": [{"epoch": k // 122, "loss_tokens": 100} for k in range(244)],
        "dropped_loss_tokens": 0,
        "n_zero_loss": 0,
        "candidate_truncated_tokens": 0,
    }
    spec = dict(
        step_ledger_sha256=hashlib.sha256(
            json.dumps(accounting["steps"], sort_keys=True).encode()
        ).hexdigest(),
        packed_sha256="d" * 64,
        optimizer_steps=244,
        trained_loss_tokens=24400,
    )
    runner.config = replace(
        runner.config, expected_accounting={**runner.config.expected_accounting, 0: spec}
    )
    runner.state["config_sha256"] = runtime.config_sha(runner.config)
    steps = [{"loss": 1.0, "lr": 0.001, "grad_norm": 0.1, "loss_tokens": 100} for _ in range(244)]
    provenance = {
        "arm": runner.graph.source_arm,
        "config": runner.graph.arms_config,
        "conversations_sha256": runner.graph.conversations_sha256,
        "git_commit": source,
        "eval_items_sha256": cap.heldout_nll["file_sha256"],
        "torch": "native fixture",
        "transformers": "native fixture",
        "peft": "native fixture",
        "trainer_freeze_sha256": runner.spark.images["trainer"]["pip_freeze_sha256"],
        "base_shard_sha256": pins.base_shard_sha256,
        "base_revision": load_model_config(recipe.base_model).revision,
        "template_sha256": conf.identity["a1_template_sha256"],
        "prompt_path": {
            "config": asdict(runner.graph),
            "condition": "open" if source == LEGACY else "blocked",
            "initial_trainable_sha256": "1" * 64,
            "initial_trainable_parameters": pins.expected_trainable_parameters,
        },
    }
    weights = folder / "result/adapter/adapter_model.safetensors"
    weights.parent.mkdir(parents=True, exist_ok=True)
    weights.write_bytes(b"one canonical final adapter")
    measurements = dict(
        optimizer_steps_run=244,
        train_seconds=100,
        adapter_sha256=hashlib.sha256(weights.read_bytes()).hexdigest(),
    )
    if source != LEGACY:
        measurements["recovery"] = dict(
            config=asdict(load_recovery_config()),
            resumed_from_step=resumed,
            committed_step=244,
            identity_sha256=identity_sha,
        )
    run = dict(
        seed=0,
        provenance=provenance,
        measurements=measurements,
        choices=dict(stop_after=None, optimizer_steps=244),
        lora_r=recipe.lora.r,
        layout=asdict(load_sft_accounting_config(conf.accounting)),
        accounting_digest=accounting["digest"],
        packed_sha256=spec["packed_sha256"],
    )
    put(folder / "result/run.json", run)
    put(folder / "result/accounting.json", accounting)
    put(folder / "result/steps.json", steps)
    (folder / "result/steps.jsonl").write_text(
        "".join(json.dumps({"step": k + 1, **row}) + "\n" for k, row in enumerate(steps))
    )
    return measurements["adapter_sha256"]


def setup_boundary(tmp_path, monkeypatch):
    r, poll, seen = _runner(tmp_path / "runtime", monkeypatch)
    r.root.mkdir()
    r.state["reference_platform"]["image_id"] = r.spark.images["trainer"]["image_id"]
    r.state["commit"] = LEGACY
    r.path = r.root / "coordinator-ledger.json"
    r.receipts = r.root / "receipts"
    old = r.ledger.jobs[0]
    old.attempts = [
        co.Attempt(
            "open-seed0-exp038",
            stamp(time.time() - 7300),
            ended=stamp(time.time() - 7200),
            exit_code=137,
            admitted=False,
        ),
        co.Attempt(
            "open-seed0-retry1-exp038",
            stamp(time.time() - 3600),
            ended=stamp(time.time() - 3500),
            exit_code=0,
            admitted=True,
        ),
    ]
    r.test_lock_sha = hashlib.sha256(b"fixture lock").hexdigest()
    monkeypatch.setattr(co, "lock_sha256", lambda commit: r.test_lock_sha)
    folder = r.where(old, old.attempts[-1])
    result(folder, r, LEGACY)
    inner = command(r.config, condition="open", seed=0, run=old.attempts[-1].run, commit=LEGACY)
    outer = supervise(
        r.config, inner, kind="train", run=old.attempts[-1].run, commit=LEGACY, wall_seconds=72000
    )
    host(folder, r, old.attempts[-1].run, inner, outer, LEGACY)
    r.state["resources"][old.attempts[-1].run] = {"job_wall_seconds": 72000}
    r.state["admitted"][old.key] = r.admit(old, old.attempts[-1])  # actual legacy consumer
    r.ledger.stopped = future.OWNER_HOLD
    r.state["future_integration_hold"] = {"run": old.attempts[-1].run, "no_remote_action": True}
    r.save()
    git = tmp_path / "source"
    (git / "src").mkdir(parents=True)
    (git / "src/runtime.txt").write_text("reviewed future runtime")
    (git / "uv.lock").write_bytes(b"fixture lock")
    subprocess.run(["git", "init", "-q"], cwd=git, check=True)
    subprocess.run(["git", "add", "src/runtime.txt", "uv.lock"], cwd=git, check=True)
    subprocess.run(
        [
            "git",
            "-c",
            "user.name=Test",
            "-c",
            "user.email=test@example.invalid",
            "commit",
            "-qm",
            "feat: future runtime fixture",
        ],
        cwd=git,
        check=True,
    )
    source = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=git, text=True).strip()
    monkeypatch.setattr(future, "REPO_ROOT", git)
    monkeypatch.setattr(runtime, "REPO_ROOT", git)
    monkeypatch.setattr(sr, "REPO_ROOT", git)
    native = load_native_smoke()
    payload = dict(
        full_state_exact=True,
        continuous_full_state_exact=True,
        parameters=319815680,
        trainable_dtype="float32",
        nominal_steps=6,
        wrong_seed_rejected=True,
        state_bytes=3837788160,
        max_checkpoint_io_seconds=0.01,
        restore_io_seconds=0.01,
        max_canonical_io_seconds=0.01,
        max_physical_event_io_seconds=0.00001,
    )
    summary = dict(
        pass_=True,
        source_commit=source,
        native_config_sha256=digest(asdict(native)),
        wall_seconds=1,
        conditions={"open": payload, "blocked": payload},
    )
    summary["pass"] = summary.pop("pass_")
    put(tmp_path / "native.json", summary)
    gate = dict(
        verdict="pass",
        allow_future_source=True,
        source_commit=source,
        legacy_producer_commit=LEGACY,
        legacy_admission_sha256=digest(r.state["admitted"]),
        study_config_sha256=runtime.config_sha(r.config),
        previous_source_contract_sha256=digest(r.state["source_contract"]),
        recovery_config_sha256=digest(asdict(load_recovery_config())),
        native_smoke_pass=True,
        native_smoke_sha256=runtime.file_sha(tmp_path / "native.json"),
        remote_extra_paths=[
            sr.sft_root(r.spark) + "/code/" + LEGACY,
            sr.sft_root(r.spark) + "/code/" + LEGACY + ".tar.gz",
            sr.sft_root(r.spark) + "/runs/" + native.run_name,
            sr.sft_root(r.spark) + "/runs/" + native.prior_run,
            sr.sft_root(r.spark) + "/code/" + native.prior_code,
            sr.sft_root(r.spark) + "/code/" + native.prior_code + ".tar.gz",
        ],
    )
    gate["native_admission"] = dict(
        pass_=True,
        source_commit=source,
        native_summary_sha256=runtime.file_sha(tmp_path / "native.json"),
        native_config_sha256=digest(asdict(native)),
        host_healthy=True,
        managed_payloads_retired=True,
        physical_rollback_proof={
            condition: dict(
                logical_loss_tokens=24,
                physical_completed_loss_tokens=30,
                completed_physical_updates=7,
                incomplete_microbatches=1,
            )
            for condition in ("open", "blocked")
        },
    )
    gate["native_admission"]["pass"] = gate["native_admission"].pop("pass_")
    gate["native_admission_sha256"] = digest(gate["native_admission"])
    put(tmp_path / "gate.json", gate)
    return r, poll, seen, source


def test_exact_upgrade_preserves_legacy_admission_attempts_retry_and_factory(tmp_path, monkeypatch):
    r, _, _, source = setup_boundary(tmp_path, monkeypatch)
    before = json.dumps(r.state["ledger"]["jobs"][0], sort_keys=True)
    original = dict(r.state["admitted"])
    future.upgrade(
        r,
        gate_file=tmp_path / "gate.json",
        native_summary=tmp_path / "native.json",
        recovery_name="durable-recovery",
        local_hours=0.1,
        additional_spark_hours=0.3,
    )
    assert r.ledger.stopped is None and r.state["commit"] == source
    assert json.dumps(r.state["ledger"]["jobs"][0], sort_keys=True) == before
    assert r.state["admitted"] == original
    assert r.state["producer_by_job"]["train:open:0"] == LEGACY
    assert r.state["durable_upgrade"]["previous_source_contract"] == {}
    r.__class__ = future.DurableRunner
    r.upgrade = r.state["durable_upgrade"]
    r.operational_name = "durable-recovery"
    r.operational = load_recovery_config()
    assert r.admit(r.ledger.jobs[0], r.ledger.jobs[0].attempts[-1]) == original["train:open:0"]
    assert r.producer_commit(r.ledger.jobs[1]) == source
    monkeypatch.setattr(runtime, "ARTIFACTS_DIR", r.root.parent)
    config = replace(r.config, artifact_root=r.root.name)
    monkeypatch.setattr(future, "DurableRunner", lambda cfg: r)
    assert runtime.runner_for(config) is r
    (future.REPO_ROOT / "src/runtime.txt").write_text("drift")
    with pytest.raises(ValueError, match="drift"):
        r.verify_source()


@pytest.mark.parametrize("bad", ["other-stop", "active", "pending", "native", "wrong-old-source"])
def test_upgrade_never_resets_unrelated_incident_or_active_job(tmp_path, monkeypatch, bad):
    r, _, _, _ = setup_boundary(tmp_path, monkeypatch)
    if bad == "other-stop":
        r.ledger.stopped = "some scientific or resource stop"
    elif bad == "active":
        r.ledger.jobs[1].attempts.append(co.Attempt("active", runtime.now()))
    elif bad == "pending":
        r.ledger.pending_stop = "old"
    else:
        path = tmp_path / ("native.json" if bad == "native" else "gate.json")
        data = json.loads(path.read_text())
        data["pass" if bad == "native" else "legacy_producer_commit"] = False
        put(path, data)
    before = json.dumps(r.state, sort_keys=True)
    with pytest.raises(ValueError):
        future.upgrade(
            r,
            gate_file=tmp_path / "gate.json",
            native_summary=tmp_path / "native.json",
            recovery_name="durable-recovery",
            local_hours=0.1,
            additional_spark_hours=0.3,
        )
    assert json.dumps(r.state, sort_keys=True) == before


class FakeTransport:
    redact = staticmethod(lambda value: value)

    """Actual CLI script protocol over isolated files, never Docker/SSH/model execution."""

    def __init__(self, runner, root, poll):
        self.runner, self.root, self.poll = runner, root, poll
        self.config = runner.spark
        self.launches = []
        self.unknown_first_launch = True
        self.offline = False

    def probe(self):
        from evalaware.compute.spark import ProbeReading

        return ProbeReading(600 * 2**30, 120 * 2**30, 0, 0, 0, (0.1, 0.1, 0.1), "ok")

    def put_bytes(self, raw, relative, **kwargs):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
        return hashlib.sha256(raw).hexdigest()

    def fetch_bytes(self, relative, **kwargs):
        return (self.root / relative).read_bytes()

    def run(self, script, **kwargs):
        import re

        if self.offline:
            raise SparkUnreachableError("synthetic Mac link down")
        if "echo staged" in script:
            return RemoteResult(0, "staged", "")
        if "run exists" in script:
            relative = re.search(r"if ! mkdir \$HOME/([A-Za-z0-9/._-]+)", script).group(1)
            (self.root / relative).mkdir(parents=True)
            return RemoteResult(0, "reserved", "")
        if "<<'EVALAWARE_EOF'" in script:
            relative = re.search(r"cat > \$HOME/([A-Za-z0-9/._-]+)/launch.sh", script).group(1)
            body = script.split("<<'EVALAWARE_EOF'\n", 1)[1].split("EVALAWARE_EOF\n", 1)[0]
            (self.root / relative / "launch.sh").write_text(body)
            self.launches.append(relative)
            if self.unknown_first_launch:
                self.unknown_first_launch = False
                raise SparkUnreachableError("accepted detached launch; reply lost")
            return RemoteResult(0, "started 123", "")
        if "image_trainer" in script:
            p = self.runner.state["reference_platform"]
            return RemoteResult(
                0,
                f"gpu {p['driver']}, 40\ndgx_os {p['dgx_os']}\nkernel {p['kernel']}\n"
                + "".join(
                    f"image_{k} {self.config.images[k]['image_id']}\n" for k in ("trainer", "eval")
                ),
                "",
            )
        if "--output=avail" in script:
            return RemoteResult(0, str(10**12), "")
        if "find . -type f" in script:
            relative = re.search(r"cd \$HOME/([^\n]+)", script).group(1)
            folder = self.root / relative
            return RemoteResult(
                0,
                "\n".join(str(p.relative_to(folder)) for p in folder.rglob("*") if p.is_file()),
                "",
            )
        if "retire_spark_recovery.py" in script:
            from evalaware.compute.recovery_retirement import retire_payloads

            relative = re.search(r'--root "\$HOME/([^\"]+)"', script).group(1)
            final = re.search(r"--adapter-sha256 ([a-f0-9]+)", script).group(1)
            identity = re.search(r"--identity-sha256 ([a-f0-9]+)", script).group(1)
            retire_payloads(
                self.root / relative, final_step=244, adapter_sha256=final, identity_sha256=identity
            )
            return RemoteResult(0, "retired-managed-payloads", "")
        if "du -sb" in script:
            return RemoteResult(0, "0\n" * script.count("du -sb"), "")
        return RemoteResult(
            0,
            "".join(
                f"{key} {value if value is not None else 'none'}\n"
                for key, value in self.poll.items()
            ),
            "",
        )


def test_real_cli_unknown_disconnect_inspected_resume_join_and_analysis_identity(
    tmp_path,
    monkeypatch,
):
    r, poll, _, source = setup_boundary(tmp_path, monkeypatch)
    old_attempts = json.dumps(r.state["ledger"]["jobs"][0], sort_keys=True)
    future.upgrade(
        r,
        gate_file=tmp_path / "gate.json",
        native_summary=tmp_path / "native.json",
        recovery_name="durable-recovery",
        local_hours=0.1,
        additional_spark_hours=0.3,
    )
    r.__class__ = future.DurableRunner
    r.upgrade = r.state["durable_upgrade"]
    r.operational_name, r.operational = "durable-recovery", load_recovery_config()
    transport = FakeTransport(r, tmp_path / "remote", poll)
    r.acc = transport
    driver = _driver()
    monkeypatch.setattr(driver, "SparkAccess", lambda cfg: transport)
    monkeypatch.setattr(driver, "free_check", lambda *args, **kwargs: {"passed": True})
    executed = []

    def actual_cli(self, *args):
        executed.append(args)
        monkeypatch.setattr(sys, "argv", ["run_spark_sft.py", "--spark", r.config.spark, *args])
        capture = io.StringIO()
        with contextlib.redirect_stdout(capture):
            code = driver.cli()
        return subprocess.CompletedProcess(args, code, capture.getvalue(), "")

    monkeypatch.setattr(runtime.Runner, "child", actual_cli)
    assert r.step() == 0
    job = r.ledger.jobs[1]
    attempt = job.attempts[0]
    assert attempt.run == "blocked-seed0-exp038"
    assert len(transport.launches) == 1
    assert r.step() == 0 and len(transport.launches) == 1  # unknown intent only polls
    transport.offline = True
    assert r.step() == 4 and r.state["phase"] == "paused-disconnected"
    assert r.ledger.pending_stop is None and r.ledger.stopped is None
    transport.offline = False
    assert r.step() == 0 and len(transport.launches) == 1
    first = transport.root / sr.sft_root(r.spark) / "runs" / attempt.run
    manifest = json.loads((first / "manifest.json").read_text())
    host(
        first, r, attempt.run, manifest["command"], manifest["supervised_command"], source, code=75
    )
    attempt.launched = stamp(time.time() - 104)
    partial = "".join(
        json.dumps({"step": k, "loss_tokens": 100, "loss": 1.0}) + "\n" for k in range(1, 131)
    )
    (first / "result").mkdir()
    (first / "result/steps.jsonl").write_text(partial)
    identity = {"seed": 0, "provenance": {"prompt_path": {"condition": "blocked"}}}
    store = RecoveryStore(first / "recovery", r.operational, identity)
    checkpoint_path = first / "result/checkpoints/step-0122"
    checkpoint_path.mkdir(parents=True)
    (checkpoint_path / "adapter_model.safetensors").write_bytes(b"canonical committed122")
    counterpart = {
        "path": "result/checkpoints/step-0122",
        "sha256": runtime.file_sha(checkpoint_path / "adapter_model.safetensors"),
        "trainable_sha256": "1" * 64,
    }
    store.save({"step": 122, "observer": {"canonical": {"122": counterpart}}})
    assert r.finish(job, attempt, {"up": 0, "exit": 75}) == 3
    assert r.ledger.stopped == future.INSPECTION_HOLD and attempt.ended is None
    assert len(job.attempts) == 1  # no new full-dose infrastructure attempt/retry
    local_partial = r.where(job, attempt) / "result/steps.jsonl"
    assert local_partial.read_text() == partial
    journal = DurableJob(r.job_journal(job), r.operational)
    header = store.header(expected_step=122)
    put(tmp_path / "checkpoint.json", header)
    put(
        tmp_path / "inspection.json",
        {
            "infrastructure_only": True,
            "numerical_identity_pass": True,
            "previous_history_sha256": journal.state["segments"][0]["history_sha256"],
            "checkpoint_sha256": digest(header),
        },
    )
    assert r.continue_training(tmp_path / "checkpoint.json", tmp_path / "inspection.json") == 0
    assert len(transport.launches) == 2
    assert attempt.run == "blocked-seed0-exp038" and len(job.attempts) == 1
    resumed = r.physical_run(attempt)
    assert resumed == attempt.run + "-recovery1"
    assert r.step() == 0 and len(transport.launches) == 2
    archive = archive_physical_tail(first / "result", first / "recovery", committed_step=122)
    assert (archive / "steps.jsonl").read_text() == partial
    final_sha = result(first, r, source, resumed=122, identity_sha=store.identity_sha)
    for step in (214, 244):
        path = first / ("result/adapter" if step == 244 else "result/checkpoints/step-0214")
        path.mkdir(parents=True, exist_ok=True)
        weight = path / "adapter_model.safetensors"
        if not weight.exists():
            weight.write_bytes(b"canonical214")
        proof = {
            "path": str(path.relative_to(first)),
            "sha256": runtime.file_sha(weight),
            "trainable_sha256": "1" * 64,
        }
        store.save({"step": step, "observer": {"canonical": {str(step): proof}}})
    final_folder = transport.root / sr.sft_root(r.spark) / "runs" / resumed
    final_manifest = json.loads((final_folder / "manifest.json").read_text())
    journal = DurableJob(r.job_journal(job), r.operational)
    wall = int(journal.state["segments"][-1]["remaining_seconds_at_launch"])
    host(
        final_folder,
        r,
        resumed,
        final_manifest["command"],
        final_manifest["supervised_command"],
        source,
        seconds=wall,
    )
    assert r.finish(job, attempt, {"up": 0, "exit": 0}) == 0
    assert attempt.admitted is True and attempt.exit_code == 0
    assert r.state["admitted"][job.key]["run"] == attempt.run
    assert r.state["admitted"][job.key]["physical_run"] == resumed
    assert r.state["admitted"][job.key]["adapter_sha256"] == final_sha
    assert local_partial.read_text() == partial
    assert r.where(job, attempt).name == resumed
    assert (r.where(job, attempt) / "result").is_symlink()
    assert len(r.state["admitted"][job.key]["physical_histories"]) == 2
    assert not list(store.root.glob("generation-*/state.pt"))
    assert len(list(first.glob("result/checkpoints/*/adapter_model.safetensors"))) == 2
    assert (first / "result/adapter/adapter_model.safetensors").exists()
    assert (store.root / "retirement.json").exists()
    assert json.dumps(r.state["ledger"]["jobs"][0], sort_keys=True) == old_attempts
    # Actual factory + fresh full final-admission reproduction used by run_analysis.
    config = replace(r.config, artifact_root=r.root.name)
    r.config = config
    r.state["config_sha256"] = runtime.config_sha(config)
    r.save()
    monkeypatch.setattr(runtime, "ARTIFACTS_DIR", r.root.parent)
    monkeypatch.setattr(runtime, "SparkAccess", lambda cfg: transport)
    fresh = runtime.runner_for(config)
    fresh.verify_source()
    for index in (0, 1):
        item = fresh.ledger.jobs[index]
        assert fresh.admit(item, item.attempts[-1]) == fresh.state["admitted"][item.key]
    capability_inner = sr.capability_command(
        r.spark,
        name="nll-resumed",
        image_id=r.spark.images["trainer"]["image_id"],
        commit=source,
        config_id=r.graph.arms_config,
        what="nll",
        train_run=co.admitted_run(r.ledger, "train", "blocked", 0),
        items=("/cap/items", "a" * 64),
    )
    assert f"/runs/{attempt.run}/result/adapter:/adapter" in capability_inner
    assert f"/runs/{resumed}/result/adapter:/adapter" not in capability_inner
    actual = json.loads((first / "result/run.json").read_text())
    actual["provenance"]["git_commit"] = LEGACY
    put(r.where(job, attempt) / "result/run.json", actual)
    with pytest.raises(ValueError, match="commit"):
        fresh.admit(fresh.ledger.jobs[1], fresh.ledger.jobs[1].attempts[-1])


@pytest.mark.parametrize("outcome", ["restored", "still-memory", "unknown"])
def test_guarded_resume_flush_is_once_per_verified_physical_boundary(
    tmp_path, monkeypatch, outcome
):
    r, _, _ = _runner(tmp_path / "runtime", monkeypatch)
    r.root.mkdir()
    r.__class__ = future.DurableRunner
    r.operational = load_recovery_config()
    r.operational_name = "durable-recovery"
    r.upgrade = {"io_hours_per_training": 0.01}
    r.state["durable_upgrade"] = r.upgrade
    job = r.ledger.jobs[0]
    attempt = co.Attempt("open-seed0-exp038", runtime.now())
    job.attempts = [attempt]
    r.ledger.stopped = future.INSPECTION_HOLD
    # Old logical rule refuses another flush because the logical Attempt is still active.
    r.ledger.last_flush = runtime.now()
    assert not co.flush_due(r.ledger, r.ledger.last_flush)
    status = {"ready": False}
    monkeypatch.setattr(
        future,
        "free_machine_failures",
        lambda *a, **k: [] if status["ready"] else ["available memory 39 GiB < 44 GiB"],
    )
    calls = []

    def child(*args):
        saved = json.loads(r.path.read_text())
        assert saved["ledger"]["flush_pending"] is not None
        assert saved["resume_flush_boundaries"][attempt.run]["history_sha256"] == "a" * 64
        calls.append(args)
        if outcome == "restored":
            status["ready"] = True
        return subprocess.CompletedProcess(args, 75 if outcome == "unknown" else 0, "", "")

    r.child = child
    previous = dict(cleaned=True, healthy=True, history_sha256="a" * 64)
    assert r.recovery_s3(job, attempt, previous) == (outcome == "restored")
    assert len(calls) == 1
    if outcome == "unknown":
        assert r.ledger.flush_pending is not None and r.ledger.stopped != future.INSPECTION_HOLD
    else:
        assert r.ledger.flush_pending is None
        r.recovery_s3(job, attempt, previous)
        assert len(calls) == 1


def test_resume_flush_rejects_unverified_boundary_without_side_effect(tmp_path, monkeypatch):
    r, _, _ = _runner(tmp_path / "runtime", monkeypatch)
    r.root.mkdir()
    r.__class__ = future.DurableRunner
    r.operational = load_recovery_config()
    monkeypatch.setattr(
        future, "free_machine_failures", lambda *a, **k: ["available memory 39 GiB < 44 GiB"]
    )
    r.child = lambda *a: pytest.fail("no flush without absence/complete history")
    job = r.ledger.jobs[0]
    with pytest.raises(ValueError, match="complete healthy"):
        r.recovery_s3(
            job, co.Attempt("open-seed0", runtime.now()), {"cleaned": False, "healthy": True}
        )


@pytest.mark.parametrize("spent, admitted", [(395.0, False), (2.5, True)])
def test_actual_continuation_submission_rechecks_entire_family_compute(
    tmp_path, monkeypatch, spent, admitted
):
    r, _, _, _ = setup_boundary(tmp_path, monkeypatch)
    future.upgrade(
        r,
        gate_file=tmp_path / "gate.json",
        native_summary=tmp_path / "native.json",
        recovery_name="durable-recovery",
        local_hours=0.1,
        additional_spark_hours=0.3,
    )
    r.__class__ = future.DurableRunner
    r.upgrade = r.state["durable_upgrade"]
    r.operational_name, r.operational = "durable-recovery", load_recovery_config()
    job = r.ledger.jobs[1]
    attempt = co.Attempt("blocked-seed0-exp038", runtime.now())
    job.attempts = [attempt]
    r.state["resources"][attempt.run] = {"job_wall_seconds": 72000}
    r.used_hours = lambda: spent
    monkeypatch.setattr(future, "free_machine_failures", lambda *a, **k: [])
    r.acc.run = lambda *a, **k: RemoteResult(0, "500000000000\n", "")
    calls = []

    def child(self, *args):
        calls.append(args)
        return subprocess.CompletedProcess(args, 0)

    monkeypatch.setattr(runtime.Runner, "child", child)
    header = tmp_path / "header.json"
    put(header, {"step": 230})
    if not admitted:
        with pytest.raises(ValueError, match="remaining family"):
            r._submit_training(
                job, attempt, header_file=header, inspection_file=tmp_path / "inspection.json"
            )
        assert not calls and not r.state.get("active_physical_runs")
    else:
        assert (
            r._submit_training(
                job, attempt, header_file=header, inspection_file=tmp_path / "inspection.json"
            ).returncode
            == 0
        )
        receipt = json.loads((r.root / "durable-jobs/blocked-0-resources-0.json").read_text())
        assert receipt["family_compute"]["charged_spark_hours"] == spent
        assert receipt["seconds"] / 3600 < 2
        assert receipt["family_compute"]["remaining_family_hours"] > 300
        assert len(calls) == 1


def test_upgrade_cannot_drop_failed_startup_run_or_source_inventory(tmp_path, monkeypatch):
    r, _, _, _ = setup_boundary(tmp_path, monkeypatch)
    path = tmp_path / "gate.json"
    gate = json.loads(path.read_text())
    cfg = load_native_smoke()
    gate["remote_extra_paths"].remove(sr.sft_root(r.spark) + "/code/" + cfg.prior_code + ".tar.gz")
    put(path, gate)
    with pytest.raises(ValueError, match="inventory"):
        future.upgrade(
            r,
            gate_file=path,
            native_summary=tmp_path / "native.json",
            recovery_name="durable-recovery",
            local_hours=0.1,
            additional_spark_hours=0.3,
        )


def test_upgrade_preserves_reserved_prior_startup_charge(tmp_path, monkeypatch):
    r, _, _, _ = setup_boundary(tmp_path, monkeypatch)
    with pytest.raises(ValueError, match="prior startup charge"):
        future.upgrade(
            r,
            gate_file=tmp_path / "gate.json",
            native_summary=tmp_path / "native.json",
            recovery_name="durable-recovery",
            local_hours=0.1,
            additional_spark_hours=0.1,
        )
