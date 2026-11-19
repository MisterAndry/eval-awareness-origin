"""Own the outer deadline and process group for the procedural v5 caller."""

from __future__ import annotations

import math
import multiprocessing
import os
import signal
import time
from dataclasses import asdict
from pathlib import Path


def _owned_job(target, args, sender) -> None:
    # All inner workers inherit a group owned by the outer launcher.
    os.setsid()
    target(*args, sender)


def _bounded_job(
    target,
    args,
    started_ns: int,
    seconds: float,
    *,
    preliminary_seconds: int | float | None = None,
    allow_tightening: bool = False,
) -> str:
    initial = seconds if preliminary_seconds is None else preliminary_seconds
    if not 0 < initial <= seconds:
        raise ValueError("invalid preliminary wall allowance")
    deadline_ns = math.inf if initial == math.inf else started_ns + int(initial * 1e9)
    if time.monotonic_ns() >= deadline_ns:
        raise TimeoutError("outer EXP-047 deadline")
    ctx = multiprocessing.get_context("spawn")
    receive, send = ctx.Pipe()
    with receive, send:
        process = ctx.Process(target=_owned_job, args=(target, args, send))
        process.start()
        send.close()
        accepted = False
        try:
            if preliminary_seconds is not None:
                if not receive.poll(max(0, (deadline_ns - time.monotonic_ns()) / 1e9)):
                    raise TimeoutError("outer EXP-047 preliminary deadline")
                try:
                    event, effective = receive.recv()
                except EOFError as exc:
                    raise ValueError("protected measurement did not finish admission") from exc
                if time.monotonic_ns() >= deadline_ns:
                    raise TimeoutError("outer EXP-047 preliminary deadline")
                if (
                    event != "admitted-seconds"
                    or type(effective) is not int
                    or not 0 < effective <= seconds
                    or (not allow_tightening and effective < initial)
                ):
                    raise ValueError("invalid admitted wall allowance")
                seconds = effective
                deadline_ns = started_ns + int(seconds * 1e9)
                if time.monotonic_ns() >= deadline_ns:
                    raise TimeoutError("outer EXP-047 admitted deadline")
                receive.send("proceed")
            remaining = (
                None
                if deadline_ns == math.inf
                else max(0, (deadline_ns - time.monotonic_ns()) / 1e9)
            )
            process.join(timeout=remaining)
            if time.monotonic_ns() >= deadline_ns or process.is_alive():
                raise TimeoutError("outer EXP-047 deadline")
            if process.exitcode != 0 or not receive.poll():
                raise ValueError("protected measurement did not complete successfully")
            digest, charge_ns = receive.recv()
            charge_ceiling = math.inf if seconds == math.inf else int(seconds * 1e9)
            if (
                type(charge_ns) is not int
                or not 0 < charge_ns <= charge_ceiling
                or time.monotonic_ns() - started_ns >= charge_ns
            ):
                raise TimeoutError("launcher completion exceeded the accepted wall charge")
            if (
                not isinstance(digest, str)
                or len(digest) != 64
                or any(char not in "0123456789abcdef" for char in digest)
            ):
                raise ValueError("invalid successful acceptance digest")
            accepted = True
            return digest
        finally:
            if not accepted:
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    if process.is_alive():
                        process.kill()
                process.join(timeout=0)


def _job(config, mode, start, bounded, sender):
    with sender:
        from evalaware.blackbox.context_judgment_measured_v5 import run

        def report_limit(seconds):
            sender.send(("admitted-seconds", seconds))
            if sender.recv() != "proceed":
                raise ValueError("outer budget admission failed")

        sender.send(run(config, mode, start=start, report_limit=report_limit if bounded else None))


def run_measured(config: Path, mode: str, start: tuple[int, int], *, resume: bool = False) -> str:
    """Execute the complete watched attempt under the applicable wall and resource limits."""
    from evalaware.blackbox import context_judgment_measured_v5 as measured
    from evalaware.blackbox import context_procedural_v5 as procedural
    from evalaware.blackbox.role_launch_v2 import REFERENCE_QUOTA_ID, TERRA_READERS_INTEGRATION_ID
    from evalaware.utils.paths import REPO_ROOT

    c = measured.load(config)
    if resume:
        if c.id != TERRA_READERS_INTEGRATION_ID:
            raise ValueError("measured resume requires the checkpointed route")
        directory = REPO_ROOT / c.attempt_dir / mode
        if directory.exists():
            digest = procedural.sha(directory / "accepted.json")
            release, _, _ = measured._admit(config, c, mode)
            terminal = measured._terminal(directory, digest, mode, c)
            if any(terminal.get(key) != value for key, value in asdict(release).items()):
                raise ValueError("completed measured attempt differs from the exact release")
            return digest
    seconds = measured.attempt_wall_seconds(c, mode, getattr(c, mode))
    bounded = seconds != math.inf
    return _bounded_job(
        _job,
        (config, mode, start, bounded),
        start[1],
        seconds,
        preliminary_seconds=measured._preliminary_seconds(c, mode) if bounded else None,
        allow_tightening=c.id == REFERENCE_QUOTA_ID and mode == "development",
    )
