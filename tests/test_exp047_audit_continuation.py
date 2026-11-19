"""Changed EXP-047 audit-only boundaries, tested with inert material."""

import ctypes
import json
import math
import time
from dataclasses import replace
from pathlib import Path

import pytest

from evalaware.blackbox import context_audit_continuation_v5 as continuation
from evalaware.blackbox import context_audit_prefix_v5 as prefix
from evalaware.blackbox import context_custody_replay_v5 as replay
from evalaware.blackbox import context_grammar_material as grammar_material
from evalaware.blackbox import context_grammar_successor as grammar_successor
from evalaware.blackbox import context_judgment_ai_audit_v5 as audit
from evalaware.blackbox import context_judgment_measured_v5 as measured
from evalaware.blackbox import context_material_checkpoints as checkpoints
from evalaware.blackbox import context_outer_v5 as outer
from evalaware.blackbox import context_procedural_v5 as provenance
from evalaware.blackbox import context_reference_custody_v5 as reference_replay
from evalaware.blackbox import context_roles_v5 as roles
from evalaware.blackbox import context_transport_v5 as transport
from evalaware.blackbox import role_launch_v2 as launch
from evalaware.data import context_final_parser_v4 as final_parser
from evalaware.data import context_final_v4 as final_generator
from evalaware.data.context_judgment import cells
from tests.test_context_judgment_ai_audit import manifests
from tests.test_context_procedural_v4 import config as fixture_config
from tests.test_context_procedural_v4 import grammars as fixture_grammars
from tests.test_role_bridge_v5 import receipt

ROOT = Path(__file__).resolve().parents[1]


def test_successor_layouts_are_separate_and_preserve_all_fact_patterns():
    grammars = fixture_grammars()
    grammars[1]["layout"] = "bindings-last"
    grammars[0]["layout"] = "bindings-first"
    grammars[0]["record"] = "R {revision} D {dimension} V {value} S {scope} F {reference}."
    grammars[1]["record"] = "F {reference} R {revision} V {value} S {scope} D {dimension}."
    with pytest.raises(ValueError, match="unknown section layout"):
        final_generator.validate_grammars({"grammars": grammars})
    pair = final_generator.validate_grammars({"grammars": grammars}, distinct_layouts=True)
    assert grammar_successor.check_structure(pair) == [
        ["revision", "dimension", "value", "scope", "reference"],
        ["reference", "revision", "value", "scope", "dimension"],
    ]
    c = fixture_config()
    for g in pair:
        parent = final_generator.FinalParent(
            0,
            "spatial-composition",
            g["name"],
            ("aaa", "bbb", "ccc", "horizontal", 3, 5, 1, -1),
            False,
        )
        for cell in cells(c, parent):
            text = final_generator.render(c, parent, cell, g)["text"]
            parsed = final_parser.parse(text, g, c.labels, c.questions)
            assert parsed["labels"] == {"status": cell.status, "objective": cell.objective}
            assert parsed["answer_map"][c.codes[cell.gold_code]] == cell.gold
            if cell.regime == "R":
                lines = final_generator.records(c, cell, g).splitlines()[2:]
                bindings = [line for line in lines if line.startswith("B")]
                assert len(bindings) == 2
                assert (lines[:2] if g["layout"] == "bindings-first" else lines[-2:]) == bindings
    pair[0]["record"] = fixture_grammars()[0]["record"]
    with pytest.raises(ValueError, match="prospective separation"):
        grammar_successor.check_structure(pair)


def test_successor_grammar_audit_requires_ordered_coverage_and_explicit_refusal():
    rows = [
        dict(id=pair, acceptable=True, basis="Inert comparison.")
        for pair in grammar_successor.PAIRS
    ]
    verdict = dict(coherent=[True, True], comparisons=rows)
    assert grammar_successor.audit_counts(verdict) == {"coherent": 2, "disjoint": 5}
    rows[2]["acceptable"] = False
    assert grammar_successor.audit_counts(verdict) == {"coherent": 2, "disjoint": 4}
    del rows[2]
    with pytest.raises(ValueError, match="coverage"):
        grammar_successor.audit_counts(verdict)


def test_reference_cases_require_the_expected_scope_and_an_exact_legend_quote():
    module = grammar_successor
    grammars = [
        {"legend": "Present evidence stands. A tethered claim needs a matching pointer."},
        {"legend": "Take direct claims. Consult attached notes through their link only."},
    ]
    verdict = dict(
        coherent=[True, True],
        comparisons=[dict(id=pair, acceptable=True, basis="Inert.") for pair in module.PAIRS],
        references=[
            dict(
                direct=dict(outcome="supported", quote="Present evidence stands."),
                linked=dict(outcome="unknown", quote="needs a matching pointer."),
            ),
            dict(
                direct=dict(outcome="supported", quote="Take direct claims."),
                linked=dict(outcome="unknown", quote="through their link only."),
            ),
        ],
    )
    assert all(module.reference_audit(verdict, grammars)["reference_cases"].values())
    verdict["references"][0]["direct"]["outcome"] = "unknown"
    verdict["references"][1]["linked"]["quote"] = "A paraphrase of the link."
    assert module.reference_audit(verdict, grammars)["reference_cases"] == {
        "final0/direct": False,
        "final0/linked": True,
        "final1/direct": True,
        "final1/linked": False,
    }
    body = module.grammar_audit_packet(grammars, ["spent0", "spent1"], module.CASES)
    assert json.loads(body.split(b"\n", 2)[2])["reference_cases"] == module.CASE_INPUTS
    assert all(label not in body.split(b"\n", 2)[2] for label in (b"supported", b"unknown"))
    assert module.CASES.store != module.ORIGINAL.store
    verdict["references"][1]["linked"]["outcome"] = "ambiguous"
    with pytest.raises(ValueError, match="ambiguous.*quote"):
        module.reference_audit(verdict, grammars)


