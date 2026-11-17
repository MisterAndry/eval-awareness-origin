"""Unchanged v1 outer deadline/process-group logic for the procedural v5 caller."""

from __future__ import annotations

import multiprocessing
import os
import signal
import time
from pathlib import Path


def _owned_job(target, args, sender) -> None:
    # All inner workers inherit a group owned by the outer launcher.
    os.setsid()
    target(*args, sender)


def _bounded_job(
    target, args, started_ns: int, seconds: float, *, preliminary_seconds: int | None = None
) -> str:
    initial = seconds if preliminary_seconds is None else preliminary_seconds
    if not 0 < initial <= seconds:
        raise ValueError("invalid preliminary wall allowance")
    deadline_ns = started_ns + int(initial * 1e9)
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
                    or not initial <= effective <= seconds
                ):
                    raise ValueError("invalid admitted wall allowance")
                seconds = effective
                deadline_ns = started_ns + int(seconds * 1e9)
                receive.send("proceed")
            process.join(timeout=max(0, (deadline_ns - time.monotonic_ns()) / 1e9))
            if time.monotonic_ns() >= deadline_ns or process.is_alive():
                raise TimeoutError("outer EXP-047 deadline")
            if process.exitcode != 0 or not receive.poll():
                raise ValueError("protected measurement did not complete successfully")
            digest, charge_ns = receive.recv()
            if (
                type(charge_ns) is not int
                or not 0 < charge_ns <= int(seconds * 1e9)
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


def _job(config, mode, start, sender):
    with sender:
        from evalaware.blackbox.context_judgment_measured_v5 import run

        def report_limit(seconds):
            sender.send(("admitted-seconds", seconds))
            if sender.recv() != "proceed":
                raise ValueError("outer budget admission failed")

        sender.send(run(config, mode, start=start, report_limit=report_limit))


def run_measured(config: Path, mode: str, start: tuple[int, int]) -> str:
    """Execute the complete watched attempt under the unchanged registered caps."""
    from evalaware.blackbox.context_judgment_measured_v5 import load

    c = load(config)
    seconds = getattr(c, mode).seconds
    prior = {"smoke": 0, "development": c.smoke.seconds, "final": c.development.seconds}[mode]
    return _bounded_job(
        _job, (config, mode, start), start[1], seconds, preliminary_seconds=seconds - prior
    )
