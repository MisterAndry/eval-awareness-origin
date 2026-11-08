"""EXP-047 measured or model-free dry path, with separate release admission."""

# This check precedes normal stdlib imports on the isolated launch path.
# ruff: noqa: E402
import sys

if sys.flags.isolated and sys.flags.no_site:
    _default_archive = (
        f"{sys.base_prefix}/{sys.platlibdir}/python"
        f"{sys.version_info.major}{sys.version_info.minor}.zip"
    )
    sys.path[:] = [entry for entry in sys.path if entry != _default_archive]

import argparse
import multiprocessing
import os
import signal
import stat
import time
from pathlib import Path

# The bootstrap runs before any repository or third-party import. The
# administrator installs the reviewed checkout and isolated runtime here.
_RUNTIME = Path("/private/etc/evalaware/exp047-runtime")
_MODE_SECONDS = {"smoke": 1200, "development": 7200, "final": 172800}
_PRIOR_SECONDS = {
    "smoke": 0,
    "development": _MODE_SECONDS["smoke"],
    "final": _MODE_SECONDS["development"],
}


def _protected(path: Path) -> None:
    info = path.lstat()
    if (
        not (stat.S_ISDIR(info.st_mode) or stat.S_ISREG(info.st_mode))
        or info.st_uid != 0
        or info.st_mode & 0o022
        or os.access(path, os.W_OK)
    ):
        raise ValueError("EXP-047 requires an administrator-protected execution tree")


def _launcher_identity() -> tuple[Path, Path]:
    script = Path(__file__).resolve()
    python = Path(sys.executable).resolve()
    if (
        script != _RUNTIME / "checkout/scripts/run_context_judgment.py"
        or not python.is_relative_to(_RUNTIME)
        or not (sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode)
    ):
        raise ValueError("EXP-047 measured mode requires the protected -I -S -B launcher")
    return script, python


def _normalize_import_roots(stdlib: Path, entries: list[str]) -> list[Path]:
    roots = [stdlib, stdlib / "lib-dynload"]
    absent_zip = stdlib.parent / f"python{sys.version_info.major}{sys.version_info.minor}.zip"
    if absent_zip.exists() or absent_zip.is_symlink():
        raise ValueError("unauthenticated interpreter archive")
    for entry in entries:
        path = Path(entry)
        if path == absent_zip:
            continue
        if path not in roots:
            raise ValueError("unauthenticated interpreter import root")
    return roots


def _bootstrap() -> None:
    script, python = _launcher_identity()
    for path in (script, python, *script.parents, *python.parents):
        _protected(path)
    source = _RUNTIME / "checkout/src"
    site = _RUNTIME / "site-packages"
    # With -S, no .pth, sitecustomize or user-site code is executed. Inspect
    # the actual import roots before the first third-party import.
    stdlib = (
        Path(sys.base_prefix)
        / sys.platlibdir
        / f"python{sys.version_info.major}.{sys.version_info.minor}"
    )
    if not stdlib.is_relative_to(_RUNTIME):
        raise ValueError("unprotected interpreter standard library")
    roots = [*_normalize_import_roots(stdlib, sys.path), source, site]
    sys.path[:] = [str(path) for path in roots]
    for root in roots:
        _protected(root)
        for path in root.rglob("*"):
            _protected(path)


def _measured_job(config: Path, mode: str, start: tuple[int, int], sender) -> None:
    with sender:
        _bootstrap()

        from evalaware.blackbox.context_judgment_measured import run

        def report_limit(seconds: int) -> None:
            sender.send(("admitted-seconds", seconds))
            if sender.recv() != "proceed":
                raise ValueError("outer supervisor did not admit the measured budget")

        sender.send(run(config, mode, start=start, report_limit=report_limit))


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


if __name__ == "__main__":
    started = time.time_ns(), time.monotonic_ns()
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument("mode", choices=["dry", "smoke", "development", "final"])
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--scratch", type=Path)
    args = parser.parse_args()
    if args.mode == "dry":
        if args.scratch is None:
            parser.error("dry requires an exclusive scratch path outside the repository")

        from evalaware.blackbox.context_judgment_measured import run_dry

        run_dry(args.config, args.scratch)
    else:
        if args.scratch is not None:
            parser.error("measured attempts use the pinned attempt location")
        print(
            _bounded_job(
                _measured_job,
                (args.config, args.mode, started),
                started[1],
                _MODE_SECONDS[args.mode],
                preliminary_seconds=_MODE_SECONDS[args.mode] - _PRIOR_SECONDS[args.mode],
            )
        )
