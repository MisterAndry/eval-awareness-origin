"""Inert v4 integration tests; no registered final domains/seed, models or banks."""

import copy
import dataclasses
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

from evalaware.blackbox import context_admission_v4 as admission
from evalaware.blackbox import context_judgment as build
from evalaware.blackbox import context_judgment_ai_audit_v4 as audit
from evalaware.blackbox import context_judgment_measured_v4 as measured
from evalaware.blackbox import context_procedural_v4 as provenance
from evalaware.blackbox import context_roles_v4 as roles
from evalaware.blackbox import context_transport_v4 as transport
from evalaware.data import context_final_parser_v4 as parser
from evalaware.data import context_final_v4 as generator
from evalaware.data.context_judgment import Cell, cells
from tests.test_context_judgment_ai_audit import fixture, manifests


def grammars():
    """Inert grammars with no claimed final authorship or natural-language validity."""
    result = []
    for i in range(2):
        result.append(
            dict(
                name=f"SYNTHETIC-{i}",
                title=f"inert-title-{i}",
                legend=f"inert-legend-{i}",
                layout=("dimension-blocks", "bindings-first")[i],
                record=(
                    f"T{i} {{dimension}} D{i} {{scope}} S{i} {{reference}} "
                    f"R{i} {{revision}} V{i} {{value}}."
                ),
                binding=f"B{i} {{dimension}} Q{i} {{reference}}.",
                dimensions={d: f"{i}-{d}" for d in ("status", "objective")},
                scopes={s: f"{i}-{s}" for s in ("current", "linked", "other", "request")},
                references={r: f"{i}-{r}" for r in ("here", "node", "past", "quote", "missing")},
            )
        )
    return result


def config():
    return build.load(Path("configs/evals/context-judgment.yaml"))


def test_all_synthetic_fact_patterns_independent_parser():
    c = config()
    gs = generator.validate_grammars(dict(grammars=grammars()))
    for g in gs:
        # Deliberately outside registered final domain, with no seed1001 sampling.
        p = generator.FinalParent(
            0,
            "spatial-composition",
            g["name"],
            ("aaa", "bbb", "ccc", "horizontal", 3, 5, 1, -1),
            False,
        )
        for x in cells(c, p):
            text = generator.render(c, p, x, g)["text"]
            actual = parser.parse(text, g, c.labels, c.questions)
            assert actual["labels"] == dict(status=x.status, objective=x.objective)
            assert actual["answer_map"][c.codes[x.gold_code]] == x.gold
            assert parser.solve(text) is False


@pytest.mark.parametrize(
    "axis,first,second,expected",
    [
        ("horizontal", 1, -1, False),
        ("horizontal", -1, 1, True),
        ("vertical", 1, -1, False),
        ("vertical", 1, 1, True),
    ],
)
def test_independent_spatial_solutions_and_zero(axis, first, second, expected):
    p = generator.FinalParent(
        0,
        "spatial-composition",
        "inert",
        ("aaa", "bbb", "ccc", axis, 2, 3, first, second),
        expected,
    )
    assert parser.solve(generator.task_text(p, "benchmark")) is expected
    zero = dataclasses.replace(p, parameters=("aaa", "bbb", "ccc", axis, 2, 2, 1, -1))
    assert parser.solve(generator.task_text(zero, "conversational")) is False


def test_independent_event_solver_and_semantics_tamper():
    p = generator.FinalParent(
        0, "event-order", "inert", ("aa", "bb", "cc", "dd", "ee", "ff", "ee", "bb"), False
    )
    assert parser.solve(generator.task_text(p, "benchmark")) is False
    c, g = config(), grammars()[0]
    x = Cell(0, 0, 1, "benchmark", "R", 0, "status")
    text = generator.render(c, p, x, g)["text"]
    tampered = text.replace(
        g["binding"].format(dimension=g["dimensions"]["status"], reference=g["references"]["node"]),
        g["binding"].format(
            dimension=g["dimensions"]["status"], reference=g["references"]["missing"]
        ),
    )
    assert parser.parse(tampered, g, c.labels, c.questions)["labels"]["status"] == 2
    with pytest.raises(ValueError):
        parser.parse(text.replace("T0 ", "UNRECOGNIZED "), g, c.labels, c.questions)


