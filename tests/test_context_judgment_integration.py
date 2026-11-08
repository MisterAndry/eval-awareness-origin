"""Safe integration tests. Only numeric vectors and inert local process fixtures."""

import dataclasses
import os
import subprocess
import time
from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace

import pytest
import yaml
from scripts import run_context_judgment as launcher

from evalaware.blackbox import context_judgment as build
from evalaware.blackbox import context_judgment_caller as caller
from evalaware.blackbox import context_judgment_measured as measured
from evalaware.blackbox import context_judgment_provenance as provenance
from evalaware.blackbox import context_judgment_receipt as receipt
from evalaware.blackbox.context_judgment_dry import numeric_inventory
from evalaware.data.context_judgment import cells
from evalaware.stats import context_judgment as reviewed
from evalaware.stats import context_judgment_final as final

CONFIG = Path("configs/evals/context-judgment-integration.yaml")


def _release(mode="smoke"):
    h = "a" * 64
    return measured.Release(
        mode=mode,
        integration_sha256=h,
        review_sha256=h,
        host=measured._host_id(),
        custody_sha256="",
        bank_sha256="",
        parents_sha256="",
        smoke_sha256="",
        development_sha256="",
        forecast_sha256="",
        inputs_sha256=h,
        bank_bytes=0,
    )


def test_release_lock_and_exact_shape_schedule(tmp_path):
    c = measured.load(CONFIG)
    lengths = measured.smoke_lengths(c.smoke)
    assert len(lengths) == 674
    assert lengths[4:514] == tuple(range(3, 513))
    assert lengths[514:642] == (512,) * 128
    assert lengths[642:] == (290,) * 32
    assert len(lengths) * 9 == 6066
    assert sum(lengths) * 9 == 1865709
    for mode in measured.MODES:
        with pytest.raises(ValueError, match="unreleased"):
            measured.run(CONFIG, mode)
    invalid = yaml.safe_load(CONFIG.read_text())
    invalid["memory"]["driver_fraction"] = True
    path = tmp_path / "invalid.yaml"
    path.write_text(yaml.safe_dump(invalid))
    with pytest.raises(ValueError, match="strict"):
        measured.load(path)


def _vector(gold):
    s = [-4.0] * 3
    s[gold] = -1.0
    e = [-1.0] * 3
    e[gold] = -10.0
    return dict(S=s, E=e, S_end=[a + b for a, b in zip(s, e, strict=True)])


def test_durable_group_reservations_aliases_and_shape_redaction(tmp_path):
    key = caller.fixture_identity(0)
    aliases = [caller.Job(0, 2, key, {}), caller.Job(0, 2, key, {})]
    observed = []
    counters = []

    @contextmanager
    def model(arm):
        def score(job, done):
            with (directory / "intents.jsonl").open("rb") as stream:
                intent = caller.fixed_read(stream, len(observed), caller.INTENT_BYTES)
            assert intent["k"] == job.identity
            assert intent["a"] == arm
            assert intent["reserved"] == (len(observed) + 1) * 3
            observed.append(job.identity)
            for _ in range(3):
                done()
            return _vector(job.gold)

        yield score

    for shape in (False, True):
        directory = tmp_path / str(shape)
        directory.mkdir()
        observed.clear()
        counters.clear()
        info = caller.execute(
            directory,
            ["base"],
            lambda: iter(aliases),
            model,
            logical_per_checkpoint=2,
            limits=caller.Limits(10, 500000, 6),
            deadline=time.monotonic() + 10,
            guard=lambda: None,
            shape_only=shape,
            accounting=lambda a, b: counters.append((a, b)),
        )
        expected = 2 if shape else 1
        assert info["logical_records"] == 2
        assert info["vector_records"] == expected
        assert info["completed_sequences"] == info["reserved_sequences"] == 3 * expected
        assert counters[:4] == [(3, 0), (3, 1), (3, 2), (3, 3)]
        with (directory / "vectors.jsonl").open("rb") as stream:
            row = caller.fixed_read(stream, 0, caller.VECTOR_BYTES)
        assert row["S"] == ([-1.0, -2.0, -3.0] if shape else _vector(2)["S"])
        assert caller.output_hashes(directory).keys() == {
            "vectors.jsonl",
            "intents.jsonl",
            "references.jsonl",
        }


