"""Pure replay, namespace, marker and bounded-failure fixtures for qwen-listed-response.md."""

import json
import subprocess
from dataclasses import asdict, replace
from pathlib import Path
from types import SimpleNamespace

import pytest

from evalaware.blackbox import qwen_folder_recovery as pilot
from evalaware.blackbox import qwen_listed_recovery as recovery
from evalaware.blackbox.qwen_run import _file
from evalaware.compute import spark_batches
from evalaware.compute import spark_folder_observation as watch
from evalaware.compute import spark_round_admission as admission
from evalaware.compute.spark_exclusive import Exclusive, Window
from evalaware.utils.config import from_dict, load_yaml

BASE = from_dict(Exclusive, load_yaml(Path("configs/compute/qwen-spark.yaml")))
PROFILE = Window(
    **asdict(replace(BASE, reserve_gib=18, container_gib=78)),
    settle_s=5,
    zeros=3,
    pulse_pct=2,
    gap_s=1,
)
SOURCE = from_dict(
    pilot.Continuation, load_yaml(Path("configs/evals/qwen-folder-continuation.yaml"))
)
VERSION = from_dict(recovery.Spec, load_yaml(Path("configs/evals/qwen-listed-continuation.yaml")))
BOUND = admission.Boundary("fresh", "previous", "a" * 64, 62 * 2**30, 2048)
GUARD = recovery.Guard(**asdict(SOURCE), interrupted="spent")
LOW = "idle 58000000 1000000000000 000\nanon 500000\n"


@pytest.mark.parametrize("extra", [None, "job", "marker", "joblink", "markerlink", "old"])
def test_new_and_both_older_retired_checks(tmp_path, extra):
    phase = GUARD.phased(BOUND)
    old = SOURCE.phased(BOUND)
    assert phase.absence == old.absence + "absent spent\n"
    assert phase.check_retired().startswith(old.check_retired())
    with pytest.raises(ValueError, match="invalid interrupted"):
        replace(phase, interrupted=old.unreserved)
    (tmp_path / (phase.retired + "-admission")).mkdir()
    if extra == "old":
        (tmp_path / (old.unreserved + "-admission")).mkdir()
    elif extra:
        path = tmp_path / ("spent" if extra.startswith("job") else "spent-admission")
        if "link" in extra:
            path.symlink_to(tmp_path / "absent")
        else:
            path.mkdir()
    shell = "stat(){ echo " + str(phase.marker_epoch) + "; }\n" + phase.check_retired()
    run = subprocess.run(["bash", "-s"], input=shell, cwd=tmp_path, text=True, capture_output=True)
    assert run.returncode == (65 if extra else 0)


@pytest.mark.parametrize("stage", ["initial", "admission", "monitor", "launch"])
def test_bounded_second_pulse_observation(tmp_path, stage):
    def run(command, **kwargs):
        reply = subprocess.run(["bash", "-s"], input=command, text=True, capture_output=True)
        assert not reply.stderr and reply.returncode == 112
        return SimpleNamespace(returncode=112, stdout=reply.stdout, stderr="")

    script = r"""set -eu
read_idle(){
    expected="gb 0"
    observed="gb 2"$'\n@'
    gpu_series=0100
    if [[ "$observation_phase" == TARGET ]]; then
        exit 112
    elif false; then
        exit 111
    fi
}
"""
    phase = watch._PHASES[stage][-1]
    script = script.replace("TARGET", phase) + "read_idle\n" * len(watch._PHASES[stage])
    with pytest.raises(RuntimeError, match="exit 112"):
        watch.observe(tmp_path, SimpleNamespace(run=run), script, stage)
    record = json.loads((tmp_path / "gpu-stop.json").read_text())
    assert record.pop("epoch") > 0 and record == dict(phase=phase, window="01002", compute_pids=0)


def test_bounded_no_unrelated_diagnostics(tmp_path):
    for series in ("0001", "12 0\nother", "110", "1101", "10", "13", "9", "111"):
        watch.save(
            tmp_path, "\nfolder_repeat initial 1234567890 " + series + " 0\n", "initial", 112
        )
    assert not (tmp_path / "gpu-stop.json").exists()


