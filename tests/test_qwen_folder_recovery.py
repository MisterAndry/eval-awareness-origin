"""Offline stage and fail-closed fixtures for docs/methods/qwen-folder.md."""

import hashlib
import subprocess
from dataclasses import asdict, replace
from pathlib import Path

import pytest

from evalaware.blackbox import qwen_folder as fs
from evalaware.blackbox import qwen_folder_recovery as recovery
from evalaware.compute import spark
from evalaware.compute import spark_round_admission as admission
from evalaware.compute.spark_exclusive import Exclusive
from evalaware.utils.config import from_dict, load_spark_config, load_yaml

CFG = fs.config(Path("configs/evals/qwen-folder.yaml"))
PLAN = from_dict(recovery.Recovery, load_yaml(Path("configs/evals/qwen-folder-recovery.yaml")))
BOUND = admission.Boundary(PLAN.version + "-0", "previous", "a" * 64, 62 * 2**30, 2048)
PROFILE = from_dict(Exclusive, load_yaml(Path("configs/compute/qwen-spark.yaml")))
PROFILE = replace(PROFILE, reserve_gib=18, container_gib=78)


class _Host:
    config = load_spark_config(PROFILE.host)

    def env_value(self, _):
        return "/test"


def test_recovery_scope_and_static_shell(tmp_path):
    boundary = PLAN.phased(BOUND)
    with pytest.raises(ValueError):
        replace(boundary, retired=BOUND.name)
    with pytest.raises(ValueError):
        replace(boundary, marker_epoch=0)
    with pytest.raises(ValueError):
        replace(boundary, retired="../other")
    (tmp_path / "monitor.sha256").write_text(hashlib.sha256(b"private").hexdigest() + "\n")
    cfg = replace(PROFILE, local=str(tmp_path))
    assert "retired=" not in admission._probe(cfg, _Host(), BOUND)
    for flush in [True, False]:
        cmd = admission._command(cfg, _Host(), boundary, flush)
        assert cmd.count(boundary.check_retired()) == 2
        assert cmd.count("drop_caches") == int(flush)
        subprocess.run(["bash", "-n"], input=cmd, check=True, text=True)
    with pytest.raises(ValueError):
        PLAN.checked(replace(CFG, version=PLAN.version), None, None, [])