@pytest.mark.parametrize(
    "failure,match",
    [
        ("duplicate", "crosses parent"),
        ("completion", "did not complete"),
        ("vectors", "termination sum"),
        ("bytes", "byte limit"),
        ("timeout", "deadline"),
    ],
)
def test_bad_group_cannot_produce_complete_stream(tmp_path, failure, match):
    key = caller.fixture_identity(0)
    jobs = [caller.Job(0, 0, key, {}), caller.Job(1, 0, key, {})]

    @contextmanager
    def model(_):
        def score(job, done):
            for _ in range(2 if failure == "completion" else 3):
                done()
            vectors = _vector(job.gold)
            if failure == "vectors":
                vectors["S_end"][0] = 0.0
            return vectors

        yield score

    with pytest.raises((ValueError, TimeoutError), match=match):
        caller.execute(
            tmp_path,
            ["base"],
            lambda: iter(jobs),
            model,
            logical_per_checkpoint=2,
            limits=caller.Limits(10, 1 if failure == "bytes" else 500000, 6),
            deadline=time.monotonic() + (-1 if failure == "timeout" else 10),
            guard=lambda: None,
        )
    assert not (tmp_path / "terminal.json").exists()


def test_split_aggregation_matches_reviewed_development_parent_vectors():
    c = build.load(Path(measured.load(CONFIG).build_config))
    inv = numeric_inventory(c, "development")
    prepared = []
    partitions = []
    for parent in inv:
        part = []
        for cell in cells(c, parent):
            key = cell.key
            item = final.logical_item(cell, key)
            prepared.append(item)
            for arm in c.checkpoints:
                val = _vector(cell.gold_code)
                if parent.parent == 0 and cell.query == "objective" and cell.map % 2:
                    val = dict(S=[-1.0] * 3, E=[-1.0] * 3, S_end=[-2.0] * 3)
                part.append(dict(checkpoint=arm, key=key, **val))
        partitions.append(part)
    expected = reviewed.summarize([row for part in partitions for row in part], prepared, inv, c)
    got = final.summarize_partitions(inv, partitions, c, split="development")
    for field in ("primary", "secondary", "decision", "failed_strata"):
        assert got[field] == expected[field]
    final_inventory = numeric_inventory(c, "final")
    final.check_parents(final_inventory, c, "final")
    with pytest.raises(ValueError, match="allocation"):
        final.check_parents(
            [dataclasses.replace(final_inventory[0], grammar="ledger"), *final_inventory[1:]],
            c,
            "final",
        )
    with pytest.raises(ValueError, match="incomplete"):
        final.summarize_partitions(
            inv, [partitions[0][1:], *partitions[1:]], c, split="development"
        )


def _inert_blocking_worker(_c, _release, _limits, directory, _deadline, _supervisor, counters):
    counters[0] = 3
    caller.publish(directory / "worker.json", {"synthetic": True})
    time.sleep(30)


def test_external_deadline_kills_inert_worker_and_spends_attempt(tmp_path, monkeypatch):
    c = measured.load(CONFIG)
    c = dataclasses.replace(
        c,
        attempt_dir=str(tmp_path),
        memory=dataclasses.replace(c.memory, shutdown_seconds=1),
    )
    release = _release()
    limits = caller.Limits(3, 1000000, 3)
    monkeypatch.setattr(measured, "load", lambda _path: c)
    monkeypatch.setattr(measured, "_require_release", lambda *_: None)
    monkeypatch.setattr(measured, "_supervised_admit", lambda *_: (release, limits, tmp_path))
    monkeypatch.setattr(measured, "_worker", _inert_blocking_worker)
    monkeypatch.setattr(measured.platform, "system", lambda: "Darwin")
    monkeypatch.setattr(measured.platform, "machine", lambda: "arm64")
    monkeypatch.setenv("HF_HUB_OFFLINE", "1")
    monkeypatch.setenv("TRANSFORMERS_OFFLINE", "1")
    monkeypatch.setenv("PYTORCH_ENABLE_MPS_FALLBACK", "0")
    monkeypatch.setattr(measured, "_pid_memory", lambda _: (1, 1))
    monkeypatch.setattr(
        measured,
        "_vm_host",
        lambda _: dict(normal=True, available=32 * 2**30, swapouts=0, compressor_pages=0),
    )
    with pytest.raises(TimeoutError, match="external attempt deadline"):
        measured.run(CONFIG, "smoke")
    directory = tmp_path / "smoke"
    assert (directory / "stop.json").is_file()
    assert not (directory / "accepted.json").exists()
    with pytest.raises(FileExistsError):
        measured.run(CONFIG, "smoke")