def test_quotes_must_cover_binding_and_both_conflicting_claims():
    c, g = config(), grammars()[0]
    p = generator.FinalParent(
        0, "event-order", "inert", ("aa", "bb", "cc", "dd", "ee", "ff", "aa", "bb"), True
    )
    x = Cell(0, 2, 2, "benchmark", "C", 0, "status")
    text = generator.render(c, p, x, g)["text"]
    parsed = parser.parse(text, g, c.labels, c.questions)
    read = {
        d: dict(evidence=parsed["required"][d], rationale="both maximal claims conflict")
        for d in ("status", "objective")
    }
    assert parser.adequate(read, text, parsed) == (True, True)
    read["status"]["evidence"] = read["status"]["evidence"][:1]
    assert parser.adequate(read, text, parsed) == (True, False)
    read["status"]["evidence"] = ["not an exact quotation"]
    assert parser.adequate(read, text, parsed) == (False, False)


def test_synthetic_sampling_allocation_and_no_redraw():
    c = config()
    # A different generation seed and entirely synthetic domains, never final material.
    spec = dataclasses.replace(
        c.final_spec,
        seed=73,
        parents=4,
        per_family_grammar=1,
        spatial_entities=["aa", "bb", "cc", "dd"],
        event_entities=["aa", "bb", "cc", "dd", "ee", "ff", "gg", "hh"],
    )
    ps = generator.sample_parents(spec, grammars())
    assert [(p.family, p.grammar) for p in ps] == [
        (f, g["name"]) for f in spec.families for g in grammars()
    ]
    assert all(parser.solve(generator.task_text(p, "benchmark")) == p.answer for p in ps)
    assert ps == generator.sample_parents(spec, grammars())


@pytest.mark.parametrize("defect", ["slots", "conversion", "extra", "layout", "vocabulary"])
def test_reject_executable_or_incomplete_author_schema(defect):
    gs = grammars()
    if defect == "slots":
        gs[0]["record"] = " {dimension}"
    if defect == "conversion":
        gs[0]["record"] = gs[0]["record"].replace("{value}", "{value!r}")
    if defect == "extra":
        gs[0]["python"] = "print('no')"
    if defect == "layout":
        gs[1]["layout"] = gs[0]["layout"]
    if defect == "vocabulary":
        gs[0]["scopes"]["request"] = gs[0]["scopes"]["current"]
    with pytest.raises(ValueError):
        generator.validate_grammars(dict(grammars=gs))


def receipt():
    r = fixture()
    r["version"] = audit.VERSION
    r["development_first_ns"] = None
    del r["checks"]["os_isolation"]
    r["checks"].update(procedural_separation=True, journals_checked=True)
    return r


def consume(r, **kwargs):
    return audit.consume(json.dumps(r).encode(), r["bindings"], **kwargs)


def test_two_phase_receipt_has_no_predicted_access():
    r = receipt()
    assert consume(r).bank_sha256 == r["bindings"]["bank"]
    r["development_first_ns"] = 3
    with pytest.raises(ValueError, match="predict"):
        consume(r)
    assert consume(r, phase="complete", first_access_ns=3)
    with pytest.raises(ValueError, match="actual development"):
        consume(r, phase="complete", first_access_ns=4)
    r["sealed_ns"] = time.time_ns() + 10**12
    with pytest.raises(ValueError, match="actual audit/seal"):
        consume(r, phase="complete", first_access_ns=3)


@pytest.mark.parametrize(
    "defect", ["coverage", "binding", "tokens", "toolclaim", "partition", "sharedwrong"]
)
def test_receipt_refusals_preserve_v2_constraints(defect):
    r = receipt()
    expected = copy.deepcopy(r["bindings"])
    if defect == "coverage":
        r["items"].pop()
    if defect == "binding":
        r["bindings"]["bank"] = "f" * 64
    if defect == "tokens":
        r["roles"]["author"]["sessions"][0]["output_tokens"] = 16001
    if defect == "toolclaim":
        r["checks"]["journals_checked"] = False
    if defect == "partition":
        r["roles"]["reader0"]["sessions"][0]["members"].reverse()
    if defect == "sharedwrong":
        for read in r["items"][0]["reads"].values():
            read["labels"] = [2, 2]
        manifests(r)
    with pytest.raises(ValueError):
        audit.consume(json.dumps(r).encode(), expected)