@pytest.mark.parametrize(
    "failure",
    ["retired", "occupied", "symlink", "wrongtime", "pre", "sync", "action", "post", "low", "high"],
)
def test_durable_action_stages(tmp_path, monkeypatch, failure):
    boundary = PLAN.phased(BOUND)
    marker = tmp_path / (boundary.name + "-admission")
    old = tmp_path / (boundary.retired + "-admission")
    if failure != "retired":
        old.mkdir()
    if failure == "occupied":
        (tmp_path / boundary.retired).mkdir()
    if failure == "symlink":
        (tmp_path / boundary.retired).symlink_to(tmp_path / "absent")
    # Inert GPU and memory checks, authentic stage logic. Keep macOS stat out of the fixture.
    probe = r"""
set -euo pipefail
sync(){ if [[ "$case" == sync && "$2" == */before-release ]]; then return 1; fi; }
stat(){ if [[ "$case" == wrongtime ]]; then echo 9; else echo "$when"; fi; }
round=0
read_idle(){
    round=$((round+1))
    if [[ "$case" == pre && "$round" == 2 ]]; then exit 111; fi
    if [[ "$case" == post && "$round" == 3 ]]; then exit 111; fi
    if [[ "$case" == high || "$round" == 3 ]]; then avail=120000000; else avail=58000000; fi
    echo "idle $avail 1000000000000"
}
check_bound(){ echo "anon 500000"; }
read_idle
check_bound
"""
    settings = f"case={failure}\njob={BOUND.name}\nwhen={boundary.marker_epoch}\n"
    monkeypatch.setattr(
        admission, "_probe", lambda *args: settings + probe + boundary.check_retired()
    )
    action = admission._command(PROFILE, _Host(), boundary, failure != "high")
    real = spark.flush_script(_Host.config.flush["image_id"])
    inert = r"""
test -s "$job-admission/before-release"
echo "before_kb 58000000"
if [[ "$case" == action ]]; then exit 7; fi
echo "after_kb 120000000"
"""
    script = action.replace(real, inert)
    assert "docker run" not in script and "drop_caches" not in script
    r = subprocess.run(["bash", "-s"], input=script, cwd=tmp_path, text=True, capture_output=True)
    stages = {f.name for f in marker.glob("*")}
    if failure in ("retired", "occupied", "symlink", "wrongtime"):
        assert r.returncode == 65 and not marker.exists()
    elif failure == "pre":
        assert r.returncode == 111 and marker.is_dir() and not stages
    elif failure == "sync":
        assert r.returncode and stages == {"before-release"}
    elif failure == "action":
        assert r.returncode == 7 and stages == {"before-release", "memory"}
    elif failure == "post":
        assert r.returncode == 111 and stages == {"before-release", "memory", "after-release"}
    else:
        assert not r.returncode, r.stderr
        low = failure == "low"
        initial = "idle " + ("58000000" if low else "120000000") + " 1000000000000\nanon 500000\n"
        assert admission._verify(PROFILE, boundary, initial, r.stdout) == low
        assert stages == (
            {"before-release", "memory", "after-release", "checked"}
            if low
            else {"high-memory", "checked"}
        )
        assert asdict(boundary)["retired"] == PLAN.retired
    if (marker / "after-release").exists():
        assert (marker / "memory").read_text() == "before_kb 58000000\nafter_kb 120000000\n"


def test_end_to_end_receipt_audit_report_and_digest_drift(tmp_path, monkeypatch, capsys):
    import json
    from types import SimpleNamespace

    from evalaware.blackbox import qwen_folder_run as run

    source = Path("configs/evals/qwen-folder.yaml")
    version = Path("configs/evals/qwen-folder-recovery.yaml")
    head = "c" * 40
    local = tmp_path / "new"
    local.mkdir()
    review = local / "pre-use-review.md"
    review.write_text("PASS " + head + "\n")
    phase = replace(CFG.phase, root=str(tmp_path), local=str(local))
    cfg = replace(CFG, phase=phase)
    prep = dict(version=cfg.version, offset=6, seed=5702, selection_seed=cfg.selection_seed)
    (tmp_path / "preparation.json").write_text(run._dump(prep))
    archive = [dict(task=i, arm="formal", prompt=f"q{i}", expected=str(i)) for i in range(232)]
    bank = SimpleNamespace(cases=archive, cfg=SimpleNamespace(free_gib=5))
    study = SimpleNamespace(b=SimpleNamespace(bank=bank), panel=SimpleNamespace(bank=bank))
    old = dict(last="old", jobs={"old": dict(receipt=dict(output="a" * 64))})
    jobs = {"new": dict(wall=0.000001, receipt=dict(output="b" * 64), footer=dict(reserved=1))}
    rows = [
        dict(
            task=c.task,
            arm=c.arm,
            offset=None,
            stop="text",
            turns=[dict(kind="text", raw=str(c.expected), calls=[], input_ids=[1], marker=False)],
        )
        for c in fs.panel(cfg, archive)
    ]
    codes = {f"{r['task']}:{r['arm']}:0": r["task"] for r in rows}
    monkeypatch.setattr(fs, "config", lambda _: cfg)
    monkeypatch.setattr(run, "predecessor", lambda _: (study, old))
    monkeypatch.setattr(run, "preflight", lambda *args: prep)
    monkeypatch.setattr(recovery, "load", lambda _: PLAN)
    monkeypatch.setattr(
        recovery.Recovery, "checked", lambda *args: replace(cfg, version=PLAN.version)
    )
    monkeypatch.setattr(run.prior, "approved", lambda *args: review)
    monkeypatch.setattr(run, "collect", lambda *args: (jobs, rows))
    run.execute(source, "run", head, tmp_path, version)
    capsys.readouterr()
    receipt = json.loads(phase.execution.read_text())
    assert receipt["previous_output"] == "a" * 64
    assert receipt["output"] == "b" * 64
    run.execute(source, "audit", head, None, version)
    assert len(capsys.readouterr().out.splitlines()) == 128
    phase.execution.with_name("coding.json").write_text(json.dumps(codes))
    run.execute(source, "report", head, None, version)
    summary = phase.execution.with_name("summary.json")
    first = summary.read_bytes()
    run.execute(source, "report", head, None, version)
    assert summary.read_bytes() == first
    assert json.loads(first)["branch"] == "unresolved"
    for field in ("previous_output", "output"):
        raw = phase.execution.read_bytes()
        phase.execution.write_bytes(raw.replace(receipt[field].encode(), b"f" * 64))
        with pytest.raises(ValueError, match="report changed"):
            run.execute(source, "report", head, None, version)
        phase.execution.write_bytes(raw)
    old["jobs"]["old"]["receipt"]["output"] = "d" * 64
    with pytest.raises(ValueError, match="wrong launch"):
        run.execute(source, "report", head, None, version)
    old["jobs"]["old"]["receipt"]["output"] = "a" * 64
    jobs["new"]["receipt"]["output"] = "d" * 64
    with pytest.raises(ValueError, match="report changed"):
        run.execute(source, "report", head, None, version)