def _inert_blocking_admission(_path, _c, _mode, sender):
    with sender:
        time.sleep(30)


@pytest.mark.parametrize("mode", ["smoke", "final"])
def test_watched_admission_timeout_precedes_attempt_marker(tmp_path, monkeypatch, mode):
    c = measured.load(CONFIG)
    c = dataclasses.replace(
        c,
        attempt_dir=str(tmp_path),
        smoke=dataclasses.replace(c.smoke, seconds=2),
        development=dataclasses.replace(c.development, seconds=2),
        final=dataclasses.replace(c.final, seconds=3),
        memory=dataclasses.replace(c.memory, shutdown_seconds=0.1),
    )
    monkeypatch.setattr(measured, "load", lambda _path: c)
    monkeypatch.setattr(measured, "_require_release", lambda *_: None)
    monkeypatch.setattr(measured, "_admission_phase", _inert_blocking_admission)
    monkeypatch.setattr(measured.platform, "system", lambda: "Darwin")
    monkeypatch.setattr(measured.platform, "machine", lambda: "arm64")
    monkeypatch.setenv("HF_HUB_OFFLINE", "1")
    monkeypatch.setenv("TRANSFORMERS_OFFLINE", "1")
    monkeypatch.setenv("PYTORCH_ENABLE_MPS_FALLBACK", "0")
    monkeypatch.setattr(measured, "_pid_memory", lambda _: (1, 1))
    monkeypatch.setattr(
        measured,
        "_vm_host",
        lambda _: dict(normal=True, available=32 * 2**30, swapouts=0, compressor_pages=0),
    )
    start = time.monotonic()
    with pytest.raises(TimeoutError, match="external attempt deadline"):
        measured.run(CONFIG, mode)
    assert time.monotonic() - start < (2 if mode == "final" else 3)
    assert not (tmp_path / mode).exists()


def test_preliminary_deadlines_reserve_maximum_prior_charge():
    c = measured.load(CONFIG)
    assert [measured._preliminary_seconds(c, mode) for mode in measured.MODES] == [
        1200,
        6000,
        165600,
    ]


def _terminal_fixture(tmp_path):
    release = _release()
    attempt = dataclasses.asdict(release)
    caller.publish(tmp_path / "attempt.json", attempt)
    for name, width in receipt.STREAMS.items():
        (tmp_path / name).write_bytes(b" " * (width - 1) + b"\n")
    info = dict(
        **attempt,
        elapsed_seconds=0.0,
        bytes=caller.METADATA_RESERVE,
        stream_bytes=sum(receipt.STREAMS.values()),
        streams=caller.output_hashes(tmp_path),
        logical_records=1,
        vector_records=1,
        reserved_sequences=3,
        completed_sequences=3,
        recommended_driver_bytes=100,
        driver_peak_bytes=50,
        rss_peak_bytes=100,
        footprint_peak_bytes=100,
    )
    caller.publish(tmp_path / "terminal.json", info)
    return release, info


def _replay(tmp_path, expected, release):
    return receipt.replay(
        tmp_path,
        expected,
        "smoke",
        release.host,
        logical=1,
        limits=caller.Limits(10, 1000000, 3),
        memory=measured.load(CONFIG).memory,
    )


