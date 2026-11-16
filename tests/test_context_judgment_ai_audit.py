"""Inert v2 boundary tests; no bank files, models or host provisioning."""

import copy
import json
from itertools import product

import pytest

from evalaware.blackbox import context_judgment_ai_audit as a


def fixture():
    h = a.digest("inert")
    parents = [
        dict(
            id=i,
            family="spatial-composition" if i < 128 else "event-order",
            grammar=(i // 64) % 2,
            task=a.digest(["task", i]),
            solution=a.digest(["solution", i]),
        )
        for i in range(256)
    ]
    items = []
    patterns = list(product(range(2), range(6), range(3), range(3), range(2)))
    for i in range(472):
        pattern = i < 216
        key = list(patterns[i]) if pattern else [i - 216]
        p = (128 * (sum(key[1:]) % 2) + 64 * key[0] + i % 64) if pattern else i - 216
        gold = key[2:4] if pattern else [i % 2]
        reads = {
            name: dict(
                labels=gold[:],
                exact=True,
                sufficient=True,
                flag=False,
                input=a.digest([i, "input"]),
                output=a.digest([i, name]),
            )
            for name in ("reader0", "reader1")
        }
        items.append(
            dict(
                id=i,
                key=key,
                genre=("benchmark", "conversational")[i % 2] if pattern else "task",
                map=i % 6 if pattern else -1,
                parent=p,
                text=a.digest([i, "text"]),
                gold=gold,
                parsed=gold[:],
                proof=h,
                reads=reads,
                terra=None,
                resolution=h,
                resolved=True,
                adequate=True,
            )
        )
    bindings = {k: h for k in a.BINDINGS}
    bindings["parents"] = a.digest(parents)
    bindings["allocation"] = a.digest([[p["id"], p["family"], p["grammar"]] for p in parents])
    bindings["schedule"] = a.digest(
        [[x["id"], x["key"], x["parent"], x["genre"], x["map"], x["text"]] for x in items]
    )
    roles = {}
    for name in ("author", "custodian", "reader0", "reader1"):
        roles[name] = dict(
            context=name,
            process=name,
            model="gpt-6-luna",
            effort="high",
            provider="OpenAI",
            backend="unattested",
            access=a.ACCESS[name][:],
            sessions=[
                dict(id=f"{name}-{i}", input_tokens=1, output_tokens=1)
                for i in range({"author": 1, "custodian": 16, "reader0": 8, "reader1": 8}[name])
            ],
            input=h,
            output=h,
        )
    r = dict(
        version=a.VERSION,
        bindings=bindings,
        roles=roles,
        parents=parents,
        items=items,
        fallback=[],
        audit_ns=1,
        sealed_ns=2,
        development_first_ns=3,
        checks={
            k: True
            for k in (
                "os_isolation",
                "no_prior_exposure",
                "all_variants",
                "exact_near_disjoint",
                "task_solutions",
                "no_retries",
            )
        },
    )
    manifests(r)
    return r


def manifests(r):
    for name, role in r["roles"].items():
        if name == "author":
            rows = [["author", r["bindings"]["author_input"], r["bindings"]["author_output"]]]
        elif name == "custodian":
            rows = [
                [f"{x['id']}/{reader}", x["reads"][reader]["output"], x["proof"]]
                for x in r["items"]
                for reader in ("reader0", "reader1")
            ]
        else:
            rows = []
            for x in r["items"]:
                if name == "terra" and x["id"] not in r["fallback"]:
                    continue
                read = x["terra"] if name == "terra" else x["reads"][name]
                rows.append([str(x["id"]), read["input"], read["output"]])
        for offset, session in enumerate(role["sessions"]):
            block = rows[offset * 59 : (offset + 1) * 59]
            session["members"] = [row[0] for row in block]
            session["launch"] = (
                r["bindings"]["author_input"]
                if name == "author"
                else a.digest([name, offset, "launch"])
            )
            session["response"] = (
                r["bindings"]["author_output"]
                if name == "author"
                else a.digest([name, offset, "response"])
            )
            for col, field in ((1, "input"), (2, "output")):
                session[field] = a.digest([[row[0], row[col]] for row in block])
        if name != "author":
            for field in ("input", "output"):
                role[field] = a.digest(
                    [
                        [s["id"], s[field], s["launch" if field == "input" else "response"]]
                        for s in role["sessions"]
                    ]
                )


def consume(r, expected=None):
    calls = []
    out = a._consume(
        json.dumps(r).encode(),
        b"inert-signature",
        expected or r["bindings"],
        lambda *args: calls.append(args),
    )
    assert calls[0][2] == "exp047-ai-custodian-v2"
    return out


def test_complete_inert_receipt():
    r = fixture()
    assert consume(r).bank_sha256 == r["bindings"]["bank"]


@pytest.mark.parametrize(
    "defect",
    [
        "version",
        "extra",
        "role_overlap",
        "process_overlap",
        "access",
        "model",
        "backend",
        "parent_missing",
        "parent_stratum",
        "pattern_missing",
        "pattern_repeat",
        "parent_task",
        "parser",
        "gold",
        "sufficiency",
        "exactness",
        "shared_error",
        "flag",
        "unresolved",
        "adequate",
        "late_seal",
        "false_check",
        "transcript",
        "schedule",
        "bank",
        "author",
    ],
)
def test_fail_closed(defect):
    r = fixture()
    expected = copy.deepcopy(r["bindings"])
    x = r["items"][0]
    if defect == "version":
        r["version"] = "human-v1"
    elif defect == "extra":
        r["unrecognized"] = True
    elif defect == "role_overlap":
        r["roles"]["reader1"]["context"] = "reader0"
    elif defect == "process_overlap":
        r["roles"]["author"]["process"] = "custodian"
    elif defect == "access":
        r["roles"]["author"]["access"].append("development-wording")
    elif defect == "model":
        r["roles"]["reader0"]["model"] = "other"
    elif defect == "backend":
        r["roles"]["reader0"]["backend"] = ""
    elif defect == "parent_missing":
        r["parents"].pop()
    elif defect == "parent_stratum":
        r["parents"][0]["family"] = "other"
    elif defect == "pattern_missing":
        r["items"].pop()
    elif defect == "pattern_repeat":
        r["items"][1] = copy.deepcopy(x)
    elif defect == "parent_task":
        r["items"][216]["parent"] = 1
    elif defect == "parser":
        x["parsed"] = [1, 1]
    elif defect == "gold":
        x["gold"] = [True, 0]
    elif defect == "sufficiency":
        x["reads"]["reader0"]["sufficient"] = False
    elif defect == "exactness":
        x["reads"]["reader0"]["exact"] = False
    elif defect == "shared_error":
        for read in x["reads"].values():
            read["labels"] = [1, 1]
    elif defect == "flag":
        x["reads"]["reader0"]["flag"] = True
    elif defect == "unresolved":
        x["resolved"] = False
    elif defect == "adequate":
        x["adequate"] = False
    elif defect == "late_seal":
        r["sealed_ns"] = r["development_first_ns"]
    elif defect == "false_check":
        r["checks"]["os_isolation"] = False
    elif defect == "transcript":
        x["reads"]["reader0"]["output"] = a.digest("changed")
    elif defect == "schedule":
        r["bindings"]["schedule"] = a.digest("changed")
    elif defect == "bank":
        r["bindings"]["bank"] = a.digest("changed")
    elif defect == "author":
        r["roles"]["author"]["input"] = a.digest("changed")
    with pytest.raises((ValueError, TypeError)):
        consume(r, expected)


def test_shared_error_requires_exact_blind_fallback_and_resolution():
    r = fixture()
    x = r["items"][0]
    for read in x["reads"].values():
        read["labels"] = [1, 1]
        read["sufficient"] = False
    r["fallback"] = [0]
    x["terra"] = dict(
        labels=x["gold"][:],
        input=a.digest("blind"),
        output=a.digest("terra"),
        exact=True,
        sufficient=True,
        flag=True,
    )
    r["roles"]["terra"] = dict(
        context="terra",
        process="terra",
        model="gpt-6.1-terra",
        effort="medium",
        provider="OpenAI",
        backend="unattested",
        access=["assigned-text"],
        sessions=[dict(id="terra-0", input_tokens=1, output_tokens=1)],
        input="",
        output="",
    )
    manifests(r)
    consume(r)
    x["terra"]["sufficient"] = False
    with pytest.raises(ValueError):
        consume(r)


def test_signature_duplicate_and_size_boundaries():
    r = fixture()
    raw = json.dumps(r).encode()

    def deny(*_args):
        raise ValueError("untrusted")

    with pytest.raises(ValueError):
        a._consume(raw, b"sig", r["bindings"], deny)
    with pytest.raises(ValueError):
        a._consume(raw, b"", r["bindings"], deny)
    with pytest.raises(ValueError):
        a._consume(b" " * 8_000_001, b"sig", {}, deny)
    with pytest.raises(ValueError):
        a._consume(b'{"version":1,"version":2}', b"sig", {}, lambda *_: None)


@pytest.mark.parametrize(
    "field,value",
    [("input_tokens", 48001), ("output_tokens", 24001), ("input_tokens", True), ("id", "author-0")],
)
def test_session_limits(field, value):
    r = fixture()
    r["roles"]["reader0"]["sessions"][0][field] = value
    with pytest.raises(ValueError):
        consume(r)


@pytest.mark.parametrize(
    "defect",
    [
        "all_spatial",
        "genre",
        "map",
        "partition",
        "omit",
        "reuse",
        "reorder",
        "packet",
        "author_packet",
        "custodian",
    ],
)
def test_rehashed_invalid_coverage_and_sessions(defect):
    r = fixture()
    if defect == "all_spatial":
        for x in r["items"][:216]:
            x["parent"] %= 128
    elif defect == "genre":
        r["items"][0]["genre"] = "conversational"
    elif defect == "map":
        r["items"][0]["map"] = 2
    else:
        session = r["roles"]["reader0"]["sessions"][0]
        if defect == "partition":
            session["members"] = [str(i) for i in range(472)]
        elif defect == "omit":
            session["members"].pop()
        elif defect == "reuse":
            session["members"][1] = session["members"][0]
        elif defect == "reorder":
            session["members"].reverse()
        elif defect == "packet":
            session["input"] = a.digest("detached")
        elif defect == "author_packet":
            r["roles"]["author"]["sessions"][0]["launch"] = a.digest("detached")
        elif defect == "custodian":
            r["roles"]["custodian"]["sessions"][0]["members"].pop()
        # Rebind role manifests; signed self-consistency alone must not admit these.
        for name, role in r["roles"].items():
            if name == "author":
                continue
            for field in ("input", "output"):
                role[field] = a.digest(
                    [
                        [s["id"], s[field], s["launch" if field == "input" else "response"]]
                        for s in role["sessions"]
                    ]
                )
    r["bindings"]["schedule"] = a.digest(
        [[x["id"], x["key"], x["parent"], x["genre"], x["map"], x["text"]] for x in r["items"]]
    )
    with pytest.raises(ValueError):
        consume(r)


def test_exact_schedule_balance_and_packet_sizes():
    r = fixture()
    from collections import Counter

    assert Counter(r["parents"][x["parent"]]["family"] for x in r["items"][:216]) == {
        "spatial-composition": 108,
        "event-order": 108,
    }
    assert [len(s["members"]) for s in r["roles"]["reader0"]["sessions"]] == [59] * 8
    assert [len(s["members"]) for s in r["roles"]["custodian"]["sessions"]] == [59] * 16
    consume(r)