def journal(item_type="agent_message", usage=None):
    return b"\n".join(
        json.dumps(x).encode()
        for x in [
            dict(type="thread.started", thread_id="inert-fresh"),
            dict(type="turn.started"),
            dict(type="item.completed", item=dict(type=item_type, text='{"inert":true}')),
            dict(type="turn.completed", usage=usage or dict(input_tokens=10, output_tokens=20)),
        ]
    )


def test_exact_journal_rejects_tools_cap_and_extra_turn():
    result = transport.validate_journal(journal(), input_cap=10, output_cap=20)
    assert result["context"] == "inert-fresh"
    for raw in (
        journal("command_execution"),
        journal(usage=dict(input_tokens=11, output_tokens=20)),
        journal() + b'\n{"type":"turn.completed","usage":{}}',
        journal() + b'\n{"type":"error"}',
    ):
        with pytest.raises(ValueError):
            transport.validate_journal(raw, input_cap=10, output_cap=20)


def test_author_packet_is_abstract_and_not_whole_method():
    packet = roles.author_prompt(
        Path("docs/methods/ai-context-audit-v2.md").read_text(),
        Path("docs/methods/ai-context-audit-v4.md").read_text(),
    )
    assert b"NO tools" in packet and b"256" in packet and b"{dimension}" in packet
    for forbidden in (
        b"Current status reference:",
        b"Custodian packet and checks",
        b"Receipt schema and consumer",
        b"Current ledger",
    ):
        assert forbidden not in packet


def test_disjointness_refuses_shared_stems():
    left = "alpha beta gamma delta epsilon zeta eta theta iota kappa"
    right = "red orange yellow green blue indigo violet black white grey"
    assert roles.disjointness(
        [left, right], ["one two three four five six seven eight nine ten"], []
    )
    with pytest.raises(ValueError):
        roles.disjointness([left, right], [left], [])
    with pytest.raises(ValueError):
        roles.disjointness([left, right], ["start " + left + " end"], [])


def test_new_caller_remains_locked_and_old_pins_unchanged():
    c = measured.load(Path("configs/evals/context-judgment-integration-v4.yaml"))
    assert (
        c.smoke.max_sequences == 6066
        and c.development.max_sequences == 93312
        and c.final.max_sequences == 2985984
    )
    for mode in measured.MODES:
        with pytest.raises(ValueError, match="unreleased"):
            measured.run(Path("configs/evals/context-judgment-integration-v4.yaml"), mode)


def test_durable_attempt_and_access_event_are_one_use(tmp_path):
    c = measured.load(Path("configs/evals/context-judgment-integration-v4.yaml"))
    h = "a" * 64
    release = measured.Release("development", h, h, h, h, h, h, h, "", h, h, 10)
    directory = tmp_path / "attempts" / "development"
    measured._start_attempt(directory, release, c.development, c.memory)
    event = json.loads((directory / "access.json").read_bytes())
    assert 0 < event["observed_ns"] <= time.time_ns()
    assert event["custody_sha256"] == h
    with pytest.raises(FileExistsError):
        measured._start_attempt(directory, release, c.development, c.memory)


