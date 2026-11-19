"""Unsigned procedural v5 audit, implementing ai-context-audit-v5.md.

Versioned derivation of v2 coverage/session checks; no old consumer is modified.
No signature, OS isolation or administrator trust is asserted.
"""

from __future__ import annotations

import hashlib
import json
import re
import time
from collections import Counter
from dataclasses import dataclass
from itertools import product

HEX = re.compile(r"[0-9a-f]{64}")
VERSION = "context-ai-audit-v5"
DEFAULT_AUTHOR = ("gpt-6-luna", "high")
DEFAULT_READER = ("gpt-6-luna", "high")
DEFAULT_CUSTODIAN = ("gpt-6-luna", "high")
DEFAULT_FALLBACK = ("gpt-6.1-terra", "medium")
BINDINGS = {
    "protocol",
    "instructions",
    "consumer",
    "config",
    "review",
    "bank",
    "parents",
    "allocation",
    "grammar0",
    "grammar1",
    "author_input",
    "author_output",
    "custody_proof",
    "mechanical_audit",
    "disjointness",
    "solution_audit",
    "schedule",
    "launch_profile",
}
ACCESS = {
    "author": ["abstract-spec"],
    "custodian": ["abstract-spec", "final", "development-wording", "audit"],
    "reader0": ["assigned-text"],
    "reader1": ["assigned-text"],
    "terra": ["assigned-text"],
}


def digest(value: object) -> str:
    """Return the canonical JSON SHA-256 used for v2 nested manifests."""
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    ).hexdigest()


def _keys(value: dict, keys: set[str]) -> None:
    if type(value) is not dict or set(value) != keys:
        raise ValueError("closed v5 fields required")


def _hash(value: str) -> None:
    if type(value) is not str or not HEX.fullmatch(value):
        raise ValueError("SHA-256 required")


def _true(value: object) -> None:
    if value is not True:
        raise ValueError("required procedural check failed")


@dataclass(frozen=True)
class AuditIdentity:
    """Validated identities only; conveys no measured/scoring release."""

    receipt_sha256: str
    bank_sha256: str
    parents_sha256: str