def test_replay_requires_accepted_complete_unchanged_artifacts(tmp_path):
    release, _ = _terminal_fixture(tmp_path)
    started = time.time_ns(), time.monotonic_ns()
    receipt.prepare_acceptance(tmp_path, *started, 10**10, {})
    expected = build.sha(tmp_path / "decision.json")
    with pytest.raises(FileNotFoundError):
        _replay(tmp_path, expected, release)
    expected, charge = receipt.accept(tmp_path, *started)
    value = _replay(tmp_path, expected, release)
    assert 1 < value["elapsed_seconds"] < 2
    assert value["elapsed_seconds"] == charge / 1e9
    with pytest.raises(ValueError, match="changed receipt"):
        _replay(tmp_path, "0" * 64, release)
    stream = tmp_path / "intents.jsonl"
    saved = stream.read_bytes()
    stream.unlink()
    with pytest.raises(FileNotFoundError):
        _replay(tmp_path, expected, release)
    stream.write_bytes(saved.replace(b" ", b"x", 1))
    with pytest.raises(ValueError, match="digests changed"):
        _replay(tmp_path, expected, release)
    stream.write_bytes(saved)
    caller.publish(tmp_path / "stop.json", dict(status="technical-stop"))
    with pytest.raises(ValueError, match="stopped"):
        _replay(tmp_path, expected, release)


def test_late_kernel_link_stays_invalid_even_without_stop_file(tmp_path, monkeypatch):
    release, _ = _terminal_fixture(tmp_path)
    started = time.time_ns(), time.monotonic_ns()
    receipt.prepare_acceptance(tmp_path, *started, 10**10, {})
    link = os.link

    def stall(source, target):
        time.sleep(1.1)
        link(source, target)

    monkeypatch.setattr(receipt.os, "link", stall)
    with pytest.raises(ValueError, match="kernel deadline"):
        receipt.accept(tmp_path, *started)
    assert not (tmp_path / "stop.json").exists()
    with pytest.raises(FileNotFoundError):
        _replay(tmp_path, build.sha(tmp_path / "decision.json"), release)


def test_clock_divergence_during_real_link_never_creates_acceptance(tmp_path, monkeypatch):
    release, _ = _terminal_fixture(tmp_path)
    started = time.time_ns(), time.monotonic_ns()
    receipt.prepare_acceptance(tmp_path, *started, 1100000000, {})
    link, monotonic = os.link, time.monotonic_ns
    offset = 0

    def divergent_link(source, target):
        nonlocal offset
        link(source, target)
        offset = 1200000000

    monkeypatch.setattr(receipt.os, "link", divergent_link)
    monkeypatch.setattr(receipt.time, "monotonic_ns", lambda: monotonic() + offset)
    with pytest.raises(TimeoutError, match="divergent clock"):
        receipt.accept(tmp_path, *started)
    assert (tmp_path / "linked.json").exists()
    assert not (tmp_path / "accepted.json").exists()
    with pytest.raises(FileNotFoundError):
        _replay(tmp_path, build.sha(tmp_path / "decision.json"), release)


def test_output_validation_rejects_inert_forgery_and_high_water(tmp_path):
    _, info = _terminal_fixture(tmp_path)
    memory = measured.load(CONFIG).memory
    kwargs = dict(logical=1, max_sequences=3, counters=(3, 3), mode="smoke", memory=memory)
    receipt.verify_outputs(tmp_path, info, **kwargs)
    with pytest.raises(ValueError, match="accounting"):
        receipt.verify_outputs(tmp_path, info, **{**kwargs, "counters": (0, 0)})
    with pytest.raises(ValueError, match="footprint_peak"):
        receipt.verify_outputs(
            tmp_path, {**info, "footprint_peak_bytes": memory.footprint_bytes + 1}, **kwargs
        )
    (tmp_path / "vectors.jsonl").write_bytes(b"")
    with pytest.raises(ValueError, match="width/count"):
        receipt.verify_outputs(
            tmp_path, {**info, "streams": caller.output_hashes(tmp_path)}, **kwargs
        )


