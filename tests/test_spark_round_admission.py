"""No network or real host actions. Exercise one-use round admission and replay."""

import hashlib
import json
import subprocess
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import pytest

from evalaware.compute import spark
from evalaware.compute import spark_round_admission as admission
from evalaware.compute.spark_exclusive import Exclusive
from evalaware.utils.config import from_dict, load_spark_config, load_yaml

LOW = "idle 58000000 1000000000000\nanon 500000\n"
HIGH = "idle 120000000 1000000000000\nanon 500000\n"
RECOVERY = "before_kb 58000000\nafter_kb 120000000\n"
BOUND = admission.Boundary(
    "new-wave", "old-wave", hashlib.sha256(b"old").hexdigest(), 62 * 2**30, 2048
)


class Fake:
    def __init__(self, path, *responses):
        self.config = load_spark_config("dgx-spark-b")
        self.path = path
        self.responses = iter(responses)
        self.sent = []

    def env_value(self, _):
        return str(self.path)

    def run(self, command, **kwargs):
        self.sent.append(command)
        return SimpleNamespace(returncode=0, stdout=next(self.responses), stderr="")


@pytest.fixture
def host(tmp_path):
    p = from_dict(Exclusive, load_yaml(Path("configs/compute/qwen-spark.yaml")))
    (tmp_path / "monitor.sha256").write_text(hashlib.sha256(b"same\n").hexdigest() + "\n")
    (tmp_path / "new-wave").mkdir()
    return replace(p, local=str(tmp_path), reserve_gib=18, container_gib=78)


@pytest.mark.parametrize(("read", "recovery"), [(HIGH, ""), (LOW, RECOVERY)])
def test_round_once(tmp_path, host, read, recovery):
    root = tmp_path / "new-wave"
    acc = Fake(tmp_path, read, read + read + recovery + HIGH)
    admission.admit(root, host, acc, BOUND, {})
    assert len(acc.sent) == 2 and "drop_caches" not in acc.sent[0]
    assert bool(recovery) == ("drop_caches" in acc.sent[1])
    assert admission.verify(root, host, BOUND, {})["flush"] == bool(recovery)
    with pytest.raises(ValueError):
        admission.admit(root, host, acc, BOUND, {})
    with pytest.raises(ValueError):
        admission.verify(root, host, BOUND, {"head": "changed"})
    with pytest.raises(ValueError):
        admission.verify(root, host, replace(BOUND, previous="other-wave"), {})
    path = root / "admit-outcome.json"
    path.write_text(json.dumps(dict(response="changed"), indent=1) + "\n")
    with pytest.raises(ValueError):
        admission.verify(root, host, BOUND, {})


@pytest.mark.parametrize(
    "bad",
    [
        "",
        LOW + LOW + HIGH,
        LOW + LOW + RECOVERY + LOW,
        HIGH + LOW + RECOVERY + HIGH,
        LOW + HIGH + RECOVERY + HIGH,
        LOW + LOW + RECOVERY + HIGH + "extra\n",
        LOW + LOW + RECOVERY.replace("58000000", "110000000") + HIGH,
    ],
)
def test_uncertain_outcome_never_retried(tmp_path, host, bad):
    root = tmp_path / "new-wave"
    acc = Fake(tmp_path, LOW, bad)
    with pytest.raises(ValueError):
        admission.admit(root, host, acc, BOUND, {})
    with pytest.raises(ValueError):
        admission.admit(root, host, acc, BOUND, {})
    assert not (root / "admit-confirmed.json").exists()
    assert len(acc.sent) == 2


@pytest.mark.parametrize(
    "bad",
    [
        "",
        LOW.replace("58000000", "26000000"),
        LOW.replace("500000", "5000000"),
        LOW + "extra\n",
        LOW.replace("anon 500000", "anon -1"),
    ],
)
def test_only_recovery_sized_shortfall(tmp_path, host, bad):
    acc = Fake(tmp_path, bad)
    with pytest.raises(ValueError):
        admission.admit(tmp_path / "new-wave", host, acc, BOUND, {})
    assert len(acc.sent) == 1 and "drop_caches" not in acc.sent[0]