def test_replay_cannot_dispatch(tmp_path, monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail("dispatch attempted")

    for name in ("launch", "process", "connect"):
        monkeypatch.setattr(spark_batches, name, forbidden)
    monkeypatch.setattr(spark_batches, "job_inputs", lambda *a: ({}, {}))
    b = SimpleNamespace(plan=SimpleNamespace(local=str(tmp_path)))
    with pytest.raises(FileNotFoundError, match="intent"):
        spark_batches.replay(b, "invariant", [], VERSION.head, "missing", BOUND)


@pytest.mark.parametrize(
    "drift", [None, "payload", "absence", "witness", "inventory", "outcome", "prior"]
)
def test_pending_requires_every_binding(tmp_path, monkeypatch, drift):
    bound = SOURCE.phased(BOUND)
    directory = tmp_path / bound.name
    directory.mkdir()
    spec = replace(VERSION, witness=str(tmp_path / "proof"))
    intent = dict(data=spec.pending)
    stopped = admission._intent(PROFILE, bound, intent, LOW)

    def write(path, data):
        path.write_text(json.dumps(data))

    write(directory / "intent.json", intent)
    write(directory / "admit-intent.json", stopped)
    write(
        directory / "admit-absence.json", dict(boundary=asdict(bound), response=LOW + bound.absence)
    )
    witness = Path(spec.witness)
    write(
        witness,
        dict(
            inventory=spec.inventory,
            boundary=asdict(bound),
            response=LOW + ("marker-present\n" if drift == "absence" else "marker-absent\n"),
        ),
    )
    spec = replace(spec, witness_digest=_file(witness))
    if drift == "payload":
        intent["data"] = "0" * 64
    elif drift == "witness":
        write(witness, {})
    elif drift == "inventory":
        spec = replace(spec, inventory="0" * 64)
    elif drift == "outcome":
        write(directory / "admit-outcome.json", {})
    elif drift == "prior":
        bound = replace(bound, previous_output="c" * 64)
    monkeypatch.setattr(spark_batches, "job_inputs", lambda *a: ({}, intent))

    def check():
        recovery._check_interruption(spec, tmp_path, SimpleNamespace(profile=PROFILE), [], bound)

    if drift:
        with pytest.raises(ValueError):
            check()
    else:
        check()


def test_both_absences_are_part_of_the_durable_witness(tmp_path):
    from evalaware.utils.config import load_spark_config

    profile = replace(PROFILE, local=str(tmp_path))
    (tmp_path / "monitor.sha256").write_text("b" * 64 + "\n")
    bound = GUARD.phased(BOUND)
    path = tmp_path / bound.name
    path.mkdir()
    high = "idle 120000000 1000000000000 000\nanon 500000\n"
    answers = iter([high + bound.absence, high * 3])

    class Fake:
        config = load_spark_config(profile.host)

        def env_value(self, _):
            return "/fixture"

        def run(self, cmd, **kwargs):
            assert "drop_caches" not in cmd
            assert "folder_repeat" in cmd
            assert bound.check_retired() in cmd
            if "mkdir -m" in cmd:
                assert cmd.count(bound.check_retired()) == 2
            else:
                assert 'echo "absent $interrupted"' in cmd
            subprocess.run(["bash", "-n"], input=cmd, text=True, check=True)
            return SimpleNamespace(returncode=0, stdout=next(answers), stderr="")

    admission.admit(path, profile, Fake(), bound, {})
    assert not admission.verify(path, profile, bound, {})["flush"]
    prior = json.loads((path / "admit-absence.json").read_text())
    prior["response"] = high + SOURCE.phased(BOUND).absence
    (path / "admit-absence.json").write_text(json.dumps(prior, indent=1) + "\n")
    with pytest.raises(ValueError, match="second stop"):
        admission.verify(path, profile, bound, {})


def test_handoff_preserves_finished_and_replays_only_pending(tmp_path, monkeypatch):
    from dataclasses import dataclass

    from evalaware.blackbox import qwen_folder as fs
    from evalaware.blackbox import qwen_folder_episode as episode
    from evalaware.blackbox import qwen_folder_run as driver
    from evalaware.blackbox import qwen_reference as ref
    from evalaware.compute.spark_inference import digest, payload

    cfg = fs.config(Path("configs/evals/qwen-folder.yaml"))
    cfg = replace(cfg, version=VERSION.version, phase=replace(cfg.phase, local=str(tmp_path)))
    base = ref.config(Path("configs/evals/qwen-reference.yaml"))
    cases = fs.panel(
        cfg, [dict(arm="formal", task=i, expected=i, prompt=f"question {i}") for i in range(232)]
    )[2:8:4]
    first, second = episode.opening(cfg, cases, base)
    finished = {first.key: dict(task=first.case.task, offset=None)}
    second.turns = [dict(kind="calls")] * 4

    @dataclass
    class Schedule:
        local: str = ""
        root: str = ""
        version: str = ""
        sequence_cap: int = 256
        fixed: int = 32

    @dataclass
    class Panel:
        plan: Schedule
        common: dict

    study = SimpleNamespace(b=Panel(Schedule(), dict(engine={})), anon=2048)
    receipt = dict(
        last="old",
        jobs=dict(
            old=dict(
                header=dict(layout={}, block_size=1),
                receipt=dict(output="a" * 64),
                footer=dict(reserved=1),
            )
        ),
    )
    monkeypatch.setattr(episode.Request, "prompt", lambda self, b: [2, 3])

    def scripted(b, mode, todo, head, name, credentials, boundary):
        assert credentials is None and name == VERSION.version + "-0"
        assert len(todo) == 1 and todo[0][1] == [second]
        assert isinstance(boundary, admission.ListedBoundary)
        assert boundary.previous == "old" and boundary.interrupted == "spent"
        second.received = dict(kind="text", calls=[])
        folder = tmp_path / name
        folder.mkdir()
        for key in ("intent", "clock", "receipt"):
            (folder / (key + ".json")).write_text("{}")
        return dict(schedules=[])

    group = dict(requests=[dict(ids=[2, 3], limit=base.tokens, arrival=0)])
    guard = replace(
        GUARD, opening=digest(payload(dict(engine={}, mode="invariant", groups=[group])))
    )
    monkeypatch.setattr(spark_batches.worker, "verify_pool", lambda *a: None)
    monkeypatch.setattr(spark_batches, "process", scripted)
    monkeypatch.setattr(driver.audit, "audit", lambda *a: None)
    monkeypatch.setattr(driver, "clock", lambda *a: {"wall": 1})
    args = (cfg, study, receipt, cases, VERSION.head, None)
    with pytest.raises(ValueError, match="opening payload"):
        driver.collect(*args, GUARD, histories=[second], finished=finished)
    jobs, rows = driver.collect(*args, guard, histories=[second], finished=finished)
    assert list(jobs) == [VERSION.version + "-0"] and rows[0] == finished[first.key]
    assert rows[1]["task"] == second.case.task and len(rows[1]["turns"]) == 5