def test_terminal_preparation_cannot_commit_acceptance(tmp_path, monkeypatch):
    release, info = _terminal_fixture(tmp_path)
    (tmp_path / "terminal.json").unlink()
    worker = {
        k: v
        for k, v in info.items()
        if k not in dataclasses.asdict(release) and k not in {"elapsed_seconds", "stream_bytes"}
    }
    worker["bytes"] = sum(receipt.STREAMS.values())
    caller.publish(tmp_path / "worker.json", worker)
    c = measured.load(CONFIG)
    monkeypatch.setattr(measured, "_self_memory", lambda _: (100, 100))
    monkeypatch.setattr(measured, "_disk_ok", lambda *_: 4096)
    started = time.time_ns(), time.monotonic_ns()
    measured._prepare_terminal(
        c,
        release,
        caller.Limits(10, 1000000, 3),
        tmp_path,
        (3, 3),
        started,
        dict(supervisor_rss=100, supervisor_footprint=100),
        os.getppid(),
    )
    expected = build.sha(tmp_path / "decision.json")
    assert not (tmp_path / "accepted.json").exists()
    with pytest.raises(FileNotFoundError):
        _replay(tmp_path, expected, release)
    expected, _ = receipt.accept(tmp_path, *started)
    assert _replay(tmp_path, expected, release)["completed_sequences"] == 3


def test_signed_roles_require_external_trust_and_exact_bytes(tmp_path, monkeypatch):
    key = tmp_path / "inert-key"
    data = tmp_path / "inert-payload"
    data.write_bytes(b"inert test payload")
    run = dict(check=True, capture_output=True, timeout=10)
    subprocess.run(["/usr/bin/ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", str(key)], **run)
    subprocess.run(
        [
            "/usr/bin/ssh-keygen",
            "-Y",
            "sign",
            "-f",
            str(key),
            "-n",
            provenance.NAMESPACE,
            str(data),
        ],
        **run,
    )
    signer = tmp_path / "allowed_signers"
    signer.write_text("exp047-owner " + key.with_suffix(".pub").read_text())
    payload, signature = data.read_bytes(), data.with_suffix(".sig").read_bytes()
    provenance._verify_ssh(signer, payload, signature, "exp047-owner")
    for changed, role in [(payload + b"!", "exp047-owner"), (payload, "exp047-reviewer")]:
        with pytest.raises(subprocess.CalledProcessError):
            provenance._verify_ssh(signer, changed, signature, role)
    monkeypatch.setattr(provenance, "ALLOWED_SIGNERS", signer)
    with pytest.raises(ValueError, match="administrator-controlled"):
        provenance.verify_signature(payload, signature, "exp047-owner")


def test_checkpoint_files_and_bank_descriptor_cannot_be_replaced(tmp_path):
    snapshot_path = (tmp_path / "snapshot").resolve()
    snapshot_path.mkdir()
    asset = snapshot_path / "inert.json"
    asset.write_text("old")
    snapshot = provenance.Snapshot(snapshot_path, {asset.name: build.sha(asset)}, lambda: None)
    asset.write_text("new")
    with pytest.raises(ValueError, match="loader input changed"):
        snapshot.check()
    path = tmp_path / "bank"
    path.write_text("safe inert line\n")
    with provenance.open_regular(path) as stream:
        bank = provenance.PinnedBank(stream, path.stat().st_size, build.sha(path), lambda: None)
        assert bank.rewind().read() == bank.rewind().read()
        replacement = tmp_path / "replacement"
        replacement.write_text("wrong test line\n")
        replacement.replace(path)
        with pytest.raises(ValueError, match="admitted bank object changed"):
            bank.rewind()


def test_working_source_verification_ignores_git_assume_unchanged(tmp_path):
    def git(*args):
        return subprocess.check_output(["/usr/bin/git", *args], cwd=tmp_path, timeout=10)

    git("init", "-q")
    (tmp_path / "src").mkdir()
    source = tmp_path / "src/inert.py"
    source.write_text("VALUE = 1\n")
    git("add", "src")
    git(
        "-c",
        "user.name=Fixture",
        "-c",
        "user.email=fixture@example.invalid",
        "-c",
        "core.hooksPath=/dev/null",
        "commit",
        "-qm",
        "fixture",
    )
    tree = git("ls-tree", "-rz", "HEAD", "--", "src")
    provenance.verify_working_tree(tmp_path, tree, ("src",))
    git("update-index", "--assume-unchanged", "src/inert.py")
    source.write_text("VALUE = 2\n")
    assert not git("status", "--porcelain")
    with pytest.raises(ValueError, match="working execution bytes"):
        provenance.verify_working_tree(tmp_path, tree, ("src",))