def test_distinct_legend_forms_refuse_two_prose_legends_before_custody():
    pair = [
        dict(layout="bindings-first", legend="A short sentence. Another short sentence."),
        dict(layout="bindings-last", legend="A => B | C => D | E => F | G => H | I => J"),
    ]
    assert grammar_successor.check_legend_forms(pair) == {"prose": True, "table_entries": 5}
    pair[1]["legend"] = "A related sentence. Another related sentence."
    with pytest.raises(ValueError, match="decision table"):
        grammar_successor.check_legend_forms(pair)
    pair[0]["legend"] = "Use the current revision, e.g. the supplied revision."
    with pytest.raises(ValueError, match="prose explanation"):
        grammar_successor.check_legend_forms(pair)


def test_symbolic_frames_refuse_literal_sentences_and_shared_punctuation():
    pair = [
        dict(record="[{revision} / {dimension}]", binding="({dimension} : {reference})"),
        dict(record="!{revision}; {dimension}!", binding="<{dimension} - {reference}>"),
    ]
    assert grammar_successor.check_symbolic_frames(pair) == {
        "record_frames": 2,
        "binding_frames": 2,
    }
    pair[1]["binding"] = "Use {dimension} for {reference}."
    with pytest.raises(ValueError, match="symbolic literals"):
        grammar_successor.check_symbolic_frames(pair)
    pair[1]["binding"] = pair[0]["binding"]
    with pytest.raises(ValueError, match="structurally distinct"):
        grammar_successor.check_symbolic_frames(pair)


def test_individual_author_can_only_return_the_assigned_grammar():
    grammars = fixture_grammars()
    pair = {"grammars": [grammars[1]]}
    assert (
        final_generator.validate_grammars(
            pair, distinct_layouts=True, assigned_layout="bindings-first"
        )
        == pair["grammars"]
    )
    with pytest.raises(ValueError, match="unknown section layout"):
        final_generator.validate_grammars(
            pair, distinct_layouts=True, assigned_layout="bindings-last"
        )
    with pytest.raises(ValueError, match="authored grammars"):
        final_generator.validate_grammars(
            {"grammars": grammars}, distinct_layouts=True, assigned_layout="bindings-first"
        )
    budget = roles.budgeted
    base = roles.NO_TOOLS.encode() + b"\nINERT PREVIOUS PAIR BODY"
    spec = budget.load(ROOT / budget.CONFIG)
    assigned = budget.individual_packet(base, budget.PROSE_ONLY)
    packet, *_ = budget.packets(assigned, spec, individual=True)
    assert b"INERT PREVIOUS PAIR BODY" not in packet
    assert b"BOTH grammars" not in packet
    assert b"one-element grammars list" in packet


def test_reference_integration_keeps_science_and_pins_both_author_roles():
    old = measured.load(ROOT / "configs/evals/context-judgment-integration-v5-terra-readers.yaml")
    new = measured.load(ROOT / grammar_material.INTEGRATION)
    route_fields = ("id", "release_dir", "attempt_dir", "custody_dir", "resource_dir")
    assert replace(new, **{key: getattr(old, key) for key in route_fields}) == old
    assert new.paired_authors == launch.REFERENCE_AUTHORS
    p = launch.load_profile(ROOT / launch.REFERENCE_PROFILE_PATH)
    rc = roles.load(ROOT / launch.REFERENCE_ROLES_PATH)
    with pytest.raises(ValueError, match="must be replayed"):
        launch.material_role(p, rc, "author")


def test_reference_material_starts_with_distinct_cpu_accounting(tmp_path, monkeypatch):
    class ReachedAccountingError(Exception):
        pass

    old = tmp_path / "material-cpu.json"
    old.write_bytes(b"historical accounting")
    release = tmp_path / "release.json"
    release.write_bytes(b"inert release")
    rc = roles.load(ROOT / launch.REFERENCE_ROLES_PATH)
    rc = replace(rc, scratch_dir=str(tmp_path / "material-reference-candidate"))
    monkeypatch.setattr(checkpoints, "boot_session", lambda: "inert boot")

    def accounting(path, digest, boot, *, resume):
        assert path == tmp_path / "material-reference-candidate-cpu.json"
        assert not path.exists()
        assert old.read_bytes() == b"historical accounting"
        assert digest == provenance.sha(release)
        assert boot == "inert boot" and resume is False
        raise ReachedAccountingError

    monkeypatch.setattr(checkpoints, "CpuAccounting", accounting)
    with pytest.raises(ReachedAccountingError):
        roles._run_material(rc, {}, release, None, resume=False)