def consume(
    raw: bytes,
    expected: dict[str, str],
    *,
    phase: str = "seal",
    first_access_ns: int | None = None,
    author_identity: tuple[str, str] = DEFAULT_AUTHOR,
    paired_authors: tuple[tuple[str, str], ...] = (),
    reader_identity: tuple[str, str] = DEFAULT_READER,
    custodian_identity: tuple[str, str] = DEFAULT_CUSTODIAN,
    fallback_identity: tuple[str, str] = DEFAULT_FALLBACK,
    alternate_fallback: tuple[str, str] | None = None,
    adjudicated_custodian: tuple[str, str] | None = None,
    astra_custody_remainder: bool = False,
    allow_reader_replacement: bool = False,
    audit_continuation: bool = False,
    enforce_token_caps: bool = True,
) -> AuditIdentity:
    """Verify unsigned v5 procedural evidence under independently pinned bindings.

    Seal receipts have no invented future event. Complete replay supplies an
    already observed access timestamp from the immutable development attempt.
    The caller supplies author, reader and fallback identities from the reviewed route.
    This verifies consistent claims, not OS separation or external trust.
    """
    if len(raw) > 8_000_000 or phase not in {"seal", "complete"}:
        raise ValueError("bounded v5 receipt and phase required")
    if paired_authors and len(paired_authors) != 2:
        raise ValueError("exactly two paired authors required")
    if astra_custody_remainder and adjudicated_custodian is None:
        raise ValueError("Astra custody remainder requires an adjudicated third packet")

    def pairs(items: list) -> dict:
        value = dict(items)
        if len(value) != len(items):
            raise ValueError("duplicate JSON key")
        return value

    def bad(_s: str) -> None:
        raise ValueError("non-finite JSON")

    r = json.loads(raw, object_pairs_hook=pairs, parse_constant=bad)
    _keys(
        r,
        {
            "version",
            "bindings",
            "roles",
            "parents",
            "items",
            "fallback",
            "sealed_ns",
            "audit_ns",
            "development_first_ns",
            "checks",
        },
    )
    if r["version"] != VERSION or set(expected) != BINDINGS or r["bindings"] != expected:
        raise ValueError("unreviewed/legacy binding")
    for h in expected.values():
        _hash(h)
    times = [r[k] for k in ("audit_ns", "sealed_ns")]
    if (
        any(type(t) is not int or t <= 0 for t in times)
        or not times[0] < times[1] <= time.time_ns()
    ):
        raise ValueError("actual audit/seal events required")
    first = r["development_first_ns"]
    if phase == "seal":
        if first is not None or first_access_ns is not None:
            raise ValueError("seal phase cannot predict development access")
    elif (
        type(first) is not int or first != first_access_ns or not times[1] < first <= time.time_ns()
    ):
        raise ValueError("complete phase requires actual development event")
    _keys(
        r["checks"],
        {
            "procedural_separation",
            "journals_checked",
            "no_prior_exposure",
            "all_variants",
            "exact_near_disjoint",
            "task_solutions",
            "no_retries",
            "client_contexts_checked",
        },
    )
    for name, check in r["checks"].items():
        if name == "no_prior_exposure" and (audit_continuation or adjudicated_custodian):
            if check is not False:
                raise ValueError("previous audit exposure must be recorded")
            continue
        if name == "no_retries":
            if alternate_fallback is not None:
                if check is not False or not audit_continuation:
                    raise ValueError("fallback escalation must record the retry/exposure")
                continue
            if check is False and allow_reader_replacement:
                continue
            if adjudicated_custodian is not None:
                if check is not False:
                    raise ValueError("custody adjudication must record the repeated assignment")
                continue
        _true(check)
    roles = r["roles"]
    fallback = r["fallback"]
    names = {"author", "custodian", "reader0", "reader1"} | ({"terra"} if fallback else set())
    _keys(roles, names)
    contexts, processes = set(), set()
    for name, role in roles.items():
        _keys(
            role,
            {
                "context",
                "process",
                "model",
                "effort",
                "provider",
                "backend",
                "access",
                "sessions",
                "input",
                "output",
            },
        )
        for key in ("context", "process", "backend"):
            if type(role[key]) is not str or not role[key].strip():
                raise ValueError("role identity missing")
        if role["context"] in contexts or role["process"] in processes:
            raise ValueError("role overlap")
        contexts.add(role["context"])
        processes.add(role["process"])
        paired = name == "author" and bool(paired_authors)
        mixed = (
            paired
            or name == "terra"
            and alternate_fallback is not None
            or name == "custodian"
            and adjudicated_custodian is not None
        )
        if mixed:
            model, effort = "mixed", "mixed"
        elif name == "author":
            model, effort = author_identity
        elif name in {"reader0", "reader1"}:
            model, effort = reader_identity
        elif name == "terra":
            model, effort = fallback_identity
        else:
            model, effort = custodian_identity
        if (role["model"], role["effort"], role["provider"], role["access"]) != (
            model,
            effort,
            "OpenAI",
            ACCESS[name],
        ):
            raise ValueError("role model/access differs")
        _hash(role["input"])
        _hash(role["output"])
        sessions = role["sessions"]
        count = {
            "author": len(paired_authors) if paired else 1,
            "custodian": 16,
            "reader0": 8,
            "reader1": 8,
            "terra": (len(fallback) + 58) // 59,
        }[name]
        if type(sessions) is not list or len(sessions) != count:
            raise ValueError("session budget/coverage differs")
        for index, session in enumerate(sessions):
            _keys(
                session,
                {
                    "id",
                    "input_tokens",
                    "output_tokens",
                    "members",
                    "input",
                    "output",
                    "launch",
                    "response",
                    *({"model", "effort"} if mixed else set()),
                },
            )
            if mixed:
                if paired:
                    expected_identity = paired_authors[index]
                elif name == "custodian":
                    expected_identity = (
                        adjudicated_custodian
                        if index == 2 or (astra_custody_remainder and index > 2)
                        else custodian_identity
                    )
                else:
                    expected_identity = fallback_identity if index < 3 else alternate_fallback
                if (session["model"], session["effort"]) != expected_identity:
                    raise ValueError(
                        "paired author identity differs by slot"
                        if paired
                        else f"{'custodian' if name == 'custodian' else 'fallback tier'} "
                        "identity differs by slot"
                    )
            for field in ("input", "output", "launch", "response"):
                _hash(session[field])
            if type(session["id"]) is not str or not session["id"] or session["id"] in contexts:
                raise ValueError("session overlap")
            contexts.add(session["id"])
            for field, cap in (
                ("input_tokens", 24000 if name == "author" else 48000),
                ("output_tokens", 16000 if name == "author" else 24000),
            ):
                n = session[field]
                if type(n) is not int or n <= 0 or (enforce_token_caps and n > cap):
                    raise ValueError("token budget differs")
    if (
        roles["author"]["input"] != expected["author_input"]
        or roles["author"]["output"] != expected["author_output"]
    ):
        raise ValueError("author packet differs")
    parents = r["parents"]
    if type(parents) is not list or len(parents) != 256:
        raise ValueError("256 parents required")
    allocation = []
    for i, p in enumerate(parents):
        _keys(p, {"id", "family", "grammar", "task", "solution"})
        if type(p["id"]) is not int or p["id"] != i or type(p["grammar"]) is not int:
            raise ValueError("parent order/identity")
        _hash(p["task"])
        _hash(p["solution"])
        allocation.append([p["id"], p["family"], p["grammar"]])
    if Counter((p["family"], p["grammar"]) for p in parents) != Counter(
        {(f, g): 64 for f in ("spatial-composition", "event-order") for g in (0, 1)}
    ):
        raise ValueError("parent strata differ")
    if digest(parents) != expected["parents"] or digest(allocation) != expected["allocation"]:
        raise ValueError("inventory binding differs")
    patterns = list(product(range(2), range(6), range(3), range(3), range(2)))
    items = r["items"]
    if type(items) is not list or len(items) != 472:
        raise ValueError("216 patterns plus 256 tasks required")
    selected = []
    schedule = []
    for i, item in enumerate(items):
        _keys(
            item,
            {
                "id",
                "key",
                "genre",
                "map",
                "parent",
                "text",
                "gold",
                "parsed",
                "proof",
                "reads",
                "terra",
                "resolution",
                "resolved",
                "adequate",
            },
        )
        pattern = i < 216
        key = list(patterns[i]) if pattern else [i - 216]
        if item["id"] != i or type(item["id"]) is not int or item["key"] != key:
            raise ValueError("coverage/order differs")
        p = item["parent"]
        if type(p) is not int or not 0 <= p < 256 or (not pattern and p != i - 216):
            raise ValueError("task parent coverage differs")
        if pattern:
            g, regime, status, objective, order = key
            family = (regime + status + objective + order) % 2
            expected_parent = 128 * family + 64 * g + i % 64
            if (
                p != expected_parent
                or parents[p]["grammar"] != g
                or parents[p]["family"] != ("spatial-composition", "event-order")[family]
                or type(item["map"]) is not int
                or item["map"] != i % 6
                or item["genre"] != ("benchmark", "conversational")[i % 2]
            ):
                raise ValueError("representative family/genre/map rule differs")
        elif item["genre"] != "task" or type(item["map"]) is not int or item["map"] != -1:
            raise ValueError("task schedule differs")
        for h in (item["text"], item["proof"], item["resolution"]):
            _hash(h)
        gold = item["gold"]
        if (
            type(gold) is not list
            or len(gold) != (2 if pattern else 1)
            or any(type(v) is not int or v not in range(3 if pattern else 2) for v in gold)
            or type(item["parsed"]) is not list
            or any(type(v) is not int for v in item["parsed"])
            or item["parsed"] != gold
        ):
            raise ValueError("independent parser/solver differs from FACT SPEC")
        if pattern and gold != key[2:4]:
            raise ValueError("pattern target differs")
        reads = item["reads"]
        _keys(reads, {"reader0", "reader1"})
        flagged = False
        for read in reads.values():
            _keys(read, {"labels", "exact", "sufficient", "flag", "input", "output"})
            _hash(read["input"])
            _hash(read["output"])
            if any(type(read[k]) is not bool for k in ("exact", "sufficient", "flag")):
                raise ValueError("strict reader checks required")
            flagged |= (
                type(read["labels"]) is not list
                or any(type(v) is not int for v in read["labels"])
                or read["labels"] != gold
                or not read["exact"]
                or not read["sufficient"]
                or read["flag"]
            )
        if flagged:
            selected.append(i)
            t = item["terra"]
            _keys(t, {"labels", "input", "output", "exact", "sufficient", "flag"})
            for h in (t["input"], t["output"]):
                _hash(h)
            if (
                type(t["labels"]) is not list
                or any(type(v) is not int for v in t["labels"])
                or t["labels"] != gold
            ):
                raise ValueError("unresolved Terra label")
            _true(t["exact"])
            _true(t["sufficient"])
            if type(t["flag"]) is not bool:
                raise ValueError("strict Terra flag required")
        elif item["terra"] is not None:
            raise ValueError("unregistered fallback")
        _true(item["resolved"])
        _true(item["adequate"])
        schedule.append([i, key, p, item["genre"], item["map"], item["text"]])
    if fallback != selected or digest(schedule) != expected["schedule"]:
        raise ValueError("fallback/schedule differs")
    # Exact ordered partitions bind attested session counts/tokens to packet contents.
    for name, role in roles.items():
        rows = []
        paired = name == "author" and bool(paired_authors)
        if name == "author":
            if paired:
                rows = [
                    [member, session["launch"], session["response"]]
                    for member, session in zip(
                        ("author-prose", "author-table"), role["sessions"], strict=True
                    )
                ]
                if (
                    digest([row[1] for row in rows]) != expected["author_input"]
                    or digest([row[2] for row in rows]) != expected["author_output"]
                ):
                    raise ValueError("paired author digests differ")
            else:
                rows = [["author", expected["author_input"], expected["author_output"]]]
        elif name == "custodian":
            rows = [
                [f"{x['id']}/{reader}", x["reads"][reader]["output"], x["proof"]]
                for x in items
                for reader in ("reader0", "reader1")
            ]
        else:
            for x in items:
                if name == "terra" and x["id"] not in selected:
                    continue
                read = x["terra"] if name == "terra" else x["reads"][name]
                rows.append([str(x["id"]), read["input"], read["output"]])
        for offset, session in enumerate(role["sessions"]):
            width = 1 if paired else 59
            block = rows[offset * width : (offset + 1) * width]
            if (
                name == "author"
                and not paired
                and (
                    session["launch"] != expected["author_input"]
                    or session["response"] != expected["author_output"]
                )
            ):
                raise ValueError("author session packet differs")
            if session["members"] != [row[0] for row in block]:
                raise ValueError("session partition/order differs")
            for column, field in ((1, "input"), (2, "output")):
                if session[field] != digest([[row[0], row[column]] for row in block]):
                    raise ValueError("session packet manifest differs")
        for field in ("input", "output"):
            # Launch/response are hashes of the exact full transport bytes; manifest
            # hashes link their attested item membership, without parsing plaintext.
            manifest = [
                [s["id"], s[field], s["launch" if field == "input" else "response"]]
                for s in role["sessions"]
            ]
            if name == "author":
                if role[field] != expected["author_" + field]:
                    raise ValueError("author packet differs")
            elif role[field] != digest(manifest):
                raise ValueError("role transcript manifest differs")
    return AuditIdentity(hashlib.sha256(raw).hexdigest(), expected["bank"], expected["parents"])