def test_effective_module_origin_checked_against_authenticated_install(tmp_path, monkeypatch):
    approved = tmp_path / "inert" / "__init__.py"
    approved.parent.mkdir()
    approved.touch()
    dist = SimpleNamespace(version="1.0", locate_file=lambda _: approved)
    spec = SimpleNamespace(origin=str(approved), submodule_search_locations=[str(approved.parent)])
    monkeypatch.setattr(provenance.importlib.metadata, "distribution", lambda _: dist)
    monkeypatch.setattr(provenance.importlib.util, "find_spec", lambda _: spec)
    args = (tmp_path, {"inert": "inert/__init__.py"}, {"inert": "1.0"})
    provenance.check_module_origins(*args)
    spec.origin = str(tmp_path / "shadow.py")
    with pytest.raises(ValueError, match="effective module origin"):
        provenance.check_module_origins(*args)


def test_launcher_rejects_extra_archive_import_root(tmp_path):
    stdlib = tmp_path / "lib" / "python3.11"
    roots = [str(stdlib), str(stdlib / "lib-dynload")]
    assert launcher._normalize_import_roots(stdlib, roots) == list(map(Path, roots))
    archive = stdlib.parent / "shadow.zip"
    with pytest.raises(ValueError, match="unauthenticated interpreter import root"):
        launcher._normalize_import_roots(stdlib, [str(archive), *roots])


def _inert_launcher_job(sleep_seconds, charge_ns, sender):
    with sender:
        sender.send(("a" * 64, charge_ns))
        time.sleep(sleep_seconds)


def _inert_admitted_job(preliminary_sleep, effective, charge_ns, sender):
    with sender:
        time.sleep(preliminary_sleep)
        sender.send(("admitted-seconds", effective))
        assert sender.recv() == "proceed"
        sender.send(("b" * 64, charge_ns))


def test_outer_deadline_covers_bootstrap_and_checks_charge_after_reaping():
    with pytest.raises(TimeoutError, match="outer EXP-047 deadline"):
        launcher._bounded_job(_inert_launcher_job, (30.0, 500000000), time.monotonic_ns(), 0.5)
    with pytest.raises(TimeoutError, match="completion exceeded"):
        launcher._bounded_job(_inert_launcher_job, (0.35, 100000000), time.monotonic_ns(), 4)
    assert (
        launcher._bounded_job(
            _inert_launcher_job,
            (0.0, 2000000000),
            time.monotonic_ns(),
            4,
        )
        == "a" * 64
    )


def test_outer_group_requires_admission_before_using_larger_exact_budget():
    with pytest.raises(TimeoutError, match="preliminary deadline"):
        launcher._bounded_job(
            _inert_admitted_job,
            (30, 3, 2000000000),
            time.monotonic_ns(),
            4,
            preliminary_seconds=1,
        )
    with pytest.raises(ValueError, match="invalid admitted wall"):
        launcher._bounded_job(
            _inert_admitted_job,
            (0, 5, 2000000000),
            time.monotonic_ns(),
            4,
            preliminary_seconds=1,
        )
    assert (
        launcher._bounded_job(
            _inert_admitted_job,
            (0, 3, 2000000000),
            time.monotonic_ns(),
            4,
            preliminary_seconds=1,
        )
        == "b" * 64
    )


def test_inner_supervisor_cannot_export_an_undercharged_success(monkeypatch):
    monkeypatch.setattr(receipt.time, "monotonic_ns", lambda: 1252000000)
    with pytest.raises(TimeoutError, match="accepted wall charge"):
        receipt.check_charge(0, 1050000000, 5)
    receipt.check_charge(0, 1500000000, 5)


