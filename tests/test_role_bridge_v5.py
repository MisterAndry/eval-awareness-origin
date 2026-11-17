"""Inert v5 context/allocation bridge checks, never final domains or model calls."""

from __future__ import annotations

import ast
import copy
import dataclasses
import json
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

from evalaware.blackbox import context_judgment_ai_audit_v5 as audit
from evalaware.blackbox import context_judgment_measured_v5 as measured
from evalaware.blackbox import context_procedural_v5 as provenance
from evalaware.blackbox import context_roles_v5 as roles
from evalaware.blackbox import context_transport_v5 as transport
from evalaware.blackbox import role_launch_v1 as v1
from evalaware.blackbox import role_launch_v2 as launch
from evalaware.data import context_final_parser_v4 as parser
from tests.test_context_judgment_ai_audit import fixture
from tests.test_context_procedural_v4 import grammars
from tests.test_role_launch_v1 import fixture_preview

ROOT = Path(__file__).resolve().parents[1]
PROFILE = ROOT / "configs/evals/ai-role-launch-v2.yaml"


def test_retained_actual_auth_ready_previews_match_available_client_boundaries():
    """Local metadata integration only; CI without retained external files skips."""
    path = (
        ROOT
        / "experiments/EXP-047-s3-context-judgment-design/results"
        / "role-launch-auth-ready-v2-2026-11-17-v2.json"
    )
    data = json.loads(path.read_bytes())
    if not all(Path(row["session"]).exists() for row in data["previews"]):
        pytest.skip("retained local client previews unavailable")
    assert data["inference_calls"] == 0
    assert {row["receipt"]["role"] for row in data["previews"]} == {
        "author",
        "reader",
        "custodian",
        "terra",
        "reviewer",
    }
    for row in data["previews"]:
        checked = launch.verify(
            Path(row["session"]), PROFILE, row["receipt_sha256"], before_call=True
        )
        assert checked["client_context_matches"] and checked["auth_ready"]


def receipt():
    r = fixture()
    r["version"] = audit.VERSION
    r["bindings"]["launch_profile"] = audit.digest("inert launch")
    r["development_first_ns"] = None
    del r["checks"]["os_isolation"]
    r["checks"].update(
        procedural_separation=True, journals_checked=True, client_contexts_checked=True
    )
    return r


def test_new_allocation_reaches_author_24000_and_refuses_overrun():
    p = launch.load_profile(PROFILE)
    rc = roles.load(ROOT / p.roles_config)
    assert (rc.author.input_tokens, rc.author.output_tokens) == (24000, 16000)
    assert rc.max_context_bytes == 82000000 and rc.max_audit_bytes == 40000000
    assert v1.digest(v1.abstract_packet(ROOT, p)) == p.author_packet_sha256
    r = receipt()
    r["roles"]["author"]["sessions"][0]["input_tokens"] = 24000
    assert audit.consume(v1.packed(r), r["bindings"]).bank_sha256 == r["bindings"]["bank"]
    r["roles"]["author"]["sessions"][0]["input_tokens"] = 24001
    with pytest.raises(ValueError, match="token budget"):
        audit.consume(v1.packed(r), r["bindings"])


@pytest.mark.parametrize("change", ["launch-binding", "client-check", "reader-cap", "old-version"])
def test_new_receipt_cannot_waive_context_or_old_role_rules(change):
    r = receipt()
    expected = copy.deepcopy(r["bindings"])
    if change == "launch-binding":
        r["bindings"]["launch_profile"] = audit.digest("substitution")
    elif change == "client-check":
        r["checks"]["client_contexts_checked"] = False
    elif change == "reader-cap":
        r["roles"]["reader0"]["sessions"][0]["input_tokens"] = 48001
    else:
        r["version"] = "context-ai-audit-v4"
    with pytest.raises(ValueError):
        audit.consume(v1.packed(r), expected)