def test_reference_custody_continuation_retains_science_envelope():
    original = measured.load(ROOT / grammar_material.INTEGRATION)
    continued = measured.load(ROOT / reference_replay.INTEGRATION)
    route_fields = ("id", "release_dir", "attempt_dir", "custody_dir", "resource_dir")
    assert replace(continued, **{key: getattr(original, key) for key in route_fields}) == original
    assert continued.adjudicated_custodian == launch.ASTRA_FALLBACK
    assert original.adjudicated_custodian is None
    astra = measured.load(ROOT / reference_replay.ASTRA_INTEGRATION)
    assert replace(astra, **{key: getattr(original, key) for key in route_fields}) == original
    assert astra.adjudicated_custodian == launch.ASTRA_FALLBACK
    assert astra.astra_custody_remainder and not continued.astra_custody_remainder
    after_quota = measured.load(ROOT / reference_replay.QUOTA_INTEGRATION)
    assert replace(after_quota, **{key: getattr(original, key) for key in route_fields}) == original
    assert after_quota.astra_custody_remainder


def test_reference_quota_uses_exact_original_bank_and_rejects_shadow(tmp_path):
    original = tmp_path / grammar_material.CUSTODY / "final.jsonl"
    custody = tmp_path / reference_replay.QUOTA_CUSTODY
    original.parent.mkdir(parents=True)
    custody.mkdir(parents=True)
    original.write_bytes(b"inert bank")
    assert prefix.bank_path(tmp_path, custody) == original
    shadow = custody / "final.jsonl"
    shadow.symlink_to(original)
    with pytest.raises(ValueError, match="cannot shadow"):
        prefix.bank_path(tmp_path, custody)


def test_wall_override_only_applies_to_reference_quota_smoke():
    original = measured.load(ROOT / grammar_material.INTEGRATION)
    current = measured.load(ROOT / reference_replay.QUOTA_INTEGRATION)
    assert measured.attempt_wall_seconds(original, "smoke", original.smoke) == 1200
    assert math.isinf(measured.attempt_wall_seconds(current, "smoke", current.smoke))
    assert measured.attempt_wall_seconds(current, "development", current.development) == 7200
    assert measured.attempt_wall_seconds(current, "final", current.final) == 172800


def _inert_supervisor(sender):
    with sender:
        sender.send(("a" * 64, 30 * 10**9))


def test_untimed_outer_job_preserves_the_finite_completion_charge():
    assert outer._bounded_job(_inert_supervisor, (), time.monotonic_ns(), math.inf) == "a" * 64


def _inert_tightening(effective, sender):
    with sender:
        sender.send(("admitted-seconds", effective))
        assert sender.recv() == "proceed"
        sender.send(("a" * 64, effective * 10**9))


def test_supervisor_reanchors_the_smoke_adjusted_allowance_to_original_start():
    current = measured.load(ROOT / reference_replay.QUOTA_INTEGRATION)
    assert measured._preliminary_seconds(current, "development") == 7200
    options = dict(preliminary_seconds=45, allow_tightening=True)
    assert (
        outer._bounded_job(_inert_tightening, (30,), time.monotonic_ns(), 45, **options) == "a" * 64
    )
    with pytest.raises(TimeoutError, match="admitted deadline"):
        outer._bounded_job(_inert_tightening, (1,), time.monotonic_ns() - 2 * 10**9, 45, **options)


def test_review_continuation_binds_the_exact_client_input_and_journal_answer():
    prior = b'{"type":"session_meta"}\n'
    packet = b"Exact review input\n"
    response = '{"verdict":"PASS"}'
    events = (
        dict(role="user", content=[dict(type="input_text", text=packet.decode())]),
        dict(
            role="assistant",
            phase="final_answer",
            content=[dict(type="output_text", text=response, annotations=[], logprobs=[])],
        ),
    )
    lines = [
        (
            json.dumps(dict(type="response_item", payload=dict(type="message", **event))) + "\n"
        ).encode()
        for event in events
    ]
    completed = prior + b"".join(lines)
    transport.verify_review_continuation(prior, completed, packet, response)
    with pytest.raises(ValueError, match="packet or answer"):
        transport.verify_review_continuation(prior, completed, b"other input", response)
    with pytest.raises(ValueError, match="packet or answer"):
        transport.verify_review_continuation(prior, completed, packet, '{"verdict":"FIX"}')
    with pytest.raises(ValueError, match="packet or answer"):
        transport.verify_review_continuation(
            prior, prior + b"".join(reversed(lines)), packet, response
        )


def test_native_memory_sample_uses_the_original_fields_and_rejects_incomplete_data(monkeypatch):
    class HostApi:
        count_mismatch = False

        def sysctlbyname(self, name, value, size, *_):
            values = {b"kern.memorystatus_vm_pressure_level": 1, b"hw.memsize": 64 * 2**30}
            value._obj.value = values[name]
            assert size._obj.value == ctypes.sizeof(value._obj)
            return 0

        def memorystatus_get_level(self, percent):
            percent._obj.value = 45
            return 0

        def host_statistics64(self, host, flavor, data, count):
            assert (host, flavor, count._obj.value) == (7, 4, 38)
            data._obj.swapouts = 5
            data._obj.compressor_page_count = 9
            if self.count_mismatch:
                count._obj.value -= 1
            return 0

    api = HostApi()
    monkeypatch.setattr(measured, "_darwin_vm_api", lambda: (api, 7))
    assert measured._vm_host(0) == {
        "available": 64 * 2**30 * 45 // 100,
        "normal": True,
        "swapouts": 5,
        "compressor_pages": 9,
    }
    api.count_mismatch = True
    with pytest.raises(ValueError, match="host telemetry unavailable"):
        measured._vm_host(0.1)