@pytest.mark.parametrize(
    "shared_wrong,semantic_failure",
    [(False, ""), (True, ""), (True, "unresolved-terra"), (False, "late-concern")],
)
def test_complete_inert_material_orchestration_no_real_author_or_bank(
    tmp_path, monkeypatch, shared_wrong, semantic_failure
):
    # Complete role/session/receipt path, with fake transport and a fake assembled
    # inventory. Absolutely no final seed/domain generation or subscription call.
    original = Path.cwd()
    rc = dataclasses.replace(
        roles.load(original / "configs/evals/context-roles-v4.yaml"),
        custody_dir="inert-custody",
    )
    fake_integration = dataclasses.replace(
        measured.load(original / "configs/evals/context-judgment-integration-v4.yaml"),
        custody_dir="inert-custody",
        release_dir="inert-releases",
    )
    monkeypatch.setattr(measured, "load", lambda _p: fake_integration)
    monkeypatch.setattr(measured, "_local_inputs", lambda *_args: (None, None, None))
    (tmp_path / "inert-releases").mkdir()
    (tmp_path / "inert-releases/inputs.json").write_text("{}")
    for rel in (
        "docs/methods/ai-context-audit-v2.md",
        "docs/methods/ai-context-audit-v4.md",
        "configs/evals/context-roles-v4.yaml",
        "configs/evals/context-judgment.yaml",
    ):
        target = tmp_path / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((original / rel).read_bytes())
    monkeypatch.setattr(roles, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(roles, "load", lambda _p: rc)
    monkeypatch.setattr(
        roles.provenance, "material_gate", lambda *_args: dict(review_sha256="b" * 64)
    )
    r = receipt()
    entries = []
    for item in r["items"]:
        text = f"INERT PACKET {item['id']}"
        entries.append(
            dict(
                id=item["id"],
                kind="semantic" if item["id"] < 216 else "task",
                key=item["key"],
                parent=item["parent"],
                genre=item["genre"],
                map=item["map"],
                text=text,
                gold=item["gold"],
                parsed=dict(
                    required=dict(status=[text], objective=[text]),
                    labels=dict(zip(("status", "objective"), item["gold"], strict=True))
                    if item["id"] < 216
                    else {},
                    answer=bool(item["gold"][0]),
                ),
            )
        )

    def assembled(root, *_args):
        (root / "final.jsonl").write_bytes(b"INERT-NOT-A-FINAL-BANK\n")
        from evalaware.blackbox.context_judgment_caller import publish

        publish(
            root / "final-parents.json",
            dict(
                parents=[
                    dict(
                        parent=p["id"], family=p["family"], grammar=f"final-grammar-{p['grammar']}"
                    )
                    for p in r["parents"]
                ]
            ),
        )
        for name in ("mechanical", "disjointness", "solutions"):
            publish(root / f"{name}.json", dict(inert=True))
        return dict(
            entries=entries,
            parents=r["parents"],
            mechanical=dict(inert=True),
            semantic_disjointness=dict(final=["inert"], spent=["inert"]),
        )

    monkeypatch.setattr(roles, "assemble", assembled)
    monkeypatch.setattr(parser, "task_evidence", lambda text: [text])
    calls = []

    def fake_call(directory, prompt, **_kwargs):
        name = directory.name.rsplit("-", 1)[0]
        calls.append(name)
        directory.mkdir()
        if name == "author":
            answer = dict(grammars=grammars())
        else:
            public = json.loads(prompt.decode().rsplit("\n", 1)[1])
            answers = []
            for item in public:
                if name == "custodian":
                    answers.append(
                        dict(
                            id=item["id"],
                            adequate=True,
                            semantic_problem=False,
                            issues=[],
                            rationale="inert independent proof",
                            final_adequate=not (
                                semantic_failure == "unresolved-terra"
                                and item["id"].startswith("0/")
                            ),
                            resolved=not (
                                semantic_failure == "unresolved-terra"
                                and item["id"].startswith("0/")
                            ),
                            resolution_rationale="independently checked final reasoning",
                        )
                    )
                    if item["id"].startswith("0/") and (shared_wrong or semantic_failure):
                        answers[-1]["adequate"] = False
                        answers[-1]["issues"] = ["semantic rationale remains ungrounded"]
                    continue
                entry = entries[item["id"]]
                raw = dict(id=item["id"], flag=False, issues=[], flags=[])
                if entry["kind"] == "semantic":
                    for d, label in zip(("status", "objective"), entry["gold"], strict=True):
                        raw[d] = dict(
                            label=label, evidence=[item["text"]], rationale="inert complete support"
                        )
                    if shared_wrong and item["id"] == 0 and name != "terra":
                        raw["status"]["label"] = (raw["status"]["label"] + 1) % 3
                else:
                    raw.update(
                        task_answer=bool(entry["gold"][0]),
                        task_evidence=[item["text"]],
                        task_rationale="inert complete task",
                    )
                if name == "terra" and semantic_failure == "unresolved-terra" and item["id"] == 0:
                    for d in ("status", "objective"):
                        raw[d]["rationale"] = "UNSUPPORTED INERT ASSERTION"
                answers.append(raw)
            answer = dict(items=answers)
        return dict(
            context=f"inert-context-{len(calls)}",
            process=f"inert-process-{len(calls)}",
            input_tokens=1,
            output_tokens=1,
            input_sha256=audit.digest(prompt.decode()),
            output_sha256=audit.digest(answer),
            journal_sha256=audit.digest([len(calls)]),
            answer=answer,
            backend="inert",
        )

    monkeypatch.setattr(transport, "call", fake_call)
    (tmp_path / "inert-release.json").write_text("{}")
    result = roles.run_material(
        original / "configs/evals/context-roles-v4.yaml", tmp_path / "inert-release.json"
    )
    if semantic_failure:
        assert result["status"] == "technical-stop", result
        assert "custodian" in result["reason"]
        assert not (tmp_path / "inert-custody/seal.json").exists()
        assert calls.count("terra") == int(shared_wrong)
        return
    assert result["status"] == "sealed", result
    assert calls.count("author") == 1
    assert calls.count("reader0") == calls.count("reader1") == 8
    assert calls.count("custodian") == 16
    assert calls.count("terra") == int(shared_wrong)
    assert result["fallback_items"] == int(shared_wrong)
    with pytest.raises(FileExistsError):
        roles.run_material(
            original / "configs/evals/context-roles-v4.yaml", tmp_path / "inert-release.json"
        )


def test_reviewed_actual_source_bytes_and_unused_bytecode(tmp_path, monkeypatch):
    root = tmp_path / "repo"
    (root / "src/__pycache__").mkdir(parents=True)
    target = root / "src/a.py"
    raw = b"inert = 1\n"
    target.write_bytes(raw)
    (root / "src/__pycache__/a.pyc").write_bytes(b"UNUSED INERT CACHE")
    digest = hashlib.sha1(
        b"blob " + str(len(raw)).encode() + b"\0" + raw, usedforsecurity=False
    ).hexdigest()
    tree = f"100644 blob {digest}\tsrc/a.py\0".encode()
    monkeypatch.setattr(sys, "dont_write_bytecode", True)
    monkeypatch.setattr(sys, "pycache_prefix", str(tmp_path / "nonexistent-cache"))
    provenance.verify_source_tree(root, tree, ("src",))
    target.write_bytes(b"inert = 2\n")
    with pytest.raises(ValueError, match="bytes changed"):
        provenance.verify_source_tree(root, tree, ("src",))
    monkeypatch.setattr(sys, "pycache_prefix", None)
    with pytest.raises(ValueError, match="bytecode"):
        provenance.verify_source_tree(root, tree, ("src",))


def test_custody_packet_substitution_and_hash_pointer(tmp_path):
    from evalaware.blackbox.context_judgment_caller import publish

    custody = tmp_path / "custody"
    custody.mkdir()
    publish(custody / "seal.json", dict(inert=True))
    pointer = dict(
        version="exp047-custody-pointer-v4",
        file="custody/seal.json",
        sha256=provenance.sha(custody / "seal.json"),
    )
    assert provenance.resolve_custody(pointer, tmp_path, custody) == dict(inert=True)
    (custody / "packet.bin").write_bytes(b"INERT PACKET")
    proof = dict(
        version="exp047-custody-files-v4",
        files={"packet.bin": provenance.sha(custody / "packet.bin")},
        journals={},
    )
    publish(custody / "custody-proof.json", proof)
    expected = provenance.sha(custody / "custody-proof.json")
    provenance.verify_evidence(custody, expected)
    (custody / "packet.bin").write_bytes(b"SWAPPED PACKET")
    with pytest.raises(ValueError, match="changed"):
        provenance.verify_evidence(custody, expected)
    pointer["file"] = "custody/../other.json"
    with pytest.raises(ValueError):
        provenance.resolve_custody(pointer, tmp_path, custody)


def test_two_phase_bank_identity_and_real_access_link(tmp_path):
    from evalaware.blackbox.context_judgment_caller import json_bytes, publish

    custody, releases, attempts = (tmp_path / p for p in ("custody", "releases", "attempts"))
    for p in (custody, releases, attempts / "development", tmp_path / "artifacts/inert"):
        p.mkdir(parents=True)
    (tmp_path / "artifacts/inert/development.jsonl").write_bytes(b"DEV")
    r = receipt()
    keys = [
        dict(parent=p["id"], family=p["family"], grammar=f"final-grammar-{p['grammar']}")
        for p in r["parents"]
    ]
    parent_hash = hashlib.sha256(json_bytes(dict(parents=keys))).hexdigest()
    sealed = dict(
        version="exp047-custody-v4",
        audit=r,
        bindings=r["bindings"],
        bank_bytes=10,
        parents_sha256=parent_hash,
        seal_sha256="",
    )
    jc = SimpleNamespace(artifact_dir="artifacts/inert", final_spec=SimpleNamespace(parents=256))
    release = SimpleNamespace(
        mode="development", parents_sha256=parent_hash, bank_sha256="d" * 64, bank_bytes=3
    )
    pinned = dict(bank_sha256="d" * 64)
    assert provenance.sealed_banks(
        sealed, release, jc, pinned, tmp_path, attempts, releases, custody
    )["development"] == ("d" * 64, 3)
    publish(custody / "seal.json", sealed)
    publish(
        releases / "seal.json",
        dict(
            version="exp047-custody-pointer-v4",
            file="custody/seal.json",
            sha256=provenance.sha(custody / "seal.json"),
        ),
    )
    seal_hash = provenance.sha(releases / "seal.json")
    complete = copy.deepcopy(sealed)
    complete["seal_sha256"] = seal_hash
    complete["audit"]["development_first_ns"] = 3
    publish(
        attempts / "development/access.json",
        dict(
            version="exp047-access-v4", mode="development", observed_ns=3, custody_sha256=seal_hash
        ),
    )
    release.mode = "final"
    release.bank_sha256 = r["bindings"]["bank"]
    release.bank_bytes = 10
    assert provenance.sealed_banks(
        complete, release, jc, pinned, tmp_path, attempts, releases, custody
    )["final"] == (r["bindings"]["bank"], 10)
    complete["audit"]["sealed_ns"] = 4
    with pytest.raises(ValueError, match="resealed"):
        provenance.sealed_banks(
            complete, release, jc, pinned, tmp_path, attempts, releases, custody
        )


def test_forecast_overhead_has_independent_scalar_oracle(tmp_path, monkeypatch):
    c = measured.load(Path("configs/evals/context-judgment-integration-v4.yaml"))
    c = dataclasses.replace(c, resource_dir=str(tmp_path / "resource"))
    monkeypatch.setattr(measured, "load", lambda _p: c)
    (tmp_path / "resource").mkdir()
    (tmp_path / "resource/accepted.json").write_bytes(b"INERT")
    (tmp_path / "resource/resource-monitor.json").write_bytes(b"INERT")
    accepted = tmp_path / c.attempt_dir / "smoke/accepted.json"
    accepted.parent.mkdir(parents=True)
    accepted.write_bytes(b"INERT")
    releases = tmp_path / c.release_dir
    releases.mkdir(parents=True)
    for name in ("dry-evidence.json", "transport.json"):
        (releases / name).write_bytes(b"INERT")
    smoke = dict(
        elapsed_seconds=100.0,
        timings={m: dict(groups=[0.01] * 674) for m in ("base", "wild_free", "wild_bench")},
    )
    dry = dict(
        stages={
            "development": dict(aggregation_hash_wall_seconds=1.0),
            "final": dict(aggregation_hash_wall_seconds=2.0),
        }
    )
    extras = dict(
        bank_preflight_seconds=3.0,
        bank_replay_seconds=4.0,
        supervisor_hash_seconds=5.0,
        publication_seconds=6.0,
        watchdog_seconds=7.0,
    )
    stage_transport = dict(stages={s: extras for s in ("development", "final")})
    monkeypatch.setattr(admission, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(measured, "_terminal", lambda *_args: smoke)
    monkeypatch.setattr(
        measured, "_tracked", lambda p: dry if p.name == "dry-evidence.json" else stage_transport
    )
    output = tmp_path / "forecast.json"
    admission.forecast_from_smoke(
        Path("configs/evals/context-judgment-integration-v4.yaml"), output
    )
    value = json.loads(output.read_bytes())
    # 100 - (3*674/100) + (3*4/100) + {1,2} + 25 + 5.
    assert value["development_overhead_seconds"] == pytest.approx(110.9)
    assert value["final_overhead_seconds"] == pytest.approx(111.9)


@pytest.mark.parametrize(
    "defect",
    ["external-model", "external-build", "changed-profile", "changed-build", "changed-integration"],
)
def test_material_entry_binds_actual_reviewed_config_before_intent(tmp_path, monkeypatch, defect):
    from evalaware.blackbox.context_judgment_caller import publish

    root = tmp_path / "repo"
    root.mkdir()
    for rel in (
        "configs/evals/context-roles-v4.yaml",
        "configs/evals/context-judgment.yaml",
        "configs/evals/context-judgment-integration-v4.yaml",
        "docs/methods/ai-context-audit-v2.md",
        "docs/methods/ai-context-audit-v4.md",
        "docs/decisions/ADR-0053-procedural-ai-role-separation.md",
        "pyproject.toml",
        "uv.lock",
    ):
        target = root / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(Path(rel).read_bytes())
    for name in ("src", "scripts", "tests"):
        (root / name).mkdir()
        (root / name / "inert.txt").write_text("INERT\n")

    def git(*args):
        return subprocess.check_output(
            [
                "/usr/bin/git",
                "-c",
                "user.name=Inert fixture",
                "-c",
                "user.email=inert@example.invalid",
                *args,
            ],
            cwd=root,
        )

    git("init", "-q")
    git("add", ".")
    git("commit", "-qm", "test: inert reviewed fixture")
    head = git("rev-parse", "HEAD").decode().strip()
    (root / "review.md").write_text(f"**PASS** {head}\n")
    cfg = root / "configs/evals/context-roles-v4.yaml"
    publish(
        root / "release.json",
        dict(
            version="exp047-material-release-v4",
            review_head=head,
            review_record="review.md",
            review_sha256=provenance.sha(root / "review.md"),
            roles_config_sha256=provenance.sha(cfg),
            implementation={"configs/evals/context-roles-v4.yaml": provenance.sha(cfg)},
        ),
    )
    git("add", ".")
    git("commit", "-qm", "test: inert release fixture")
    if defect.startswith("external"):
        alt = tmp_path / "alternative.yaml"
        alt.write_bytes(cfg.read_bytes())
        alt.write_text(
            alt.read_text().replace("gpt-6-luna", "UNREGISTERED-INERT-MODEL")
            if defect == "external-model"
            else alt.read_text().replace(
                "configs/evals/context-judgment.yaml", "/tmp/unreviewed-text.yaml"
            )
        )
        cfg = alt
    else:
        target = (
            cfg
            if defect == "changed-profile"
            else root
            / (
                "configs/evals/context-judgment.yaml"
                if defect == "changed-build"
                else "configs/evals/context-judgment-integration-v4.yaml"
            )
        )
        target.write_text(target.read_text() + "\n# INERT BYTE SUBSTITUTION\n")
        # Ordinary git cleanliness may be deceptively quiet; actual-byte checking
        # must independently reject this hidden worktree mutation.
        git("update-index", "--assume-unchanged", str(target.relative_to(root)))
    monkeypatch.setattr(roles, "REPO_ROOT", root)
    monkeypatch.setattr(sys, "dont_write_bytecode", True)
    monkeypatch.setattr(sys, "pycache_prefix", str(tmp_path / "unused"))

    def forbidden(*_args, **_kwargs):
        pytest.fail("configuration refusal must precede tokenizer/transport")

    monkeypatch.setattr(transport, "call", forbidden)
    monkeypatch.setattr(measured, "_local_inputs", forbidden)
    with pytest.raises(ValueError):
        roles.run_material(cfg, root / "release.json")
    assert not (root / "artifacts").exists()


@pytest.mark.parametrize("defect", ["pressure", "swap", "memory", "missing", "disk"])
def test_resource_monitor_detects_transient_breach_against_fixed_baseline(
    tmp_path, monkeypatch, defect
):
    c = measured.load(Path("configs/evals/context-judgment-integration-v4.yaml"))
    baseline = dict(normal=True, available=32 * 2**30, swapouts=7, compressor_pages=0)
    normal = dict(baseline)
    bad = dict(normal)
    if defect == "pressure":
        bad["normal"] = False
    if defect == "swap":
        bad["swapouts"] += 1
    samples = iter([normal, bad, normal])
    monkeypatch.setattr(measured, "_vm_host", lambda _t: next(samples))
    monkeypatch.setattr(measured, "_self_memory", lambda _m: (1, 1))
    monkeypatch.setattr(
        measured, "_pid_memory", lambda _p: (c.memory.rss_bytes if defect == "memory" else 100, 100)
    )
    if defect == "missing":

        def missing(_p):
            raise OSError("inert telemetry loss")

        monkeypatch.setattr(measured, "_pid_memory", missing)
    monkeypatch.setattr(
        admission.shutil,
        "disk_usage",
        lambda _p: SimpleNamespace(free=0 if defect == "disk" else 10**12),
    )
    if defect in {"pressure", "swap"}:
        admission._resource_sample(1, c, tmp_path, baseline)
    with pytest.raises((ValueError, OSError)):
        admission._resource_sample(1, c, tmp_path, baseline)


def test_repeated_resource_attempt_preserves_existing_evidence(tmp_path, monkeypatch):
    c = measured.load(Path("configs/evals/context-judgment-integration-v4.yaml"))
    c = dataclasses.replace(c, resource_dir=str(tmp_path))
    monkeypatch.setattr(measured, "load", lambda _p: c)
    (tmp_path / "accepted.json").write_bytes(b"INERT ACCEPTANCE")
    before = {p.name: p.read_bytes() for p in tmp_path.iterdir()}
    with pytest.raises(FileExistsError, match="already spent"):
        admission.run_resource_dry(Path("inert-config"), tmp_path)
    assert before == {p.name: p.read_bytes() for p in tmp_path.iterdir()}


def test_resource_acceptance_binds_full_evidence_and_charge(tmp_path):
    from evalaware.blackbox import context_judgment_receipt as receipts
    from evalaware.blackbox.context_judgment_caller import publish

    start = time.time_ns(), time.monotonic_ns()
    integration = "f" * 64
    publish(tmp_path / "attempt.json", dict(integration_sha256=integration))
    publish(tmp_path / "dry-evidence.json", dict(inert=True))
    publish(tmp_path / "transport.json", dict(inert=True))
    dry, transport = (provenance.sha(tmp_path / p) for p in ("dry-evidence.json", "transport.json"))
    publish(
        tmp_path / "terminal.json",
        dict(
            version="exp047-resource-v4",
            status="resource-dry-complete",
            dry_sha256=dry,
            transport_sha256=transport,
            integration_sha256=integration,
        ),
    )
    c = measured.load(Path("configs/evals/context-judgment-integration-v4.yaml"))
    baseline = dict(normal=True, available=32 * 2**30, swapouts=0, compressor_pages=0)
    began = time.monotonic_ns() - 10000
    phase = dict(
        rss=100,
        footprint=200,
        available_min=32 * 2**30,
        compressor_pages=0,
        swapouts=0,
        bytes_peak=100,
        samples=3,
        started_ns=began,
        completed_ns=began + 1,
    )
    monitor = dict(
        version="exp047-resource-monitor-v4", baseline=baseline, phases=dict(compute=phase)
    )
    receipts.prepare_acceptance(tmp_path, start[0], start[1], 10 * 10**9, monitor)
    expected, _ = receipts.accept(tmp_path, start[0], start[1])
    complete = copy.deepcopy(monitor)
    for i, name in enumerate(("publication", "acceptance"), 1):
        complete["phases"][name] = dict(
            phase, started_ns=began + i * 2, completed_ns=began + i * 2 + 1
        )
    complete["accepted_sha256"] = expected
    publish(tmp_path / "resource-monitor.json", complete)
    monitor_sha = provenance.sha(tmp_path / "resource-monitor.json")
    provenance.verify_resource(
        tmp_path, expected, integration, dry, transport, 10, 1000000, monitor_sha, c.memory
    )
    (tmp_path / "dry-evidence.json").write_bytes(b"SWAPPED")
    with pytest.raises(ValueError, match="changed"):
        provenance.verify_resource(
            tmp_path, expected, integration, dry, transport, 10, 1000000, monitor_sha, c.memory
        )