def test_numeric_training_and_resource_core_is_identical_derivation():
    modules = {
        "context_judgment_measured": [
            "_work",
            "_forecast_limits",
            "_watch",
            "smoke_lengths",
            "_local_inputs",
            "_prepare_terminal",
            "_host_ok",
        ],
        "context_admission": [
            "_resource_watch",
            "_resource_sample",
            "_resource_disk",
            "forecast_from_smoke",
        ],
        "context_outer": ["_bounded_job"],
        "context_roles": ["assemble", "_reader_packet", "_evidence"],
    }
    names = [
        "context_roles",
        "context_procedural",
        "context_judgment_ai_audit",
        "context_judgment_measured",
        "context_admission",
        "context_outer",
        "context_transport",
    ]
    for module, functions in modules.items():
        old = (ROOT / "src/evalaware/blackbox" / f"{module}_v4.py").read_text()
        for name in names:
            old = old.replace(name + "_v4", name + "_v5")
        old = old.replace("-v4", "-v5").replace(" v4", " v5")
        new = (ROOT / "src/evalaware/blackbox" / f"{module}_v5.py").read_text()
        left = {n.name: n for n in ast.parse(old).body if isinstance(n, ast.FunctionDef)}
        right = {n.name: n for n in ast.parse(new).body if isinstance(n, ast.FunctionDef)}
        for function in functions:
            assert ast.dump(left[function]) == ast.dump(right[function]), (module, function)
    import yaml

    before = yaml.safe_load(
        (ROOT / "configs/evals/context-judgment-integration-v4.yaml").read_text()
    )
    after = yaml.safe_load(
        (ROOT / "configs/evals/context-judgment-integration-v5.yaml").read_text()
    )
    for key in ("memory", "smoke", "development", "final", "dry", "build_contract_sha256"):
        assert before[key] == after[key]


def inert_context(tmp_path, monkeypatch):
    p = launch.load_profile(PROFILE)
    executable = tmp_path / "cli"
    executable.write_bytes(b"inert executable never run")
    catalog = tmp_path / "catalog-source.json"
    model = roles.load(ROOT / p.roles_config).author.model
    catalog.write_bytes(
        v1.packed(
            dict(
                models=[
                    dict(
                        slug=model,
                        model_messages=dict(instructions_template="inert generic policy"),
                    )
                ]
            )
        )
    )
    credentials = tmp_path / "private-auth.json"
    credentials.write_bytes(
        v1.packed(dict(auth_mode="chatgpt", tokens=dict(access_token="INERT-PRIVATE-CREDENTIAL")))
    )
    session = tmp_path / "material/contexts/author-0"
    packet = v1.abstract_packet(ROOT, p)
    preview = fixture_preview(p, packet, str(session / "cwd"))
    pin = v1.inspect_preview(
        v1.packed(preview), packet, working_directory=session / "cwd", profile=p
    )["normalized_context_sha256"]
    p = dataclasses.replace(
        p,
        scratch_root=str(tmp_path),
        credential_source=str(credentials),
        cli_sha256=v1.digest(executable.read_bytes()),
        catalog_sha256=v1.digest(catalog.read_bytes()),
        expected_context_sha256={"author": pin},
    )
    monkeypatch.setattr(launch, "load_profile", lambda _: p)

    def local_only(argv, **kw):
        if argv[1:3] == ["login", "status"]:
            return SimpleNamespace(returncode=0, stdout=b"Logged in using ChatGPT", stderr=b"")
        assert argv[1:3] == ["debug", "prompt-input"]
        kw["stdout"].write(v1.packed(preview))
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr(launch.subprocess, "run", local_only)
    r = launch.capture(
        root=ROOT,
        profile_path=PROFILE,
        executable=executable,
        catalog=catalog,
        session=session,
        role="author",
        packet=packet,
    )
    pin = v1.digest((session / "evidence/receipt.json").read_bytes())
    return session, pin, r