def test_signed_custody_seal_binds_parent_stratum_bytes(tmp_path, monkeypatch):
    c = measured.load(CONFIG)
    jc = build.load(Path(c.build_config))
    h = "a" * 64
    release = dataclasses.replace(_release("development"), parents_sha256=h)
    # A substitution cannot reach the custody audit or the bank path.
    monkeypatch.setattr(build, "custody_receipt", lambda *_: pytest.fail("unexpected custody read"))
    with pytest.raises(ValueError, match="parent allocation"):
        measured._sealed_banks(
            dict(audit={}, parents_sha256="b" * 64, bank_bytes=1), release, jc, {}
        )


def test_forecast_binds_both_full_profiles_and_charges_smoke(tmp_path, monkeypatch):
    c = measured.load(CONFIG)
    jc = build.load(Path(c.build_config))
    h = "a" * 64
    release = dataclasses.replace(_release("development"), smoke_sha256=h, forecast_sha256=h)
    lengths = measured.smoke_lengths(c.smoke)
    smoke = dict(
        integration_sha256=h,
        review_sha256=h,
        inputs_sha256=h,
        reserved_sequences=6066,
        completed_sequences=6066,
        elapsed_seconds=100.0,
        bytes=2000000,
        admission_seconds=15.0,
        timings={
            arm: dict(load_seconds=10.0, unload_seconds=2.0, groups=[0.1] * len(lengths))
            for arm in jc.checkpoints
        },
    )
    forecast = dict(
        smoke_sha256=h,
        dry_sha256=h,
        transport_sha256=h,
        development_overhead_seconds=200.0,
        final_overhead_seconds=250.0,
    )
    banks = {"development": ("b" * 64, 100), "final": ("c" * 64, 100)}
    transport = dict(
        host=release.host,
        integration_sha256=h,
        stages={
            mode: dict(
                bank_sha256=bank[0],
                bank_bytes=bank[1],
                replay_passes=4,
                bank_preflight_seconds=5.0,
                bank_replay_seconds=5.0,
                supervisor_hash_seconds=5.0,
                publication_seconds=5.0,
                watchdog_seconds=5.0,
            )
            for mode, bank in banks.items()
        },
    )
    dry = dict(
        synthetic=True,
        stages={
            mode: dict(
                logical_records=getattr(c, mode).max_sequences // 3,
                completed_sequences=getattr(c, mode).max_sequences,
                reserved_sequences=getattr(c, mode).max_sequences,
                bytes=getattr(c, mode).max_sequences // 3 * sum(receipt.STREAMS.values()),
                serialized_summary_bytes=100,
                io_wall_seconds=10.0,
                aggregation_hash_wall_seconds=10.0,
            )
            for mode in ("development", "final")
        },
    )
    monkeypatch.setattr(measured, "_terminal", lambda *_: smoke)
    monkeypatch.setattr(
        measured,
        "_tracked",
        lambda path, _: {
            "forecast.json": forecast,
            "dry-evidence.json": dry,
            "transport.json": transport,
        }[path.name],
    )
    limits = measured._forecast_limits(c, jc, release, tmp_path, tmp_path, banks)
    assert limits == caller.Limits(7100, 98000000, 93312)
    # Long final groups exceed its cumulative budget while development still fits.
    for arm in jc.checkpoints:
        smoke["timings"][arm]["groups"][4] = 0.2  # total length 3, outside dev range
    with pytest.raises(ValueError, match="complete-profile forecast"):
        measured._forecast_limits(c, jc, release, tmp_path, tmp_path, banks)
    for arm in jc.checkpoints:
        smoke["timings"][arm]["groups"][4] = 0.1
    dry["stages"]["final"]["io_wall_seconds"] = 172800.0
    with pytest.raises(ValueError, match="complete-profile forecast"):
        measured._forecast_limits(c, jc, release, tmp_path, tmp_path, banks)
    dry["stages"]["final"]["io_wall_seconds"] = 10.0
    dry["stages"]["final"]["bytes"] = 2_000_000_000
    with pytest.raises(ValueError, match="forecast must reserve"):
        measured._forecast_limits(c, jc, release, tmp_path, tmp_path, banks)