@pytest.mark.parametrize(
    "failure", ["", "monitor", "previous", "memory", "gpu", "duplicate", "sync", "anon"]
)
def test_shell_before_action(tmp_path, host, failure):
    acc = Fake(tmp_path)
    action = spark.flush_script(acc.config.flush["image_id"])
    command = admission._command(host, acc, BOUND, True)
    assert command.count(action) == 1
    command = command.replace(action, "echo released\n")
    assert "drop_caches" not in command and "docker run" not in command
    wd = tmp_path / host.workspace
    out = wd / BOUND.previous / "out"
    out.mkdir(parents=True)
    (out / "result.json").write_bytes(b"old")
    (out.parent / "container").write_text("3" * 64 + "\n")
    if failure == "duplicate":
        (wd / "new-wave-admission").mkdir()
    mocks = r"""
export HOME="$PWD"
uname(){ echo aarch64; }
sleep(){ :; }
getconf(){ echo 100; }
sync(){ [[ $failure != sync ]]; }
awk(){
  case "$1" in
    *AnonPages*) if [[ $failure == anon ]]; then echo 4000000; else echo 500000; fi;;
    *Available*) echo 'MemTotal: 127600748'
       if [[ $failure == memory ]]; then echo 'MemAvailable: 120000000'
       else echo 'MemAvailable: 58000000'; fi;;
    *) echo 101;;
  esac
}
df(){ echo Avail; echo 1000000000000; }
grep(){ echo 'oom_kill 0'; }
sha256sum(){
  if [[ "${1:-}" == "-c" ]]; then
     shasum -a 256 -c --status
  else shasum -a 256; fi
}
nvidia-smi(){
    if [[ "$1" == --query-gpu* ]]; then echo 'NVIDIA GB10, 12.1, 610.57.04, 0'
    elif [[ "$failure" == gpu ]]; then echo 42; fi
}
docker(){
  if [[ "$1" == ps ]]; then printf '%064d\n%064d\n' 1 2
  elif [[ "$3" == *Image* ]]; then
    if [[ $failure == monitor ]]; then echo changed; else echo same; fi
  elif [[ $failure == previous ]]; then echo 'exited 1 true'
  else echo 'exited 0 false'; fi
}
"""
    script = f"failure={failure}\n" + mocks + spark.anchor_prologue(str(tmp_path)) + command
    res = subprocess.run(["bash", "-s"], input=script, cwd=tmp_path, text=True, capture_output=True)
    assert ("released" in res.stdout) == (not failure), res.stderr
    assert (res.returncode == 0) == (not failure), res.stderr


def test_failed_confirmation_never_consumed(tmp_path, host, monkeypatch):
    acc = Fake(tmp_path, LOW, LOW + LOW + RECOVERY + HIGH)
    root = tmp_path / "new-wave"
    publish = spark.publish_record

    def fail(path, data):
        if path.name == "admit-confirmed.json":
            raise OSError("lost confirmation")
        publish(path, data)

    monkeypatch.setattr(spark, "publish_record", fail)
    with pytest.raises(OSError):
        admission.admit(root, host, acc, BOUND, {})
    with pytest.raises(FileNotFoundError):
        admission.verify(root, host, BOUND, {})
    with pytest.raises(ValueError):
        admission.admit(root, host, acc, BOUND, {})
    assert len(acc.sent) == 2


def test_reuse_only_verified_opening(monkeypatch):
    from evalaware.blackbox import qwen_batch_run as run

    observed = []

    class Route:
        episodes = [SimpleNamespace(turns=[1])]

        def groups(self, b, turn):
            return [] if turn else [("entry", [], {})]

    b = SimpleNamespace(
        plan=SimpleNamespace(version="old"),
        bank=SimpleNamespace(cfg=SimpleNamespace(turns=4)),
        original=SimpleNamespace(modes=["invariant", "ordinary"]),
    )
    resume = SimpleNamespace(version="new", original_head="orig", anon_limit_mib=2048)

    def record(b, mode, groups, head, name, credentials, boundary=None):
        observed.append((name, head, credentials, boundary.previous if boundary else None))
        return dict(receipt=dict(output="a" * 64), footer=dict(reserved=62 * 2**30))

    monkeypatch.setattr(run.batch, "tracks", lambda b: {"c/single": Route(), "c/repeat": Route()})
    monkeypatch.setattr(run.waves, "process", record)
    run.collect(b, "now", Path("test"), resume)
    assert observed == [
        ("old-invariant-0", "orig", None, None),
        ("new-invariant-1", "now", Path("test"), "old-invariant-0"),
        ("new-ordinary-0", "now", Path("test"), "new-invariant-1"),
        ("new-ordinary-1", "now", Path("test"), "new-ordinary-0"),
    ]