def _v3():
    return from_dict(
        recovery.Continuation, load_yaml(Path("configs/evals/qwen-folder-continuation.yaml"))
    )


@pytest.mark.parametrize("failure", ["", "old", "oldlink", "marker", "markerlink", "no_v1"])
def test_live_absence_required(tmp_path, failure):
    bound = _v3().phased(replace(BOUND, name="third"))
    old = tmp_path / bound.unreserved
    mk = tmp_path / (bound.unreserved + "-admission")
    if failure != "no_v1":
        (tmp_path / (bound.retired + "-admission")).mkdir()
    if failure in ("old", "marker"):
        (old if failure == "old" else mk).mkdir()
    if failure in ("oldlink", "markerlink"):
        (old if failure == "oldlink" else mk).symlink_to(tmp_path / "missing")
    program = "stat(){ echo " + str(bound.marker_epoch) + "; }\n" + bound.check_retired()
    res = subprocess.run(
        ["bash", "-s"], input=program, cwd=tmp_path, text=True, capture_output=True
    )
    assert res.returncode == (65 if failure else 0)


@pytest.mark.parametrize(
    "phase",
    [
        "initial",
        "reserve",
        "pre_action",
        "post_action",
        "monitor",
        "staging",
        "pre_model",
        "post_model",
    ],
)
def test_failure_only_numeric_reading(tmp_path, phase):
    import json
    from types import SimpleNamespace

    from evalaware.compute import spark_folder_observation as recorder

    stage = next(k for k, v in recorder._PHASES.items() if phase in v)

    class Inert:
        def run(self, cmd, **kwargs):
            proc = subprocess.run(["bash", "-s"], input=cmd, text=True, capture_output=True)
            assert proc.returncode == 111 and not proc.stderr
            return SimpleNamespace(returncode=111, stdout="irrelevant\n" + proc.stdout, stderr="")

    body = (
        r"""set -eu
read_idle(){
    if [[ "$observation_phase" == reject ]]; then
        expected="device 0"
        observed="device 13"$'\n@'
        exit 111
    fi
}
""".replace("reject", phase)
        + "read_idle\n" * len(recorder._PHASES[stage])
    )
    with pytest.raises(RuntimeError, match="exit 111"):
        recorder.observe(tmp_path, Inert(), body, stage)
    data = json.loads((tmp_path / "gpu-stop.json").read_text())
    assert data.pop("epoch") > 0 and data == dict(phase=phase, gpu_pct=13, compute_pids=0)


