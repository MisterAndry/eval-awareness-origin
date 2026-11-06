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


def physical_fixture(folder, config, condition, commit, parity, put, epoch):
    """Invent complete fixed physical evidence; actual train_rows journals tested below."""
    base = folder / "native" / condition
    identity = dict(
        source_commit=commit,
        condition=condition,
        seed=config.seed,
        initial_trainable_sha256="1" * 64,
        rows=[
            dict(input_ids=ids, labels=config.labels, seq_lengths=[len(ids)])
            for ids in (config.original, config.replaced)
        ],
        schedule=[[[0], [1]] for _ in range(config.full_schedule_steps)],
    )
    put(base / "identity.json", identity)
    parity.update(
        initial_trainable_sha256=identity["initial_trainable_sha256"],
        loss_tokens=24,
        replayed_microbatches=3,
    )

    def stream(path, first, last, partial, resumed, start):
        events = [dict(event="segment-start", resumed_step=resumed)]
        for step in range(first, last + 1):
            for micro in (0, 1):
                fields = dict(step=step, microbatch=micro, rows=[micro])
                events.append(dict(event="microbatch-start", planned_loss_tokens=2, **fields))
                events.append(
                    dict(event="microbatch-complete", loss_tokens=2, loss_sum=8.0, **fields)
                )
            events.append(
                dict(
                    event="optimizer-complete",
                    step=step,
                    loss_tokens=4,
                    loss=4.0,
                    lr=0.001,
                    grad_norm=0.2,
                )
            )
        if partial:
            for micro in (0, 1):
                fields = dict(step=last + 1, microbatch=micro, rows=[micro])
                events.append(dict(event="microbatch-start", planned_loss_tokens=2, **fields))
                if micro == 0:
                    events.append(
                        dict(event="microbatch-complete", loss_tokens=2, loss_sum=8.0, **fields)
                    )
        else:
            events.append(dict(event="segment-complete", step=last))
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            "".join(
                json.dumps({**event, "time": start + i / 100}) + "\n"
                for i, event in enumerate(events)
            )
        )
        return path.name, file_sha(path)

    complete = dict(
        [
            stream(
                base / "uninterrupted/recovery/physical-segment-0000.jsonl",
                1,
                6,
                False,
                None,
                epoch + 2,
            )
        ]
    )
    prefix = dict(
        [stream(base / "recovery/physical-segment-0000.jsonl", 1, 4, True, None, epoch + 15)]
    )
    resumed = dict(
        [stream(base / "recovery/physical-segment-0001.jsonl", 4, 6, False, 3, epoch + 25)]
    )
    parity["physical_stream_sha256"] = {**prefix, **resumed}
    put(base / "parity.json", parity)
    put(base / "continuous-parity.json", {**parity, "physical_stream_sha256": complete})
    return identity, prefix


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
        epoch = json.loads((folder / "watchdog.jsonl").read_text().splitlines()[0])["time"]
        identity, prefix = physical_fixture(
            folder, config, condition, commit, summary["conditions"][condition], helpers.put, epoch
        )
        for phase in ("", "uninterrupted/"):
            headers = []
            for step in (config.committed_step, config.steps):
                proof = dict(path=f"canonical/step-{step}", sha256="c" * 64)
                headers.append(
                    dict(
                        step=step,
                        identity_sha256=digest(identity),
                        identity=identity,
                        canonical=proof,
                    )
                )
                paths[f"native/{condition}/{phase}{proof['path']}/adapter_model.safetensors"] = (
                    proof["sha256"]
                )
            helpers.put(
                folder / "native" / condition / phase / "recovery/retirement.json",
                dict(
                    final_step=config.steps,
                    identity_sha256=digest(identity),
                    generation_headers=headers,
                ),
            )
            if not phase:
                helpers.put(
                    folder / "native" / condition / "interruption.json",
                    dict(
                        header=headers[0],
                        microbatch_calls=10,
                        partial_step_rolled_back=True,
                        elapsed_seconds=1.0,
                        physical_stream_sha256=prefix,
                    ),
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


@pytest.mark.parametrize(
    "defect",
    [
        "missing-journal",
        "missing-interruption",
        "missing-continuous",
        "hash",
        "wrong-partial",
        "row",
        "exposure",
        "missing-update4",
        "wrong-resume",
        "checkpoint",
        "calls",
        "numerical-replay",
    ],
)
def test_native_actual_consumer_requires_full_physical_rollback_proof(
    tmp_path, monkeypatch, defect
):
    folder, study, kwargs, summary, put = fixture(tmp_path, monkeypatch)
    base = folder / "native/open"
    path = base / "recovery/physical-segment-0000.jsonl"
    if defect == "missing-journal":
        path.unlink()
    elif defect == "missing-interruption":
        (base / "interruption.json").unlink()
    elif defect == "missing-continuous":
        (base / "continuous-parity.json").unlink()
    elif defect in {"checkpoint", "calls"}:
        record = json.loads((base / "interruption.json").read_text())
        if defect == "checkpoint":
            record["header"]["step"] = 2
        else:
            record["microbatch_calls"] = 8
        put(base / "interruption.json", record)
    else:
        if defect == "wrong-resume":
            path = base / "recovery/physical-segment-0001.jsonl"
        events = [json.loads(line) for line in path.read_text().splitlines()]
        if defect == "hash":
            events[0]["time"] += 0.0001
        elif defect == "wrong-partial":
            events[-1]["event"] = "microbatch-complete"
        elif defect == "row":
            events[1]["rows"] = [1]
        elif defect == "exposure":
            events[2]["loss_tokens"] = 1
        elif defect == "missing-update4":
            events = [
                e for e in events if not (e["event"] == "optimizer-complete" and e["step"] == 4)
            ]
        elif defect == "wrong-resume":
            events[0]["resumed_step"] = 4
        else:
            events[2]["loss_sum"] += 1.0
        path.write_text("".join(json.dumps(e) + "\n" for e in events))
        if defect != "hash":
            # Rewrite all producer-declared hashes so semantic checks must reject the proof.
            parity = summary["conditions"]["open"]
            parity["physical_stream_sha256"][path.name] = file_sha(path)
            put(base / "parity.json", parity)
            put(folder / "native/summary.json", summary)
            interruption = json.loads((base / "interruption.json").read_text())
            interruption["physical_stream_sha256"]["physical-segment-0000.jsonl"] = file_sha(
                base / "recovery/physical-segment-0000.jsonl"
            )
            put(base / "interruption.json", interruption)
    with pytest.raises(ValueError):
        admit_native(folder, study, **kwargs)


def test_fixed_journal_admission_accepts_actual_stochastic_cpu_producer(tmp_path):
    from evalaware.data.sft_accounting import PackedSequence
    from evalaware.sft.native_recovery_proof import journal
    from evalaware.sft.train import packed_batch, train_rows

    spec = importlib.util.spec_from_file_location(
        "native_cpu_fixture", Path(__file__).with_name("test_sft_recovery.py")
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    cfg = load_native_smoke()
    rows = [
        PackedSequence(tuple(ids), (-100, -100, -100, -100, -100, 6, 7), (7,))
        for ids in ((1, 2, 3, 4, 5, 6, 7), (8, 9, 3, 4, 5, 6, 7))
    ]
    schedule = [[[0], [1]] for _ in range(cfg.full_schedule_steps)]
    recipe = module.setup()[2]
    stores = {}
    for mode in ("continuous", "interrupt", "resume"):
        module.seed()
        model = module.DropoutModel()
        root = tmp_path / ("continuous" if mode == "continuous" else "recovery")
        store = module.store(root)
        stores[mode] = store
        calls = 0

        def build(items, mode=mode):
            nonlocal calls
            calls += 1
            if mode == "interrupt" and calls == cfg.fail_microbatch:
                raise RuntimeError("injected builder failure")
            return packed_batch(items)

        kwargs = dict(
            device="cpu",
            autocast_bf16=False,
            stop_after=6,
            recovery=store,
            recovery_steps=[3, 6],
            batch_builder=build,
            resume_step=3 if mode == "resume" else None,
        )
        if mode == "interrupt":
            with pytest.raises(RuntimeError, match="injected builder"):
                train_rows(model, rows, schedule, recipe, **kwargs)
        else:
            train_rows(model, rows, schedule, recipe, **kwargs)
    for key, first, last, resume, partial, index in [
        ("continuous", 1, 6, None, None, 0),
        ("interrupt", 1, 4, None, 5, 0),
        ("resume", 4, 6, 3, None, 1),
    ]:
        events = journal(
            stores[key].root / f"physical-segment-{index:04d}.jsonl",
            first_step=first,
            last_step=last,
            resumed_step=resume,
            partial_step=partial,
            loss_tokens_per_microbatch=2,
            host_bounds=(0, 1e12),
        )
        assert events[0]["event"] == "segment-start"


def test_actual_tuple_identity_full_producer_to_native_physical_proof(tmp_path):
    import dataclasses
    import random
    import time

    import numpy as np
    import torch

    from evalaware.data.sft_accounting import PackedSequence
    from evalaware.sft.native_recovery_proof import verify_native_physical
    from evalaware.sft.prompt_path import trainable_state_digest
    from evalaware.sft.recovery import RecoveryStore
    from evalaware.sft.train import packed_batch, train_rows

    spec = importlib.util.spec_from_file_location(
        "full_native_cpu_fixture", Path(__file__).with_name("test_sft_recovery.py")
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    cfg = dataclasses.replace(
        load_native_smoke(),
        original=[1, 2, 3, 4, 5, 6, 7],
        replaced=[8, 9, 3, 4, 5, 6, 7],
        labels=[-100, -100, -100, -100, -100, 6, 7],
    )
    rows = [
        PackedSequence(tuple(ids), tuple(cfg.labels), (len(ids),))
        for ids in (cfg.original, cfg.replaced)
    ]
    schedule = [[[0], [1]] for _ in range(cfg.full_schedule_steps)]
    recipe = module.setup()[2]
    commit, base = "a" * 40, tmp_path / "open"
    started = time.time()
    stores, finals = {}, {}
    for mode in ("continuous", "interrupt", "resume"):
        module.seed()
        random.seed(cfg.seed)
        np.random.seed(cfg.seed)
        torch.manual_seed(cfg.seed)
        model = module.DropoutModel()
        identity = dict(
            source_commit=commit,
            condition="open",
            seed=cfg.seed,
            initial_trainable_sha256=trainable_state_digest(model),
            rows=[dataclasses.asdict(row) for row in rows],
            recipe=dataclasses.asdict(recipe),
            schedule=schedule,
        )
        assert isinstance(identity["rows"][0]["input_ids"], tuple)
        phase = base / "uninterrupted" if mode == "continuous" else base
        store = RecoveryStore(phase / "recovery", load_recovery_config(), identity)
        stores[mode] = store
        observer = {"canonical": {}}

        def canonical(step, record, model=model, phase=phase, observer=observer):
            if step in (cfg.committed_step, cfg.steps):
                path = phase / "canonical" / f"step-{step:04d}"
                path.mkdir(parents=True)
                weights = path / "adapter_model.safetensors"
                # Ordinary torch module; fake weight container suffices for this metadata
                # consumer, whose canonical hashes are separately tested by admit_native.
                torch.save(model.state_dict(), weights)
                observer["canonical"][str(step)] = dict(
                    path=str(path.relative_to(phase)), sha256=file_sha(weights)
                )

        calls = 0

        def build(items, mode=mode):
            nonlocal calls
            calls += 1
            if mode == "interrupt" and calls == cfg.fail_microbatch:
                raise RuntimeError("injected native builder interruption")
            return packed_batch(items)

        final = {}
        kwargs = dict(
            device="cpu",
            autocast_bf16=False,
            stop_after=cfg.steps,
            recovery=store,
            recovery_steps=[cfg.committed_step, cfg.steps],
            observer_state=observer,
            on_step=canonical,
            batch_builder=build,
            final_state=final,
            resume_step=cfg.committed_step if mode == "resume" else None,
        )
        if mode == "interrupt":
            with pytest.raises(RuntimeError, match="injected native"):
                train_rows(model, rows, schedule, recipe, **kwargs)
            _helper().put(
                base / "interruption.json",
                dict(
                    header=store.header(expected_step=cfg.committed_step),
                    microbatch_calls=calls,
                    partial_step_rolled_back=True,
                    elapsed_seconds=time.time() - started,
                    physical_stream_sha256={
                        p.name: file_sha(p) for p in store.root.glob("physical-segment-*.jsonl")
                    },
                ),
            )
        else:
            train_rows(model, rows, schedule, recipe, **kwargs)
            finals[mode] = final
            _helper().put(
                store.root / "retirement.json",
                dict(
                    identity_sha256=store.identity_sha,
                    generation_headers=[
                        json.loads((p / "header.json").read_text()) for p in store._generations()
                    ],
                ),
            )
    # Full functional state equality is checked before certifying any physical proof.
    module.equal(finals["continuous"], finals["resume"])
    put = _helper().put
    put(base / "identity.json", identity)
    parity = dict(
        pass_=True,
        full_state_exact=True,
        continuous_full_state_exact=True,
        initial_trainable_sha256=identity["initial_trainable_sha256"],
        loss_tokens=24,
        replayed_microbatches=3,
        physical_stream_sha256={
            p.name: file_sha(p) for p in stores["resume"].root.glob("physical-segment-*.jsonl")
        },
    )
    parity["pass"] = parity.pop("pass_")
    put(base / "parity.json", parity)
    put(
        base / "continuous-parity.json",
        {
            **parity,
            "physical_stream_sha256": {
                p.name: file_sha(p)
                for p in stores["continuous"].root.glob("physical-segment-*.jsonl")
            },
        },
    )
    proof = verify_native_physical(
        base,
        cfg,
        condition="open",
        commit=commit,
        parity=parity,
        host_bounds=(started, time.time()),
        wall_seconds=time.time() - started,
    )
    assert proof["logical_loss_tokens"] == 24
    assert proof["physical_completed_loss_tokens"] == 30
    assert proof["completed_physical_updates"] == 7
    assert proof["incomplete_microbatches"] == 1


def test_startup_resumption_does_not_renew_original_native_budget():
    from dataclasses import replace

    cfg = load_native_smoke()
    assert (
        cfg.prior_budget_seconds
        + cfg.prelaunch_budget_seconds
        + cfg.max_wall_seconds
        + cfg.cleanup_seconds
        + cfg.admission_reserve_seconds
        == 9000
    )
    assert cfg.prior_run == "durable-recovery-seed1000-exp039"
    with pytest.raises(ValueError):
        replace(cfg, max_wall_seconds=cfg.max_wall_seconds + 1)
    old = load_native_smoke("durable-recovery-smoke")
    assert old.prior_budget_seconds == old.prelaunch_budget_seconds == 0
    assert old.run_name != cfg.run_name