@pytest.mark.parametrize(
    ("bad", "expected"),
    [
        ("", 0),
        ("arch", 91),
        ("cpu", 99),
        ("limit", 0),
        ("memory", 102),
        ("disk", 105),
        ("gpu", 109),
        ("oom", 108),
        ("compute", 107),
        ("monitor", 63),
        ("sleep", 90),
        ("previous", 61),
    ],
)
def test_paced_shell_unchanged_guards(tmp_path, host, bad, expected):
    from dataclasses import asdict

    from evalaware.compute import spark_setup as setup
    from evalaware.compute.spark_exclusive import guard_error

    paced = setup.Paced(**asdict(host), settle_s=5)
    cmd = admission._probe(paced, Fake(tmp_path), BOUND)
    assert "drop_caches" not in cmd and "docker run" not in cmd
    assert cmd.count("sleep 5 || exit 90") == 1 and cmd.count("sleep 2 || exit 96") == 1
    out = tmp_path / host.workspace / BOUND.previous / "out"
    out.mkdir(parents=True)
    (out / "result.json").write_bytes(b"old")
    (out.parent / "container").write_text("3" * 64 + "\n")
    mocks = r"""
export HOME="$PWD"
uname(){ if [[ $bad == arch ]]; then echo wrong; else echo aarch64; fi; }
getconf(){ echo 100; }
sleep(){ if [[ "$1" == 5 ]]; then [[ $bad != sleep ]] || return 1; else second=yes; fi; }
awk(){
  case "$1" in
    *AnonPages*) echo 500000;;
    *Available*) echo 'MemTotal: 127600748'
      if [[ $bad == memory ]]; then echo 'MemAvailable: 130000000'
      else echo 'MemAvailable: 120000000'; fi;;
    *) if [[ -z "${second:-}" ]]; then echo 500
       elif [[ $bad == cpu ]]; then echo 700
       elif [[ $bad == limit ]]; then echo 699
       else echo 505; fi;;
  esac
}
df(){ echo Avail; if [[ $bad == disk ]]; then echo 1; else echo 1000000000000; fi; }
grep(){ if [[ $bad == oom ]]; then echo 'oom_kill 1'; else echo 'oom_kill 0'; fi; }
sha256sum(){
  if [[ "${1:-}" == "-c" ]]; then shasum -a 256 -c --status
  else shasum -a 256; fi
}
nvidia-smi(){
    if [[ "$1" == --query-gpu* ]]; then
      if [[ $bad == gpu ]]; then echo busy; else echo 'NVIDIA GB10, 12.1, 610.57.04, 0'; fi
    elif [[ $bad == compute ]]; then echo 42; fi
}
docker(){
  if [[ "$1" == ps ]]; then printf '%064d\n%064d\n' 1 2
  elif [[ "$3" == *Image* ]]; then
    if [[ $bad == monitor ]]; then echo changed; else echo same; fi
  elif [[ $bad == previous ]]; then echo 'exited 1 true'
  else echo 'exited 0 false'; fi
}
"""
    source = f"bad={bad}\n" + mocks + spark.anchor_prologue(str(tmp_path)) + cmd
    res = subprocess.run(["bash", "-s"], input=source, cwd=tmp_path, text=True, capture_output=True)
    assert res.returncode == expected, (res.stderr, res.stdout)
    if not expected:
        assert res.stdout == HIGH
    if bad == "cpu":
        assert guard_error(expected, res.stdout) == "exit 99, busy ticks 200, limit 200"
        assert guard_error(expected, "busy_ticks 200 private\n") == "exit 99"