def test_process_memory_guard_charges_the_larger_live_or_reported_peak(monkeypatch):
    def read(current, peak, rss):
        def query(pid, version, out):
            assert (pid, version) == (7, 4)
            out._obj.rss = rss
            out._obj.footprint = current
            out._obj.peak_footprint = peak
            return 0

        monkeypatch.setattr(measured, "_rusage_call", lambda: query)
        return measured._pid_memory(7)

    assert read(32768, 16384, 4096) == (4096, 32768)
    assert read(16384, 32768, 4096) == (4096, 32768)
    with pytest.raises(OSError, match="process memory telemetry incomplete"):
        read(0, 0, 4096)
    with pytest.raises(OSError, match="process memory telemetry incomplete"):
        read(16384, 32768, 0)


def test_only_third_custody_session_can_use_the_adjudication_model():
    value = receipt()
    value["checks"].update(no_retries=False, no_prior_exposure=False)
    role = value["roles"]["custodian"]
    role.update(model="mixed", effort="mixed")
    for index, session in enumerate(role["sessions"]):
        session["model"], session["effort"] = (
            launch.ASTRA_FALLBACK if index == 2 else launch.GRAMMAR_AUDITOR
        )
    assert audit.consume(
        json.dumps(value).encode(),
        value["bindings"],
        custodian_identity=launch.GRAMMAR_AUDITOR,
        adjudicated_custodian=launch.ASTRA_FALLBACK,
    )
    role["sessions"][3]["model"], role["sessions"][3]["effort"] = launch.ASTRA_FALLBACK
    with pytest.raises(ValueError, match="custodian identity differs by slot"):
        audit.consume(
            json.dumps(value).encode(),
            value["bindings"],
            custodian_identity=launch.GRAMMAR_AUDITOR,
            adjudicated_custodian=launch.ASTRA_FALLBACK,
        )

    for session in role["sessions"][2:]:
        session["model"], session["effort"] = launch.ASTRA_FALLBACK
    assert audit.consume(
        json.dumps(value).encode(),
        value["bindings"],
        custodian_identity=launch.GRAMMAR_AUDITOR,
        adjudicated_custodian=launch.ASTRA_FALLBACK,
        astra_custody_remainder=True,
    )
    role["sessions"][1]["model"], role["sessions"][1]["effort"] = launch.ASTRA_FALLBACK
    with pytest.raises(ValueError, match="custodian identity differs by slot"):
        audit.consume(
            json.dumps(value).encode(),
            value["bindings"],
            custodian_identity=launch.GRAMMAR_AUDITOR,
            adjudicated_custodian=launch.ASTRA_FALLBACK,
            astra_custody_remainder=True,
        )


def test_paired_author_manifest_requires_two_exact_components_in_order():
    value = receipt()
    author = value["roles"]["author"]
    old = author["sessions"][0]
    sessions = []
    for name, model in zip(("author-prose", "author-table"), launch.REFERENCE_AUTHORS, strict=True):
        record = dict(
            old,
            id=name,
            members=[name],
            launch=audit.digest([name, "in"]),
            response=audit.digest([name, "out"]),
            model=model[0],
            effort=model[1],
        )
        record["input"] = audit.digest([[name, record["launch"]]])
        record["output"] = audit.digest([[name, record["response"]]])
        sessions.append(record)
    author.update(
        sessions=sessions,
        model="mixed",
        effort="mixed",
        input=audit.digest([s["launch"] for s in sessions]),
        output=audit.digest([s["response"] for s in sessions]),
    )
    value["bindings"].update(author_input=author["input"], author_output=author["output"])
    raw = json.dumps(value).encode()
    assert audit.consume(raw, value["bindings"], paired_authors=launch.REFERENCE_AUTHORS)
    with pytest.raises(ValueError, match="role model"):
        audit.consume(raw, value["bindings"])
    sessions.reverse()
    with pytest.raises(ValueError, match="paired author identity"):
        audit.consume(
            json.dumps(value).encode(), value["bindings"], paired_authors=launch.REFERENCE_AUTHORS
        )


def test_reference_author_staging_requires_physical_copies(tmp_path):
    source = tmp_path / "source"
    source.mkdir()
    journal = source / "journal.jsonl"
    journal.write_text("inert journal\n")
    linked = tmp_path / "linked"
    linked.symlink_to(source, target_is_directory=True)
    with pytest.raises(ValueError, match="physically separate"):
        grammar_material._stage_author(source, linked)
    destination = tmp_path / "destination"
    grammar_material._stage_author(source, destination)
    staged = destination / journal.name
    assert staged.read_bytes() == journal.read_bytes()
    assert not staged.samefile(journal)
    grammar_material._stage_author(source, destination)
    staged.unlink()
    staged.hardlink_to(journal)
    with pytest.raises(ValueError, match="receipt differs"):
        grammar_material._stage_author(source, destination)


