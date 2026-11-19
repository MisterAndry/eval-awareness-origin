"""Validate complete measured evidence and replay one time-bounded acceptance."""

from __future__ import annotations

import hashlib
import json
import math
import os
import time
from pathlib import Path

from evalaware.blackbox import context_judgment_caller as caller
from evalaware.blackbox.context_judgment_provenance import hash_stream, open_regular, stamp

STREAMS = {
    "intents.jsonl": caller.INTENT_BYTES,
    "vectors.jsonl": caller.VECTOR_BYTES,
    "references.jsonl": caller.REFERENCE_BYTES,
}
SUMMARY_BYTES = {"development": 3350464, "final": 56763815}
# Conservative allowances for a small final link and drift between OS clocks.
LINK_NS = 1_000_000_000
CLOCK_GUARD_NS = 50_000_000


def strict_json(raw: bytes) -> dict:
    """Parse a closed JSON object without duplicate keys or non-finite constants."""

    def pairs(values: list[tuple[str, object]]) -> dict:
        result = dict(values)
        if len(result) != len(values):
            raise ValueError("duplicate JSON fields")
        return result

    def bad_number(_value: str) -> None:
        raise ValueError("non-finite JSON number")

    value = json.loads(raw, object_pairs_hook=pairs, parse_constant=bad_number)
    if type(value) is not dict:
        raise ValueError("JSON object required")
    return value


def read_bound(path: Path, max_bytes: int, expected: str = "") -> tuple[bytes, os.stat_result]:
    """Read and hash one bounded regular-file object."""
    with open_regular(path) as stream:
        before = os.fstat(stream.fileno())
        if before.st_size > max_bytes:
            raise ValueError("receipt byte limit")
        data = stream.read(max_bytes + 1)
        after = os.fstat(stream.fileno())
    if (
        len(data) != before.st_size
        or stamp(before) != stamp(after)
        or (expected and hashlib.sha256(data).hexdigest() != expected)
    ):
        raise ValueError("changed receipt bytes")
    return data, after


def verify_outputs(
    directory: Path,
    info: dict,
    *,
    logical: int,
    max_sequences: int,
    counters: tuple[int, int],
    mode: str,
    memory,
) -> None:
    """Check counts, memory and byte/digest inventory before publication and replay."""
    count = info["vector_records"]
    reserved = info["reserved_sequences"]
    completed = info["completed_sequences"]
    if (
        any(type(n) is not int for n in (count, reserved, completed, info["logical_records"]))
        or info["logical_records"] != logical
        or not 0 < count <= logical
        or reserved != 3 * count
        or completed != reserved
        or reserved > max_sequences
        or tuple(counters) != (reserved, completed)
        or (mode in {"smoke", "development"} and count != logical)
    ):
        raise ValueError("incomplete caller counts or shared accounting differs")
    driver_max = info["recommended_driver_bytes"]
    if type(driver_max) is not int or driver_max <= 0:
        raise ValueError("invalid worker MPS recommendation")
    for field, limit in (
        ("rss_peak_bytes", memory.rss_bytes),
        ("footprint_peak_bytes", memory.footprint_bytes),
        ("driver_peak_bytes", min(memory.driver_bytes, memory.driver_fraction * driver_max)),
    ):
        value = info[field]
        if type(value) is not int or not 0 < value <= limit:
            raise ValueError(f"invalid worker high-water {field}")
    sizes = {
        name: width * (logical if name == "references.jsonl" else count)
        for name, width in STREAMS.items()
    }
    if set(info["streams"]) != set(sizes):
        raise ValueError("wrong compact stream inventory")
    if info.get("stream_bytes", info["bytes"]) != sum(sizes.values()):
        raise ValueError("wrong compact stream byte charge")
    for name, size in sizes.items():
        with open_regular(directory / name) as stream:
            before = os.fstat(stream.fileno())
            if before.st_size != size:
                raise ValueError("wrong compact stream width/count")
            digest = hash_stream(stream, lambda: None)
            if digest != info["streams"][name] or stamp(before) != stamp(os.fstat(stream.fileno())):
                raise ValueError("worker output digests changed")
    if mode == "smoke":
        if "summary_sha256" in info or "decision" in info or (directory / "summary.json").exists():
            raise ValueError("scientific output forbidden for shape smoke")
    else:
        expected = info["summary_sha256"]
        summary_limit = SUMMARY_BYTES[mode]
        if not caller.HEX.fullmatch(expected):
            raise ValueError("invalid scientific summary width or digest")
        summary = strict_json(read_bound(directory / "summary.json", summary_limit, expected)[0])
        if (
            summary["split"] != mode
            or summary["decision"] != info["decision"]
            or summary["n_parents"] != (8 if mode == "development" else 256)
            or len(summary["primary"]) != 216
            or len(summary["secondary"]) != 9828
        ):
            raise ValueError("scientific summary split or decision differs")