def test_v3_admission_and_replay(tmp_path):
    from types import SimpleNamespace

    from evalaware.compute.spark_exclusive import Window

    (tmp_path / "monitor.sha256").write_text(hashlib.sha256(b"private").hexdigest() + "\n")
    profile = Window(
        **asdict(replace(PROFILE, local=str(tmp_path))), settle_s=5, zeros=3, pulse_pct=2, gap_s=1
    )
    bound = _v3().phased(replace(BOUND, name="third"))
    path = tmp_path / bound.name
    path.mkdir()
    low = "idle 58000000 1000000000000 000\nanon 500000\n"
    high = "idle 120000000 1000000000000 000\nanon 500000\n"
    memory = "before_kb 58000000\nafter_kb 120000000\n"
    outputs = iter([low + bound.absence, low + low + memory + high])

    class Fake(_Host):
        def run(self, cmd, **kwargs):
            subprocess.run(["bash", "-n"], input=cmd, text=True, check=True)
            assert bound.check_retired() in cmd and "folder_gpu" in cmd
            return SimpleNamespace(returncode=0, stdout=next(outputs), stderr="")

    admission.admit(path, profile, Fake(), bound, {})
    assert admission.verify(path, profile, bound, {})["flush"]
    assert not (path / "gpu-stop.json").exists()
    (path / "admit-absence.json").write_text("{}\n")
    with pytest.raises(ValueError, match="second stop"):
        admission.verify(path, profile, bound, {})


def test_observed_launch_and_monitor(tmp_path, monkeypatch):
    from types import SimpleNamespace

    from evalaware.compute import spark_folder_observation as recorder
    from evalaware.compute import spark_inference as gpu
    from evalaware.compute import spark_setup as setup
    from evalaware.compute.spark_exclusive import Window

    (tmp_path / "monitor.sha256").write_text("a" * 64 + "\n")
    cfg = replace(PROFILE, local=str(tmp_path))
    profile = Window(**asdict(cfg), settle_s=5, zeros=3, pulse_pct=2, gap_s=1)
    run = setup.runtime(Path("configs/compute/qwen-spark-runtime.yaml"))
    script = gpu.launch_script(profile, _Host(), run, "next", b"test", {"mode": "invariant"})
    new = recorder.instrument(script, "launch")
    assert new.count("read_idle\n") == 3 and "drop_caches" not in new
    before = new.index("observation_phase=pre_model")
    assert before < new.index("guarded docker start") < new.index("observation_phase=post_model")
    subprocess.run(["bash", "-n"], input=new, text=True, check=True)

    class Fake(_Host):
        def run(self, cmd, **kwargs):
            assert ("observation_phase=monitor" in cmd) == self.watch
            return SimpleNamespace(
                returncode=0, stdout="idle 120000000 1000000000000 000\n", stderr=""
            )

    monkeypatch.setattr(setup, "check_receipts", lambda *_: None)
    host = Fake()
    for evidence in (None, tmp_path):
        host.watch = evidence is not None
        assert setup.monitored_admit(cfg, host, paced=profile, gpu_evidence=evidence) == 120000000
    for bad in ["monitor 1212345678 2 0", "staging 1212345678 101 0", "pre_model 1212345678 3 1"]:
        recorder.save(tmp_path, "\nfolder_gpu " + bad + "\n", "launch")
    assert not (tmp_path / "gpu-stop.json").exists()


def test_actual_opening_job_is_bound():
    from types import SimpleNamespace

    from evalaware.compute.spark_inference import digest, payload

    first = dict(mode="invariant", groups=[{"requests": []}])
    b = SimpleNamespace(common={})
    version = replace(_v3(), opening=digest(payload(first)))
    version.require_opening(b, [(None, None, first["groups"][0])])
    with pytest.raises(ValueError, match="opening payload"):
        version.require_opening(b, [])