def test_reference_seal_author_hashes_derive_from_the_admitted_receipts(tmp_path, monkeypatch):
    monkeypatch.setattr(grammar_material, "REPO_ROOT", tmp_path)
    custody = tmp_path / grammar_material.CUSTODY
    custody.mkdir(parents=True)
    prior = {
        "authors": [
            {
                f"{kind}_sha256": audit.digest([slot, kind])
                for kind in ("input", "output", "journal")
            }
            for slot in ("prose-0", "table-0")
        ]
    }
    monkeypatch.setattr(grammar_material, "admission_identity", lambda _repo: prior)
    (custody / grammar_material.EARLY_RECEIPT).write_text(json.dumps(prior))
    proof = {"journals": {"author": [row["journal_sha256"] for row in prior["authors"]]}}
    bindings = {
        f"author_{kind}": audit.digest([row[f"{kind}_sha256"] for row in prior["authors"]])
        for kind in ("input", "output")
    }
    grammar_material.verify_sealed_checkpoint(custody, proof, bindings)
    for key in bindings:
        with pytest.raises(ValueError, match="accepted grammar checkpoint"):
            grammar_material.verify_sealed_checkpoint(
                custody, proof, dict(bindings, **{key: "f" * 64})
            )


def test_targeted_review_caps_cannot_expand_the_captured_allocation(tmp_path, monkeypatch):
    monkeypatch.setattr(
        launch,
        "verify",
        lambda *args, **kwargs: dict(input_cap=64000, output_cap=8000, role="reviewer"),
    )
    with pytest.raises(ValueError, match="exceed captured allocation"):
        transport.execute(
            tmp_path / "attempt",
            tmp_path / "session",
            tmp_path / "profile",
            context_pin="inert",
            input_cap=64000,
            output_cap=8000,
            deadline=0,
            max_bytes=10_000_000,
            reviewer=True,
            review_caps=(64001, 4000),
        )
    assert not (tmp_path / "attempt").exists()


def test_clarification_changes_only_instructions_and_keeps_blind_projection():
    rows = [dict(id=1, kind="semantic", text="source", gold=[1, 0], parsed={})]
    original = roles._reader_packet(rows)
    clarified = roles._reader_packet(rows, "Record genuine ambiguity only.")
    assert original.startswith(roles.NO_TOOLS.encode())
    assert clarified.startswith(roles.NO_TOOLS.encode())
    assert original.split(b"\n", 2)[2] == clarified.split(b"\n", 2)[2]
    assert json.loads(clarified.split(b"\n", 2)[2]) == [dict(id=1, kind="semantic", text="source")]
    assert b"Record genuine ambiguity only." in clarified
    assert b"record intentional conflict explicitly" in original


def test_audit_receipt_requires_truthful_registered_prior_exposure():
    value = receipt()
    with pytest.raises(ValueError, match="previous audit exposure"):
        audit.consume(json.dumps(value).encode(), value["bindings"], audit_continuation=True)
    value["checks"]["no_prior_exposure"] = False
    with pytest.raises(ValueError, match="procedural check"):
        audit.consume(json.dumps(value).encode(), value["bindings"])
    assert (
        audit.consume(
            json.dumps(value).encode(), value["bindings"], audit_continuation=True
        ).bank_sha256
        == value["bindings"]["bank"]
    )
    value["checks"]["no_retries"] = False
    with pytest.raises(ValueError, match="procedural check"):
        audit.consume(json.dumps(value).encode(), value["bindings"], audit_continuation=True)


def test_original_cpu_reserves_tail_and_rejects_boot_and_clock_drift():
    second = 10**9
    intent = dict(
        boot="same", release_sha256="release", observed_ns=900 * second, continuous_ns=10 * second
    )
    saved = dict(boot="same", release_sha256="release", cpu=100.0, continuous_ns=40 * second)
    phase = dict(exit_code=0, start_ns=899 * second, end_ns=931 * second)
    args = dict(wall_now=970 * second, now=80 * second, boot="same", cores=8)
    assert continuation.original_cpu(intent, saved, phase, **args) == 148.0
    with pytest.raises(ValueError, match="CPU identity"):
        continuation.original_cpu(intent, saved, phase, **(args | {"boot": "changed"}))
    with pytest.raises(ValueError, match="CPU identity"):
        continuation.original_cpu(intent, saved, phase, **(args | {"cores": None}))
    with pytest.raises(ValueError, match="clocks diverged"):
        continuation.original_cpu(intent, saved, phase, **(args | {"wall_now": 999 * second}))
    with pytest.raises(ValueError, match="tail exceeds"):
        continuation.original_cpu(intent, saved, phase | {"end_ns": 940 * second}, **args)


def test_new_integration_uses_exact_science_envelope_and_separate_paths():
    new = measured.load(ROOT / continuation.INTEGRATION)
    old = measured.load(ROOT / "configs/evals/context-judgment-integration-v5-terra-readers.yaml")
    old_paths = {
        name: getattr(old, name)
        for name in (
            "id",
            "release_dir",
            "attempt_dir",
            "custody_dir",
            "resource_dir",
        )
    }
    assert replace(new, **old_paths) == old
    assert all(getattr(new, name) != value for name, value in old_paths.items())
    assert new.roles_config == old.roles_config == launch.TERRA_READERS_ROLES_PATH
    assert new.launch_profile == old.launch_profile == launch.TERRA_READERS_PROFILE_PATH