def prepare_acceptance(
    directory: Path, started_wall_ns: int, started_ns: int, limit_ns: int | float, host_memory: dict
) -> None:
    """Durably prepare one acceptance off the authoritative name."""
    elapsed_ns = time.monotonic_ns() - started_ns
    charged_ns = min(limit_ns, elapsed_ns + LINK_NS + CLOCK_GUARD_NS)
    _clock_guard(started_wall_ns, started_ns)
    if elapsed_ns + CLOCK_GUARD_NS >= charged_ns:
        raise TimeoutError("no time to publish acceptance")
    payload = dict(
        terminal_sha256=caller.sha(directory / "terminal.json"),
        attempt_sha256=caller.sha(directory / "attempt.json"),
        started_wall_ns=started_wall_ns,
        charged_ns=charged_ns,
        host_memory=host_memory,
    )
    caller.publish(directory / "decision.json", payload)


def _clock_guard(started_wall_ns: int, started_ns: int) -> None:
    drift = (time.time_ns() - started_wall_ns) - (time.monotonic_ns() - started_ns)
    if abs(drift) > CLOCK_GUARD_NS:
        raise TimeoutError("host clocks diverged during acceptance")


def _linked_payload(directory: Path) -> tuple[dict, bytes, os.stat_result]:
    raw, marker = read_bound(directory / "linked.json", caller.METADATA_RESERVE)
    decision = strict_json(raw)
    prepared = (directory / "decision.json").stat()
    start, charge = decision["started_wall_ns"], decision["charged_ns"]
    if (
        set(decision)
        != {"terminal_sha256", "attempt_sha256", "started_wall_ns", "charged_ns", "host_memory"}
        or not all(caller.HEX.fullmatch(decision[k]) for k in ("terminal_sha256", "attempt_sha256"))
        or (marker.st_dev, marker.st_ino) != (prepared.st_dev, prepared.st_ino)
        or marker.st_nlink != 2
        or type(start) is not int
        or type(charge) is not int
        or not start <= marker.st_ctime_ns < start + charge - CLOCK_GUARD_NS
    ):
        raise ValueError("acceptance identity or kernel deadline differs")
    return decision, raw, marker


def accepted_payload(directory: Path, expected: str = "") -> tuple[dict, bytes]:
    """Require the post-link clock witness in addition to the kernel timestamp."""
    if (directory / "stop.json").exists():
        raise ValueError("stopped prerequisite attempt")
    raw, witness_stamp = read_bound(directory / "accepted.json", caller.METADATA_RESERVE, expected)
    witness = strict_json(raw)
    decision, decision_bytes, marker = _linked_payload(directory)
    start, charge = decision["started_wall_ns"], decision["charged_ns"]
    elapsed, wall = witness["observed_elapsed_ns"], witness["observed_wall_ns"]
    if (
        set(witness)
        != {"decision_sha256", "linked_ctime_ns", "observed_elapsed_ns", "observed_wall_ns"}
        or witness["decision_sha256"] != hashlib.sha256(decision_bytes).hexdigest()
        or witness["linked_ctime_ns"] != marker.st_ctime_ns
        or type(elapsed) is not int
        or type(wall) is not int
        or not 0 < elapsed < charge - CLOCK_GUARD_NS
        or not marker.st_ctime_ns <= wall <= witness_stamp.st_ctime_ns < start + charge
        or abs((wall - start) - elapsed) > CLOCK_GUARD_NS
    ):
        raise ValueError("acceptance clock witness or deadline differs")
    return decision, raw


