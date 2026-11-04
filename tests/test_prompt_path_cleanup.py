"""Actual host-controller and fallback shell role safety, without a Docker daemon."""

import os
import subprocess
import time

import pytest

from evalaware.compute.deadline import run_limited
from evalaware.sft.spark_run import stop_script


def _docker(tmp_path, monkeypatch, role):
    state = tmp_path / "alive"
    state.touch()
    log = tmp_path / "calls"
    docker = tmp_path / "docker"
    docker.write_text("""#!/bin/sh
echo "$*" >> "$CALLS"
case "$1" in
ps)
  [ -e "$ALIVE" ] || exit 0
  case "$*" in
    *label=evalaware.role=trainer*) [ "$ROLE" = trainer ] || exit 0;;
    *label=evalaware.role=eval*) [ "$ROLE" = eval ] || exit 0;;
  esac
  echo abc123;;
inspect) echo "$ROLE";;
kill|stop) rm "$ALIVE";;
esac
""")
    docker.chmod(0o700)
    for key, value in {
        "ALIVE": str(state),
        "CALLS": str(log),
        "ROLE": role,
        "PATH": f"{tmp_path}:{os.environ['PATH']}",
    }.items():
        monkeypatch.setenv(key, value)
    return state, log


@pytest.mark.parametrize("role", ["trainer", "eval", "foreign"])
def test_actual_capability_timeout_only_kills_expected_eval_role(tmp_path, monkeypatch, role):
    state, log = _docker(tmp_path, monkeypatch, role)
    result = run_limited(
        "sleep 5",
        container="evalaware-train-exp038",
        seconds=0.02,
        cleanup_seconds=2,
        expected_role="eval",
    )
    assert result == (124 if role == "eval" else 3)
    assert state.exists() == (role != "eval")
    assert ("kill evalaware-train-exp038" in log.read_text()) == (role == "eval")


@pytest.mark.parametrize("role", ["trainer", "eval", "foreign"])
def test_fallback_never_certifies_wrong_role_absent_or_stops_it(tmp_path, monkeypatch, role):
    state, log = _docker(tmp_path, monkeypatch, role)
    result = subprocess.run(
        ["bash", "-c", stop_script("evalaware-train-exp038", role="eval")],
        capture_output=True,
        text=True,
        timeout=2,
    )
    assert result.returncode == (0 if role == "eval" else 1)
    assert state.exists() == (role != "eval")
    assert ("stop -t 60" in log.read_text()) == (role == "eval")
    if role != "eval":
        assert "absent" not in result.stdout


@pytest.mark.parametrize("stall", ["ps", "inspect", "kill"])
def test_eval_cleanup_queries_share_bounded_deadline(tmp_path, monkeypatch, stall):
    docker = tmp_path / "docker"
    docker.write_text(
        f'#!/bin/sh\n[ "$1" != {stall} ] || sleep 5\n'
        'case "$1" in\nps) echo running;;\ninspect) echo eval;;\nesac\n'
    )
    docker.chmod(0o700)
    monkeypatch.setenv("PATH", f"{tmp_path}:{os.environ['PATH']}")
    start = time.monotonic()
    assert (
        run_limited(
            "sleep 5",
            container="evalaware-train-exp038",
            seconds=0.02,
            cleanup_seconds=0.2,
            expected_role="eval",
        )
        == 3
    )
    assert time.monotonic() - start < 0.8