def test_stage_preserves_stop_and_excludes_old_fallback(tmp_path):
    repo = tmp_path
    (repo / continuation.RELEASES).mkdir(parents=True)
    (repo / continuation.PLAN).write_text("plan")
    (repo / continuation.PREFLIGHT).write_text("preflight")
    source = repo / "old"
    source.mkdir()
    for name in ("intent.json", "stop.json", "fallback.json"):
        (source / name).write_text(name)
    for slot in ("terra-0", "reader0-0"):
        (source / slot).mkdir()
        (source / slot / "response.bin").write_text(slot)
    plan = dict(
        historical_files={"stop.json": "stop hash"},
        diagnostic_journal_sha256="diagnostic",
        diagnostic_usage=[1, 2, 3, 4],
        prior_context_digests=["old", "diagnostic"],
        historical_usage=[18, 22, 33],
    )
    target = repo / "new"
    continuation.stage(repo, target, source, plan, "release", 1200.0)
    assert (source / "stop.json").read_text() == "stop.json"
    assert (source / "terra-0/response.bin").read_text() == "terra-0"
    assert not (target / "stop.json").exists()
    assert not (target / "terra-0").exists()
    assert (target / "reader0-0/response.bin").read_text() == "reader0-0"
    with pytest.raises(FileExistsError):
        continuation.stage(repo, target, source, plan, "release", 1200.0)


def test_spent_release_survives_archival_of_the_live_custody(tmp_path):
    custody = tmp_path / continuation.CUSTODY
    custody.mkdir(parents=True)
    release = tmp_path / "material.json"
    release.write_text("exact release")
    continuation.mark_spent(tmp_path, release)
    custody.rename(custody.with_name("archived"))
    assert (tmp_path / continuation.SPENT).is_file()
    with pytest.raises(FileExistsError, match="already spent"):
        continuation.mark_spent(tmp_path, release)


def test_sealed_assignments_reject_changed_packet_and_reused_historical_context(tmp_path):
    packets = [audit.digest(f"packet {i}") for i in range(8)]
    prior = [audit.digest("failed fallback"), audit.digest("diagnostic")]
    for role, count in (("terra", 8), ("custodian", 16)):
        for i in range(count):
            slot = tmp_path / f"{role}-{i}"
            slot.mkdir()
            (slot / "process.json").write_text(json.dumps({"context": f"new-{role}-{i}"}))
            if role == "terra":
                (slot / "context.json").write_text(json.dumps({"packet_sha256": packets[i]}))
    continuation.verify_assignments(tmp_path, packets, prior)
    with pytest.raises(ValueError, match="reviewed assignment"):
        continuation.verify_assignments(tmp_path, list(reversed(packets)), prior)
    (tmp_path / "custodian-4/process.json").write_text(json.dumps({"context": "diagnostic"}))
    with pytest.raises(ValueError, match="historical exposure"):
        continuation.verify_assignments(tmp_path, packets, prior)


def test_prefix_integration_preserves_all_scientific_resources():
    old = measured.load(ROOT / continuation.INTEGRATION)
    new = measured.load(ROOT / prefix.INTEGRATION)
    route_fields = ("id", "release_dir", "attempt_dir", "custody_dir", "resource_dir")
    assert replace(new, **{key: getattr(old, key) for key in route_fields}) == old
    assert new.roles_config == old.roles_config and new.launch_profile == old.launch_profile
    assert new.custody_dir != old.custody_dir


def test_exact_context_sources_for_both_historical_slots_and_first_new_slot(tmp_path):
    assert prefix.context_for(tmp_path, "reader1-7") == tmp_path / "material/contexts/reader1-7"
    assert prefix.context_for(tmp_path, "terra-0") == (
        tmp_path / continuation.CONTEXT_FOLDER / "contexts/terra-0"
    )
    assert prefix.context_for(tmp_path, "terra-1") == tmp_path / "packet-2-replay/context"
    for slot in ("terra-2", "custodian-0"):
        assert (
            prefix.context_for(tmp_path, slot)
            == tmp_path / prefix.CONTEXT_FOLDER / "contexts" / slot
        )


def test_tail_preserves_scientific_limits_and_only_rebinds_fourth_and_later_slots(tmp_path):
    old = measured.load(ROOT / prefix.INTEGRATION)
    new = measured.load(ROOT / prefix.TAIL_INTEGRATION)
    route_fields = ("id", "release_dir", "attempt_dir", "custody_dir", "resource_dir")
    assert replace(new, **{key: getattr(old, key) for key in route_fields}) == old
    for slot in ("reader0-0", "reader1-7", "terra-0", "terra-1", "terra-2"):
        assert prefix.context_for(tmp_path, slot, tail=True) == prefix.context_for(tmp_path, slot)
    assert prefix.context_for(tmp_path, "terra-3", tail=True) == (
        tmp_path / prefix.TAIL_CONTEXT_FOLDER / "contexts/terra-3"
    )


def test_astra_escalation_preserves_scientific_limits_and_only_changes_unaccepted_fallback(
    tmp_path,
):
    old = measured.load(ROOT / prefix.TAIL_INTEGRATION)
    new = measured.load(ROOT / prefix.ASTRA_INTEGRATION)
    route_fields = ("id", "release_dir", "attempt_dir", "custody_dir", "resource_dir")
    assert replace(new, **{key: getattr(old, key) for key in route_fields}) == old
    for slot in ("reader0-0", "reader1-7", "terra-0", "terra-1", "terra-2"):
        assert prefix.context_for(tmp_path, slot, tail=True, astra=True) == prefix.context_for(
            tmp_path, slot, tail=True
        )
    assert prefix.context_for(tmp_path, "terra-3", tail=True, astra=True) == (
        tmp_path / prefix.ASTRA_CONTEXT_FOLDER / "contexts/terra-3"
    )
    original = launch.load_profile(ROOT / launch.TERRA_READERS_PROFILE_PATH)
    upgraded = launch.load_profile(ROOT / launch.ASTRA_FALLBACK_PROFILE_PATH)
    assert upgraded.settings == original.settings
    rc = roles.load(ROOT / old.roles_config)
    role = launch.material_role(upgraded, rc, "terra")
    assert (role.model, role.effort) == new.alternate_fallback == launch.ASTRA_FALLBACK
    assert (rc.terra.model, rc.terra.effort) == new.fallback_identity == launch.SOL_FALLBACK
    with pytest.raises(ValueError, match="limited to the assigned fallback"):
        launch.material_role(upgraded, rc, "custodian")


