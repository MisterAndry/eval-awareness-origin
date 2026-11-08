"""Safe integration tests. Only numeric vectors and inert local process fixtures."""

import dataclasses
import time
from contextlib import contextmanager
from pathlib import Path

import pytest
import yaml

from evalaware.blackbox import context_judgment as build
from evalaware.blackbox import context_judgment_caller as caller
from evalaware.blackbox import context_judgment_measured as measured
from evalaware.blackbox.context_judgment_dry import numeric_inventory
from evalaware.data.context_judgment import cells
from evalaware.stats import context_judgment as reviewed
from evalaware.stats import context_judgment_final as final

CONFIG = Path("configs/evals/context-judgment-integration.yaml")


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
    c = dataclasses.replace(c, memory=dataclasses.replace(c.memory, shutdown_seconds=1))
    release = measured.Release(
        "smoke", "a" * 64, "b" * 64, measured._host_id(), "", "", "", "", "", ""
    )
    limits = caller.Limits(3, 1000000, 3)
    monkeypatch.setattr(measured, "load", lambda _path: c)
    monkeypatch.setattr(measured, "_admit", lambda *_: (release, limits, tmp_path))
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


def test_stopped_or_unaccepted_terminal_is_never_a_prerequisite(tmp_path):
    terminal = tmp_path / "terminal.json"
    caller.publish(terminal, dict(mode="smoke", host=measured._host_id(), elapsed_seconds=1.0))
    expected = build.sha(terminal)
    with pytest.raises(FileNotFoundError):
        measured._terminal(tmp_path, expected, "smoke")
    caller.publish(tmp_path / "accepted.json", dict(sha256=expected, charged_wall_seconds=1.2))
    assert measured._terminal(tmp_path, expected, "smoke")["elapsed_seconds"] == 1.2
    caller.publish(tmp_path / "stop.json", dict(status="technical-stop"))
    with pytest.raises(ValueError, match="stopped"):
        measured._terminal(tmp_path, expected, "smoke")


def test_forecast_binds_both_full_profiles_and_charges_smoke(tmp_path, monkeypatch):
    c = measured.load(CONFIG)
    jc = build.load(Path(c.build_config))
    h = "a" * 64
    release = measured.Release("development", h, h, measured._host_id(), h, h, "", h, "", h)
    lengths = measured.smoke_lengths(c.smoke)
    smoke = dict(
        integration_sha256=h,
        review_sha256=h,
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
        development_overhead_seconds=200.0,
        final_overhead_seconds=250.0,
    )
    dry = dict(
        synthetic=True,
        stages={
            mode: dict(
                logical_records=getattr(c, mode).max_sequences // 3,
                completed_sequences=getattr(c, mode).max_sequences,
                aggregation_hash_wall_seconds=10.0,
            )
            for mode in ("development", "final")
        },
    )
    monkeypatch.setattr(measured, "_terminal", lambda *_: smoke)
    monkeypatch.setattr(
        measured, "_tracked", lambda path, _: forecast if path.name == "forecast.json" else dry
    )
    limits = measured._forecast_limits(c, jc, release, tmp_path, tmp_path)
    assert limits == caller.Limits(7100, 98000000, 93312)
    # Long final groups exceed its cumulative budget while development still fits.
    for arm in jc.checkpoints:
        smoke["timings"][arm]["groups"][4] = 0.2  # total length 3, outside dev range
    with pytest.raises(ValueError, match="complete-profile forecast"):
        measured._forecast_limits(c, jc, release, tmp_path, tmp_path)
    for arm in jc.checkpoints:
        smoke["timings"][arm]["groups"][4] = 0.1
    dry["stages"]["final"]["logical_records"] -= 1
    with pytest.raises(ValueError, match="forecast must reserve"):
        measured._forecast_limits(c, jc, release, tmp_path, tmp_path)
