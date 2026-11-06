"""Stdlib Spark-resident watchdog for future jobs (ADR-0042), independent of Mac SSH.

Runs inside the existing detached launch wrapper; never changes host/service settings.
Only the explicitly named container with the exact project role can be terminated.
"""

from __future__ import annotations

import json
import math
import os
import re
import signal
import subprocess
import time
from pathlib import Path

from evalaware.compute.deadline import _docker, _kill_group


def host_health() -> tuple[int, int]:
    """Read real host available RAM bytes and cumulative kernel OOM-kill count."""
    mem = {
        line.split(":")[0]: line.split(":")[1].split()[0]
        for line in Path("/proc/meminfo").read_text().splitlines()
    }
    vm = dict(line.split() for line in Path("/proc/vmstat").read_text().splitlines())
    available, oom = int(mem["MemAvailable"]) * 1024, int(vm["oom_kill"])
    if available < 0 or oom < 0:
        raise ValueError("invalid host health counters")
    return available, oom


def run_guarded(
    command: str,
    *,
    container: str,
    expected_role: str,
    seconds: float,
    cleanup_seconds: float,
    interval_seconds: float,
    min_available_bytes: int,
    journal: Path,
) -> int:
    """Run one segment, fail closed on RAM/OOM/unreadable health; verify owned cleanup.

    `seconds` is the admitted REMAINING logical-job allowance, never a renewed 20h cap.
    Journal is exclusive and fsynced per sample; absence/gaps block reconnect admission.
    """
    if (
        not re.fullmatch(r"evalaware-train-[a-z0-9][a-z0-9-]*", container)
        or expected_role not in {"trainer", "eval"}
        or any(not math.isfinite(x) or x <= 0 for x in (seconds, cleanup_seconds, interval_seconds))
        or seconds > 72000
        or cleanup_seconds > 60
        or interval_seconds > 60
        or min_available_bytes < 8 * 2**30
    ):
        raise ValueError("closed owned-role and finite existing safety envelope required")

    def kill_group(process: subprocess.Popen) -> bool:
        try:
            _kill_group(process)
            return True
        except OSError:
            return False

    started = time.monotonic()
    deadline = started + seconds
    process = None
    code, reason = 3, "health-unverified"
    with journal.open("x") as stream:

        def emit(event: str, **fields: object) -> None:
            stream.write(
                json.dumps(
                    {
                        "event": event,
                        "time": time.time(),
                        "elapsed": time.monotonic() - started,
                        "container": container,
                        "role": expected_role,
                        **fields,
                    }
                )
                + "\n"
            )
            stream.flush()
            os.fsync(stream.fileno())

        try:
            available, initial_oom = host_health()
            emit(
                "start",
                available=available,
                oom=initial_oom,
                seconds=seconds,
                cleanup_seconds=cleanup_seconds,
                interval_seconds=interval_seconds,
                floor=min_available_bytes,
            )
            if available < min_available_bytes:
                reason = "ram-floor"
            else:
                process = subprocess.Popen(["bash", "-c", command], start_new_session=True)
                while True:
                    available, oom = host_health()
                    emit("sample", available=available, oom=oom)
                    if available < min_available_bytes:
                        reason = "ram-floor"
                        break
                    if oom != initial_oom:
                        reason = "kernel-oom"
                        break
                    if time.monotonic() >= deadline:
                        reason = "job-deadline"
                        break
                    result = process.poll()
                    if result is not None:
                        code, reason = result if result >= 0 else 128 - result, "command-exit"
                        break
                    time.sleep(min(interval_seconds, max(0, deadline - time.monotonic())))
        except (OSError, KeyError, ValueError):
            reason = "health-unverified"
        finally:
            cleanup_deadline = min(deadline + cleanup_seconds, time.monotonic() + cleanup_seconds)
            # TERM a failed owned command group, then verify the exact labelled Docker role.
            if process is not None and (process.poll() is None or reason != "command-exit"):
                try:
                    os.killpg(process.pid, signal.SIGTERM)
                except ProcessLookupError:
                    pass
                except OSError:
                    reason = "cleanup-unverified"
            try:
                query = ["ps", "-q", "--filter", f"name=^/{container}$"]
                if _docker(query, cleanup_deadline):
                    role = _docker(
                        [
                            "inspect",
                            "--format",
                            '{{index .Config.Labels "evalaware.role"}}',
                            container,
                        ],
                        cleanup_deadline,
                    )
                    if role != expected_role:
                        raise RuntimeError("unexpected container role")
                    _docker(["kill", container], cleanup_deadline)
                    if _docker(query, cleanup_deadline):
                        raise RuntimeError("owned container absence unverified")
                if process is not None:
                    if not kill_group(process):
                        raise RuntimeError("owned process cleanup unverified")
                    process.wait(timeout=max(0, cleanup_deadline - time.monotonic()))
                cleaned = True
            except (OSError, RuntimeError, TimeoutError, subprocess.TimeoutExpired):
                cleaned = False
            if process is not None and not cleaned:
                kill_group(process)
            if not cleaned:
                code = 3
            elif reason != "command-exit":
                code = 124 if reason == "job-deadline" else 3
            emit("end", reason=reason, code=code, cleaned=cleaned)
    return code