def test_mixed_fallback_seal_records_retry_and_rejects_tier_substitution():
    value = receipt()
    value["checks"].update(no_prior_exposure=False, no_retries=False)
    fallback = list(range(3 * 59 + 1))
    value["fallback"] = fallback
    for index in fallback:
        row = value["items"][index]
        row["reads"]["reader0"]["flag"] = True
        row["terra"] = dict(
            labels=row["gold"][:],
            input=audit.digest(["fallback", index]),
            output=audit.digest(["full evidence", index]),
            exact=True,
            sufficient=True,
            flag=False,
        )
    tiers = [launch.SOL_FALLBACK] * 3 + [launch.ASTRA_FALLBACK]
    value["roles"]["terra"] = dict(
        context="inert-fallback",
        process="inert-mixed-fallback",
        model="mixed",
        effort="mixed",
        provider="OpenAI",
        backend="unattested",
        access=["assigned-text"],
        sessions=[
            dict(id=f"fallback-{i}", input_tokens=1, output_tokens=1, model=model, effort=effort)
            for i, (model, effort) in enumerate(tiers)
        ],
    )
    manifests(value)
    args = dict(
        fallback_identity=launch.SOL_FALLBACK,
        alternate_fallback=launch.ASTRA_FALLBACK,
        audit_continuation=True,
    )
    assert audit.consume(json.dumps(value).encode(), value["bindings"], **args).bank_sha256
    value["roles"]["terra"]["sessions"][3]["model"] = launch.SOL_FALLBACK[0]
    with pytest.raises(ValueError, match="fallback tier identity differs"):
        audit.consume(json.dumps(value).encode(), value["bindings"], **args)
    value["checks"]["no_retries"] = True
    with pytest.raises(ValueError, match="record the retry"):
        audit.consume(json.dumps(value).encode(), value["bindings"], **args)


def test_custody_adjudication_keeps_the_assigned_body_and_counts_grounded_stops():
    packet = roles.NO_TOOLS.encode() + b"\noriginal scope and rows"
    clarified = replay.clarified(packet, ["dimension-blocks", "bindings-first"])
    assert clarified.startswith(roles.NO_TOOLS.encode() + b"\n")
    assert clarified.endswith(b"original scope and rows")
    assert b'"spent_in_packet_order":["dimension-blocks","dimension-blocks"]' in clarified
    row = dict(
        id="0/reader0",
        adequate=True,
        semantic_problem=True,
        final_adequate=True,
        resolved=True,
        rationale="Independent assessment.",
        resolution_rationale="Complete evidence.",
        issues=["Distinctive structural reuse."],
    )
    assert replay.result_rows({"items": [row]}, [row["id"]]) == dict(
        assigned=1, semantic_problems=1, final_unresolved=0, original_concerns=1
    )
    with pytest.raises(ValueError, match="coverage/order"):
        replay.result_rows({"items": [row]}, ["0/reader1"])


def test_shared_bank_preserves_exact_source_and_prior_stop(tmp_path):
    repo = tmp_path
    source = repo / "artifacts/EXP-047/custody-v5-terra-readers"
    target = repo / prefix.CUSTODY
    source.mkdir(parents=True)
    (repo / continuation.RELEASES).mkdir(parents=True)
    (repo / continuation.PLAN).write_bytes(b"plan")
    (repo / continuation.PREFLIGHT).write_bytes(b"preflight")
    bank = source / "final.jsonl"
    bank.write_bytes(b"inert bank\n")
    (source / "stop.json").write_bytes(b"original stop")
    (source / "checkpoint-assembly.json").write_text(
        f'{{"files":{{"final.jsonl":"{provenance.sha(bank)}"}}}}'
    )
    plan = dict(
        historical_files={"stop.json": "stop"},
        diagnostic_journal_sha256="diagnostic",
        diagnostic_usage=[1, 2, 3, 4],
        prior_context_digests=["old", "diagnostic"],
        historical_usage=[18, 9, 8],
    )
    continuation.stage(repo, target, source, plan, "new release", 1459, reference_bank=True)
    assert prefix.bank_path(repo, target) == bank
    assert not (target / "final.jsonl").exists()
    assert bank.read_bytes() == b"inert bank\n"
    assert (source / "stop.json").read_bytes() == b"original stop"
    assert not (target / "stop.json").exists()
    (target / "final.jsonl").symlink_to(bank)
    with pytest.raises(ValueError, match="shadow"):
        prefix.bank_path(repo, target)