@pytest.mark.parametrize("reading", [HIGH, LOW])
def test_new_first_job_no_recovery(tmp_path, host, monkeypatch, reading):
    from evalaware.compute import spark_speed_restart as guard

    high = from_dict(guard.HighMemory, load_yaml(Path("configs/evals/qwen-spark-speed-high.yaml")))
    acc = Fake(tmp_path, reading + "spent\n")
    b = SimpleNamespace(runtime=SimpleNamespace(profile="test"), baseline=host, profile=host)
    monkeypatch.setattr(guard, "connect", lambda *_: (host, acc))
    if reading == HIGH:
        d = guard.high_only(tmp_path, b, BOUND, high, tmp_path)
        assert guard.high_only(tmp_path, b, BOUND, high, None) == d
    else:
        with pytest.raises(ValueError):
            guard.high_only(tmp_path, b, BOUND, high, tmp_path)
    assert len(acc.sent) == 1
    assert 'test -d "$job-admission"' in acc.sent[0] and 'test ! -e "$job"' in acc.sent[0]
    assert "mkdir" not in acc.sent[0] and "drop_caches" not in acc.sent[0]


@pytest.mark.parametrize(
    ("series", "exit_code"),
    [
        ("000", 0),
        ("1000", 0),
        ("002000", 0),
        ("2000", 0),
        ("01000", 0),
        ("3000", 111),
        ("11000", 112),
        ("201000", 112),
        ("00x000", 109),
        ("005", 111),
        ("0p000", 107),
        ("00q", 106),
        ("00r", 113),
        ("0z", 110),
        ("00d", 109),
    ],
)
def test_one_bounded_gpu_window(tmp_path, host, series, exit_code):
    from dataclasses import asdict

    from evalaware.compute import spark_setup as setup
    from evalaware.compute.spark_exclusive import parse_idle

    profile = setup.Window(**asdict(host), settle_s=5, zeros=3, pulse_pct=2, gap_s=1)
    guard = setup.service_guard(profile, Fake(tmp_path))
    body = guard[guard.index("    gpu_series=") : guard.index("    list_services()")]
    assert "docker" not in body and "drop_caches" not in body
    # Emulate nvidia-smi fail-closed grammar and every call in the series.
    mock = r"""
set -euo pipefail
expected="NVIDIA GB10, 12.1, 610.57.04, 0"
fields=name,compute_cap,driver_version,utilization.gpu
capture() { "$@" || return 1; printf '@'; }
sleep() { [[ $1 == 1 && $series != 0z ]]; }
nvidia-smi(){
  idx=$(wc -c <count)
  value=${series:idx:1}
  if [[ "$1" == --query-gpu* ]]; then
    printf x >> count
    if [[ $value == d ]]; then echo 'NVIDIA GB10, 12.1, 610.57.05, 0'
    elif [[ $value == r ]]; then return 1
    else echo "${expected%0}$value"; fi
  else
    if [[ $value == p ]]; then echo 42; elif [[ $value == q ]]; then return 1; fi
  fi
}
"""
    count = tmp_path / "count"
    count.write_bytes(b"")
    cmd = f"series={series}\n" + mock + body + 'echo "$gpu_series"\n'
    result = subprocess.run(
        ["bash", "-s"], input=cmd, text=True, cwd=tmp_path, capture_output=True, timeout=5
    )
    assert result.returncode == exit_code, result.stderr
    assert count.stat().st_size <= 6
    if not exit_code:
        assert result.stdout == series + "\n"
        assert parse_idle(profile, f"idle 120000000 1000000000000 {series}\n") == 120000000
    else:
        with pytest.raises(ValueError):
            profile.require(series)


@pytest.mark.parametrize(
    "series", ["0000", "20000", "0001000", "202000", "10", "00", "1", "000\n", ""]
)
def test_window_replay_rejects_unreachable_or_incomplete_series(host, series):
    from dataclasses import asdict

    from evalaware.compute.spark_exclusive import Window

    profile = Window(**asdict(host), settle_s=5, zeros=3, pulse_pct=2, gap_s=1)
    with pytest.raises(ValueError):
        profile.require(series)


def test_windowed_new_boundary_chain(tmp_path, host):
    from dataclasses import asdict

    from evalaware.compute.spark_exclusive import Window

    profile = Window(**asdict(host), settle_s=5, zeros=3, pulse_pct=2, gap_s=1)
    low = LOW.replace("\nanon", " 02000\nanon")
    high = HIGH.replace("\nanon", " 000\nanon")
    acc = Fake(tmp_path, low, low + low + RECOVERY + high)
    root = tmp_path / "new-wave"
    admission.admit(root, profile, acc, BOUND, {})
    assert admission.verify(root, profile, BOUND, {})["flush"]
    assert len(acc.sent) == 2 and "drop_caches" not in acc.sent[0]
    with pytest.raises(ValueError):
        admission.verify(root, host, BOUND, {})