@pytest.mark.parametrize("mutation", [None, "history", "packet", "tools", "auth-mode"])
def test_auth_ready_evidence_is_private_and_checked_before_call(tmp_path, monkeypatch, mutation):
    session, pin, r = inert_context(tmp_path, monkeypatch)
    assert b"INERT-PRIVATE-CREDENTIAL" not in v1.packed(r)
    assert "auth.json" not in (session / "evidence/client-startup.json").read_text()
    if mutation is None:
        assert launch.verify(session, PROFILE, pin, before_call=True)["auth_ready"]
        return
    if mutation == "history":
        (session / "client/history.json").write_bytes(b"inert prior history")
    elif mutation == "auth-mode":
        (session / "client/auth.json").write_bytes(
            v1.packed(dict(auth_mode="apikey", OPENAI_API_KEY="INERT-API"))
        )
    else:
        target = "packet.bin" if mutation == "packet" else "tools.json"
        (session / "evidence" / target).write_bytes(b"substituted")
    with pytest.raises(ValueError):
        launch.verify(session, PROFILE, pin, before_call=True)


def test_exact_transport_exec_uses_captured_packet_and_stops_reuse(tmp_path, monkeypatch):
    session, pin, _ = inert_context(tmp_path, monkeypatch)
    events = [
        dict(type="thread.started", thread_id="inert-context"),
        dict(type="turn.started"),
        dict(type="item.completed", item=dict(type="agent_message", text="{}")),
        dict(type="turn.completed", usage=dict(input_tokens=24000, output_tokens=1)),
    ]
    launches = []

    class InertProcess:
        pid = 123
        returncode = 0

        def poll(self):
            return 0

    def fake_popen(argv, **kw):
        assert "--ephemeral" in argv and argv[1] == "exec"
        assert "OPENAI_API_KEY" not in kw["env"] and "HTTPS_PROXY" not in kw["env"]
        assert kw["env"]["PYTHONDONTWRITEBYTECODE"] == "1"
        assert kw["env"]["PYTHONPYCACHEPREFIX"] == str(session / "unused-bytecode")
        assert not (session / "unused-bytecode").exists()
        assert kw["stdin"].read() == v1.abstract_packet(ROOT, launch.load_profile(PROFILE))
        kw["stdout"].write(b"\n".join(v1.packed(e) for e in events))
        launches.append(argv)
        return InertProcess()

    monkeypatch.setattr(transport.subprocess, "Popen", fake_popen)
    directory = tmp_path / "output"
    r = transport.execute(
        directory,
        session,
        PROFILE,
        context_pin=pin,
        input_cap=24000,
        output_cap=16000,
        deadline=time.monotonic() + 10,
        max_bytes=40000000,
    )
    assert r["input_tokens"] == 24000 and r["answer"] == {}
    with pytest.raises(FileExistsError):
        transport.execute(
            directory,
            session,
            PROFILE,
            context_pin=pin,
            input_cap=24000,
            output_cap=16000,
            deadline=time.monotonic() + 10,
            max_bytes=40000000,
        )
    assert len(launches) == 1


@pytest.mark.parametrize(
    "defect", [None, "missing-pointer", "wrong-context", "late-capture", "packet"]
)
def test_material_context_replay_binds_actual_journal_and_pre_call_order(
    tmp_path, monkeypatch, defect
):
    session, pin, _ = inert_context(tmp_path, monkeypatch)
    custody = tmp_path / "custody"
    custody.mkdir()
    directory = custody / "author-0"
    events = [
        dict(type="thread.started", thread_id="inert-real-journal"),
        dict(type="turn.started"),
        dict(type="item.completed", item=dict(type="agent_message", text="{}")),
        dict(type="turn.completed", usage=dict(input_tokens=24000, output_tokens=1)),
    ]

    class InertProcess:
        pid, returncode = 456, 0

        def poll(self):
            return 0

    def fake_popen(_argv, **kw):
        kw["stdout"].write(b"\n".join(v1.packed(e) for e in events))
        return InertProcess()

    monkeypatch.setattr(transport.subprocess, "Popen", fake_popen)
    transport.execute(
        directory,
        session,
        PROFILE,
        context_pin=pin,
        input_cap=24000,
        output_cap=16000,
        deadline=time.monotonic() + 10,
        max_bytes=40000000,
    )
    if defect is None:
        transport.verify_contexts(custody, PROFILE)
        return
    path = directory / "context.json"
    if defect == "missing-pointer":
        path.unlink()
    elif defect == "wrong-context":
        process = json.loads((directory / "process.json").read_bytes())
        process["context"] = "substituted"
        (directory / "process.json").write_bytes(v1.packed(process))
    else:
        pointer = json.loads(path.read_bytes())
        if defect == "late-capture":
            pointer["captured_before_call_ns"] = time.time_ns() + 10**9
        else:
            pointer["packet_sha256"] = "d" * 64
        path.write_bytes(v1.packed(pointer))
    with pytest.raises(ValueError):
        transport.verify_contexts(custody, PROFILE)