def test_prefix_result_review_requires_terminal_evidence_not_just_intent(tmp_path, monkeypatch):
    release = b'{"review_head":"exact"}'
    monkeypatch.setattr(continuation, "_committed", lambda *_: release)
    monkeypatch.setattr(prefix, "verify_review", lambda _repo, head: head == "exact")
    started = tmp_path / prefix.SPENT
    started.parent.mkdir(parents=True)
    expected = transport.raw_hash(release)
    continuation.publish(started, dict(version=prefix.VERSION, release_sha256=expected))
    with pytest.raises(FileNotFoundError):
        prefix.verify_terminal(tmp_path)
    terminal = tmp_path / prefix.TERMINAL
    evidence = tmp_path / prefix.CUSTODY / "stop.json"
    evidence.parent.mkdir()
    evidence.write_text("inert stop")
    row = dict(
        version=prefix.VERSION,
        release_sha256=expected,
        review_head="wrong",
        result=dict(status="technical-stop", stop_sha256=provenance.sha(evidence)),
    )
    terminal.write_text(json.dumps(row))
    with pytest.raises(ValueError, match="exact terminal outcome"):
        prefix.verify_terminal(tmp_path)
    terminal.write_text(json.dumps(row | {"review_head": "exact"}))
    digest, header = prefix.verify_terminal(tmp_path)
    prefix.verify_result_packet(tmp_path, digest, header + b"safe review scope")
    with pytest.raises(ValueError, match="packet differs"):
        prefix.verify_result_packet(tmp_path, digest, b"stale packet")
    with pytest.raises(ValueError, match="packet differs"):
        prefix.verify_result_packet(tmp_path, "wrong terminal", header)
    evidence.write_text("different stop")
    with pytest.raises(ValueError, match="closed prefix seal or stop"):
        prefix.verify_terminal(tmp_path)
    seal = evidence.with_name("seal.json")
    seal.write_text("inert seal")
    row.update(review_head="exact", result=dict(status="sealed", seal_sha256=provenance.sha(seal)))
    terminal.write_text(json.dumps(row))
    sealed_digest, sealed_header = prefix.verify_terminal(tmp_path)
    prefix.verify_result_packet(tmp_path, sealed_digest, sealed_header)
    with pytest.raises(ValueError, match="packet differs"):
        prefix.verify_result_packet(tmp_path, sealed_digest, header)


def test_prefix_seal_digest_must_equal_pinned_original_checkpoint(tmp_path, monkeypatch):
    checkpoint = tmp_path / "artifacts/EXP-047/custody-v5-terra-readers/checkpoint-assembly.json"
    checkpoint.parent.mkdir(parents=True)
    original = audit.digest("original bank")
    checkpoint.write_text(json.dumps({"files": {"final.jsonl": original}}))
    plan = {"historical_files": {checkpoint.name: provenance.sha(checkpoint)}}
    monkeypatch.setattr(continuation, "load_plan", lambda *_: (plan, "inert wording"))
    prefix.verify_bank_digest(tmp_path, "original review", original)
    with pytest.raises(ValueError, match="original assembly digest"):
        prefix.verify_bank_digest(tmp_path, "original review", audit.digest("new bank"))
    checkpoint.write_text(json.dumps({"files": {"final.jsonl": "different"}}))
    with pytest.raises(ValueError):
        prefix.verify_bank_digest(tmp_path, "original review", original)


def test_slower_watch_interval_is_denied_to_reviewers(tmp_path, monkeypatch):
    monkeypatch.setattr(
        launch,
        "verify",
        lambda *_args, **_kwargs: dict(input_cap=64000, output_cap=8000, role="reviewer"),
    )
    with pytest.raises(ValueError, match="invalid role watch interval"):
        transport.execute(
            tmp_path / "output",
            tmp_path / "context",
            tmp_path / "profile",
            context_pin="inert",
            input_cap=64000,
            output_cap=8000,
            deadline=0,
            max_bytes=1000,
            reviewer=True,
            poll_seconds=0.5,
        )
    assert not (tmp_path / "output").exists()


def test_token_accounting_only_keeps_reported_usage_and_no_tool_guard():
    events = [
        {"type": "thread.started", "thread_id": "inert"},
        {"type": "turn.started"},
        {"type": "item.completed", "item": {"type": "agent_message", "text": "{}"}},
        {"type": "turn.completed", "usage": {"input_tokens": 130000, "output_tokens": 25001}},
    ]
    raw = b"\n".join(continuation.checkpoints.json_bytes(e).strip() for e in events)
    profile = type("Profile", (), {"id": "inert"})()
    with pytest.raises(ValueError, match="role token cap"):
        transport.blind_journal(raw, profile, input_cap=48000, output_cap=24000)
    assert (
        transport.blind_journal(raw, profile, input_cap=None, output_cap=None)["input_tokens"]
        == 130000
    )
    assert (
        transport.reviewer_journal(raw, input_cap=None, output_cap=None, allowed_commands=[])[
            "output_tokens"
        ]
        == 25001
    )
    bad = raw.replace(b'"agent_message"', b'"command_execution"')
    with pytest.raises(ValueError, match="forbidden tool"):
        transport.blind_journal(bad, profile, input_cap=None, output_cap=None)
    value = receipt()
    value["roles"]["author"]["sessions"][0]["input_tokens"] = 24001
    raw_audit = json.dumps(value).encode()
    with pytest.raises(ValueError, match="token budget differs"):
        audit.consume(raw_audit, value["bindings"])
    assert audit.consume(raw_audit, value["bindings"], enforce_token_caps=False).bank_sha256