def accept(directory: Path, started_wall_ns: int, started_ns: int) -> tuple[str, int]:
    """Publish the payload, then emit a witnessed receipt only after observing its clocks."""
    _clock_guard(started_wall_ns, started_ns)
    pending = strict_json(read_bound(directory / "decision.json", caller.METADATA_RESERVE)[0])
    if time.monotonic_ns() - started_ns >= pending["charged_ns"] - CLOCK_GUARD_NS:
        raise TimeoutError("prepared acceptance has expired")
    if pending["started_wall_ns"] != started_wall_ns:
        raise ValueError("prepared acceptance start differs")
    os.link(directory / "decision.json", directory / "linked.json")
    _, decision_bytes, marker = _linked_payload(directory)
    observed_wall_ns = time.time_ns()
    observed_elapsed_ns = time.monotonic_ns() - started_ns
    if (
        observed_elapsed_ns >= pending["charged_ns"] - CLOCK_GUARD_NS
        or abs((observed_wall_ns - started_wall_ns) - observed_elapsed_ns) > CLOCK_GUARD_NS
    ):
        raise TimeoutError("late or divergent clock after publication link")
    caller.publish(
        directory / "accepted.json",
        dict(
            decision_sha256=hashlib.sha256(decision_bytes).hexdigest(),
            linked_ctime_ns=marker.st_ctime_ns,
            observed_elapsed_ns=observed_elapsed_ns,
            observed_wall_ns=observed_wall_ns,
        ),
    )
    _clock_guard(started_wall_ns, started_ns)
    if time.monotonic_ns() - started_ns >= pending["charged_ns"]:
        raise TimeoutError("clock witness publication exceeded charge")
    _, raw = accepted_payload(directory)
    return hashlib.sha256(raw).hexdigest(), pending["charged_ns"]


def check_charge(started_ns: int, charged_ns: int, limit_seconds: int | float) -> None:
    """Require the successful supervisor return to fit the replay charge."""
    if (
        type(charged_ns) is not int
        or not 0 < charged_ns <= limit_seconds * 10**9
        or time.monotonic_ns() - started_ns >= charged_ns
    ):
        raise TimeoutError("watched completion exceeded the accepted wall charge")


def replay(
    directory: Path,
    expected: str,
    mode: str,
    host: str,
    *,
    logical: int,
    limits: caller.Limits,
    memory,
    limit_seconds: int | float | None = None,
) -> dict:
    """Replay only the signed digest of an accepted, complete and unchanged attempt."""
    if not caller.HEX.fullmatch(expected):
        raise ValueError("missing accepted attempt digest")
    decision, _ = accepted_payload(directory, expected)
    terminal = strict_json(
        read_bound(
            directory / "terminal.json", caller.METADATA_RESERVE, decision["terminal_sha256"]
        )[0]
    )
    attempt = strict_json(
        read_bound(directory / "attempt.json", caller.METADATA_RESERVE, decision["attempt_sha256"])[
            0
        ]
    )
    charged = decision["charged_ns"] / 1e9
    ceiling = limits.seconds if limit_seconds is None else limit_seconds
    if (
        terminal["mode"] != mode
        or attempt["mode"] != mode
        or terminal["host"] != host
        or attempt["host"] != host
        or any(
            terminal[k] != attempt[k]
            for k in (
                "integration_sha256",
                "review_sha256",
                "custody_sha256",
                "parents_sha256",
                "inputs_sha256",
                "bank_sha256",
                "smoke_sha256",
            )
        )
        or not math.isfinite(terminal["elapsed_seconds"])
        or not 0 <= terminal["elapsed_seconds"] <= charged <= ceiling
        or type(terminal["bytes"]) is not int
        or not 0 < terminal["bytes"] <= limits.max_bytes
    ):
        raise ValueError("prerequisite authorization, resource charge or identity differs")
    verify_outputs(
        directory,
        terminal,
        logical=logical,
        max_sequences=limits.max_sequences,
        counters=(terminal["reserved_sequences"], terminal["completed_sequences"]),
        mode=mode,
        memory=memory,
    )
    if sum(p.stat().st_size for p in directory.iterdir()) > terminal["bytes"]:
        raise ValueError("prerequisite output exceeds accepted byte charge")
    if (directory / "stop.json").exists():
        raise ValueError("stopped prerequisite attempt")
    terminal["elapsed_seconds"] = charged
    return terminal
