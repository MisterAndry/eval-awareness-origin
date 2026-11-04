"""Stdlib-only host deadline and owned-trainer cleanup for EXP-037."""

from __future__ import annotations

import math
import os
import re
import signal
import subprocess
import time


def _kill_group(process: subprocess.Popen) -> None:
    try:
        os.killpg(process.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass


def _docker(args: list[str], deadline: float) -> str:
    """Return Docker stdout within the shared deadline; kill its whole client group."""
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        raise TimeoutError("cleanup deadline exhausted")
    process = subprocess.Popen(
        ["docker", *args],
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
        start_new_session=True,
    )
    try:
        output, _ = process.communicate(timeout=max(0, deadline - time.monotonic()))
    except subprocess.TimeoutExpired as exc:
        _kill_group(process)
        # Never communicate without a timeout: grandchildren can inherit the pipe.
        if process.stdout is not None:
            process.stdout.close()
        try:
            process.wait(timeout=max(0, deadline - time.monotonic()))
        except subprocess.TimeoutExpired:
            pass
        raise TimeoutError("Docker cleanup timed out") from exc
    if process.returncode:
        raise RuntimeError("Docker cleanup query failed")
    return output.strip()


def run_limited(
    command: str,
    *,
    container: str,
    seconds: float,
    cleanup_seconds: float,
    expected_role: str = "trainer",
) -> int:
    """Run a command and verify named-container absence within one wall deadline.

    Implements EXP-037's job+cleanup cap. Return124 for a verified timeout,3 for
    unverified cleanup (requiring a stop), or the command exit status. A responsive
    client cannot guarantee a responsive daemon; uncertainty never admits another job.
    """
    if not re.fullmatch(r"evalaware-train-[a-z0-9][a-z0-9-]*", container):
        raise ValueError("only a named project trainer may be cleaned up")
    if expected_role not in {"trainer", "eval"}:
        raise ValueError("closed project role required")
    if any(not math.isfinite(x) or x <= 0 for x in (seconds, cleanup_seconds)):
        raise ValueError("positive finite wall caps required")
    started = time.monotonic()
    deadline = started + seconds + cleanup_seconds
    process = subprocess.Popen(["bash", "-c", command], start_new_session=True)
    timed_out = False
    try:
        code = process.wait(timeout=max(0, started + seconds - time.monotonic()))
    except subprocess.TimeoutExpired:
        timed_out = True
        try:
            os.killpg(process.pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
        try:
            process.wait(timeout=max(0, min(cleanup_seconds / 2, deadline - time.monotonic())))
        except subprocess.TimeoutExpired:
            _kill_group(process)
        _kill_group(process)  # also remove descendants after a prompt parent TERM exit
        code = 124
    # Give early failures only the cleanup allowance, never the unused job allowance.
    deadline = min(deadline, time.monotonic() + cleanup_seconds)
    query = ["ps", "-q", "--filter", f"name=^/{container}$"]
    try:
        if _docker(query, deadline):
            role = _docker(
                ["inspect", "--format", '{{index .Config.Labels "evalaware.role"}}', container],
                deadline,
            )
            if role != expected_role:
                raise RuntimeError("refused cleanup of an unexpected role")
            _docker(["kill", container], deadline)
            if _docker(query, deadline):
                raise RuntimeError("named trainer still running")
    except (OSError, TimeoutError, RuntimeError):
        print("EXP-037 cleanup unverified; stop all subsequent launches", flush=True)
        return 3
    return 124 if timed_out else code if code >= 0 else 128 - code