def test_reviewer_cannot_accept_undeclared_commands_or_excess_total_usage():
    events = [
        dict(type="thread.started", thread_id="inert-reviewer"),
        dict(type="turn.started"),
        dict(type="item.completed", item=dict(type="command_execution", command="READ-ONLY-CHECK")),
        dict(type="item.completed", item=dict(type="agent_message", text='{"verdict":"PASS"}')),
        dict(type="turn.completed", usage=dict(input_tokens=64000, output_tokens=1)),
    ]

    def raw():
        return b"\n".join(v1.packed(e) for e in events)

    assert transport.reviewer_journal(
        raw(), input_cap=64000, output_cap=16000, allowed_commands=["READ-ONLY-CHECK"]
    )
    with pytest.raises(ValueError, match="outside"):
        transport.reviewer_journal(raw(), input_cap=64000, output_cap=16000, allowed_commands=[])
    events[-1]["usage"]["input_tokens"] = 64001
    with pytest.raises(ValueError, match="usage cap"):
        transport.reviewer_journal(
            raw(), input_cap=64000, output_cap=16000, allowed_commands=["READ-ONLY-CHECK"]
        )


def test_result_review_can_have_progress_but_never_accepts_error_events():
    events = [
        dict(type="thread.started", thread_id="result-inert"),
        dict(type="turn.started"),
        dict(type="item.completed", item=dict(type="agent_message", text="Review progress")),
        dict(type="item.completed", item=dict(type="agent_message", text='{"verdict":"PASS"}')),
        dict(type="turn.completed", usage=dict(input_tokens=1, output_tokens=1)),
    ]
    raw = b"\n".join(v1.packed(e) for e in events)
    assert (
        json.loads(
            transport.reviewer_journal(
                raw, input_cap=128000, output_cap=16000, allowed_commands=[]
            )["response"]
        )["verdict"]
        == "PASS"
    )
    events.insert(
        1, dict(type="item.completed", item=dict(type="error", message="startup failure"))
    )
    with pytest.raises(ValueError):
        transport.reviewer_journal(
            b"\n".join(v1.packed(e) for e in events),
            input_cap=128000,
            output_cap=16000,
            allowed_commands=[],
        )


def test_result_only_profile_cannot_launch_blind_material_roles():
    p = dataclasses.replace(
        launch.load_profile(PROFILE), id="ai-review-result-v1", status="result-only"
    )
    for role in ("author", "reader", "custodian", "terra"):
        with pytest.raises(ValueError, match="cannot launch material"):
            launch.policy(p, role)


@pytest.mark.parametrize("defect", [None, "wrong-target", "wrong-name", "wrong-parent"])
def test_only_stock_aliases_to_pinned_runtime_are_not_counted_as_copied_context(tmp_path, defect):
    session = tmp_path / "material/contexts/author-0"
    evidence = session / "evidence"
    evidence.mkdir(parents=True)
    executable = tmp_path / "installed-cli"
    executable.write_bytes(b"R" * (1000001 if defect is None else 32))
    (evidence / "launch.json").write_bytes(v1.packed(dict(exec_argv=[str(executable), "exec"])))
    parent = session / "client/tmp/arg0-macos/codex-arg0-INERT"
    if defect == "wrong-parent":
        parent = session / "foreign"
    parent.mkdir(parents=True)
    target = executable
    if defect == "wrong-target":
        target = tmp_path / "foreign-cli"
        target.write_bytes(b"FOREIGN")
    alias = parent / ("foreign" if defect == "wrong-name" else "apply_patch")
    alias.symlink_to(target)
    if defect:
        with pytest.raises(ValueError, match="symlink"):
            launch.size(session)
    else:
        second = parent / "applypatch"
        second.symlink_to(executable)
        expected = (
            (evidence / "launch.json").stat().st_size
            + alias.lstat().st_size
            + second.lstat().st_size
        )
        assert launch.size(session) == expected < 2000000
        assert transport.context_total(tmp_path / "material") == expected