def _released(high_only=True):
    return admission.ReleasedBoundary(
        **vars(BOUND),
        retired="former-wave",
        marker_epoch=1797259409,
        unreserved="not-reserved",
        interrupted="old-job",
        spent="spent-wave",
        spent_epoch=1797283183,
        before_kib=58000000,
        after_kib=120000000,
        high_only=high_only,
    )


def test_released_first_never_flushes(tmp_path, host):
    from evalaware.compute.spark_exclusive import Window

    cfg = Window(**vars(host), settle_s=5, zeros=3, pulse_pct=2, gap_s=1)
    low = LOW.replace("\nanon", " 000\nanon")
    high = HIGH.replace("\nanon", " 000\nanon")
    bound = _released()
    acc = Fake(tmp_path, low + bound.absence)
    with pytest.raises(ValueError, match="requires high memory"):
        admission.admit(tmp_path / BOUND.name, cfg, acc, bound, {})
    assert len(acc.sent) == 1 and "mkdir" not in acc.sent[0] and "drop_caches" not in acc.sent[0]
    with pytest.raises(ValueError, match="requires high memory"):
        admission._command(cfg, acc, bound, True)
    with pytest.raises(ValueError, match="requires high memory"):
        admission._verify(cfg, bound, low, low + low + RECOVERY + high)


@pytest.mark.parametrize("later", [False, True])
def test_spent_release_recheck_and_replay(tmp_path, host, later):
    from evalaware.compute.spark_exclusive import Window

    cfg = Window(**vars(host), settle_s=5, zeros=3, pulse_pct=2, gap_s=1)
    high = HIGH.replace("\nanon", " 000\nanon")
    first = LOW.replace("\nanon", " 000\nanon") if later else high
    bound = _released(not later)
    acc = Fake(tmp_path, first + bound.absence, first + first + (RECOVERY if later else "") + high)
    root = tmp_path / BOUND.name
    admission.admit(root, cfg, acc, bound, {})
    assert len(acc.sent) == 2 and ("drop_caches" in acc.sent[1]) == later
    assert [s.count("spent=spent-wave") for s in acc.sent] == [1, 2]
    assert admission.verify(root, cfg, bound, {})["flush"] == later
    with pytest.raises(ValueError):
        admission.verify(root, cfg, replace(bound, spent_epoch=1797283184), {})


@pytest.mark.parametrize("bad", ["", "expired", "job", "link", "checked", "memory", "stage"])
def test_spent_marker_shell(tmp_path, bad):
    old = tmp_path / "former-wave-admission"
    old.mkdir()
    marker = tmp_path / "spent-wave-admission"
    marker.mkdir()
    for name in ("before-release", "after-release"):
        (marker / name).write_text("spent-wave " + name + "\n")
    (marker / "memory").write_text(RECOVERY)
    if bad == "job":
        (tmp_path / "spent-wave").mkdir()
    if bad == "link":
        (tmp_path / "spent-wave").symlink_to("dangling")
    if bad == "checked":
        (marker / "checked").touch()
    if bad == "memory":
        (marker / "memory").write_text(RECOVERY + "\n")
    if bad == "stage":
        (marker / "after-release").write_text("bad\n")
    # Stand-ins for GNU file metadata calls in the Linux workspace.
    shell = r"""
set -euo pipefail
stat(){
    if [[ "$2" == "%s" ]]; then wc -c < "$3"
    elif [[ "$3" == "former-wave-admission" ]]; then echo 1797259409
    else echo 1797283183; fi
}
find(){ for path in "$1"/*; do printf .; done; }
wc(){ command wc "$@" | tr -d ' '; }
exact(){ "$@" 2>&1 | cmp -s - <(printf '%s\n' "$expected") || exit 61; }
"""
    bound = _released()
    if bad == "expired":
        bound = replace(bound, spent_epoch=bound.spent_epoch + 1)
    result = subprocess.run(
        ["bash", "-s"],
        input=shell + bound.check_retired(),
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=5,
    )
    assert (result.returncode == 0) == (bad == ""), result.stderr