def test_material_gate_rejects_alternate_role_path_before_any_call(tmp_path, monkeypatch):
    head = "a" * 40
    for rel in (
        "docs/decisions/ADR-0053-procedural-ai-role-separation.md",
        "docs/decisions/ADR-0054-clean-role-context-and-material-allocation.md",
        "docs/methods/ai-context-audit-v2.md",
        "docs/methods/ai-context-audit-v4.md",
        "docs/methods/ai-context-audit-v5.md",
        "docs/methods/ai-role-launch-v1.md",
    ):
        target = tmp_path / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((ROOT / rel).read_bytes())
    review = tmp_path / "review.md"
    review.write_text("**PASS** " + head)
    release = tmp_path / "release.json"
    release.write_bytes(
        v1.packed(
            dict(
                version="exp047-material-release-v5",
                review_head=head,
                review_record="review.md",
                review_sha256=provenance.sha(review),
                roles_config_sha256="b" * 64,
                implementation={"inert": "c" * 64},
            )
        )
    )

    def git(argv, **_):
        if argv[1] == "status":
            return b""
        assert argv[1] == "show"
        rel = argv[2].split(":", 1)[1]
        return (tmp_path / rel).read_bytes()

    monkeypatch.setattr(provenance.subprocess, "check_output", git)
    monkeypatch.setattr(provenance.subprocess, "run", lambda *a, **k: None)
    with pytest.raises(ValueError, match="role configuration"):
        provenance.material_gate(tmp_path, release, tmp_path / "alternate.yaml")


@pytest.mark.parametrize(
    "shared_wrong,semantic_failure,sol",
    [
        (False, "", False),
        (True, "", False),
        (True, "unresolved-terra", False),
        (False, "late-concern", False),
        pytest.param(False, "", True, id="sol-author"),
    ],
)
def test_complete_v5_inert_material_allocation_and_receipt(
    tmp_path, monkeypatch, shared_wrong, semantic_failure, sol
):
    # Complete role/session/receipt path, with fake transport and a fake assembled
    # inventory. Absolutely no final seed/domain generation or subscription call.
    original = Path.cwd()
    role_config = launch.SOL_ROLES_PATH if sol else "configs/evals/context-roles-v5.yaml"
    rc = dataclasses.replace(
        roles.load(original / role_config),
        custody_dir="inert-custody",
        scratch_dir=str(tmp_path / "neutral-material"),
    )
    fake_integration = dataclasses.replace(
        measured.load(original / rc.integration_config),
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
        role_config,
        "configs/evals/context-judgment.yaml",
        "docs/methods/ai-context-audit-v5.md",
        rc.launch_profile,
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

    def fake_call(directory, prompt, **kwargs):
        name = directory.name.rsplit("-", 1)[0]
        calls.append(name)
        directory.mkdir()
        if name == "author":
            assert (kwargs["model"], kwargs["effort"]) == (rc.author.model, rc.author.effort)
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
            input_tokens=24000 if name == "author" else 1,
            output_tokens=1,
            input_sha256=audit.digest(prompt.decode()),
            output_sha256=audit.digest(answer),
            journal_sha256=audit.digest([len(calls)]),
            answer=answer,
            backend="inert",
        )

    monkeypatch.setattr(transport, "call", fake_call)
    monkeypatch.setattr(transport, "verify_contexts", lambda *_: None)
    (tmp_path / "inert-release.json").write_text("{}")
    result = roles.run_material(original / role_config, tmp_path / "inert-release.json")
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
        roles.run_material(original / role_config, tmp_path / "inert-release.json")
