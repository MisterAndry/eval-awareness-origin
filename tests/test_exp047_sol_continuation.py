"""Check the complete inert custody boundary for a Sol/low author."""

import json
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace

import pytest

from evalaware.blackbox import context_judgment_measured_v5 as measured
from evalaware.blackbox import context_procedural_v5 as custody
from evalaware.blackbox import context_roles_v5 as roles
from evalaware.blackbox import context_transport_v5 as transport
from evalaware.blackbox import role_launch_v2 as launch
from evalaware.blackbox.context_judgment_receipt import strict_json
from evalaware.data.context_final_v4 import validate_grammars
from tests.test_context_judgment_ai_audit import manifests
from tests.test_role_bridge_v5 import receipt

ROOT = Path(__file__).resolve().parents[1]
PROFILE = ROOT / launch.SOL_PROFILE_PATH
EVIDENCE = (
    ROOT
    / "experiments/EXP-047-s3-context-judgment-design/results"
    / "sol-blind-preflight-v1-2026-11-18.json"
)


def test_sol_route_uses_fixed_role_and_budget():
    prev = roles.load(ROOT / launch.TERRA_ROLES_PATH)
    rc = roles.load(ROOT / launch.SOL_ROLES_PATH)
    c = measured.load(ROOT / rc.integration_config)
    old = measured.load(ROOT / prev.integration_config)
    assert rc.author == roles.Role("gpt-6.2-sol", "low", 24000, 16000)
    assert c.author_identity == rc.author_identity == ("gpt-6.2-sol", "low")
    assert c.roles_config == launch.SOL_ROLES_PATH and c.launch_profile == rc.launch_profile
    assert c.custody_dir == rc.custody_dir
    assert (c.memory, c.dry, c.smoke, c.development, c.final) == (
        old.memory,
        old.dry,
        old.smoke,
        old.development,
        old.final,
    )
    assert (rc.reader, rc.custodian, rc.terra, rc.transport) == (
        prev.reader,
        prev.custodian,
        prev.terra,
        prev.transport,
    )


def test_pinned_cli_inert_sol_response_reaches_grammar_schema():
    selected = launch.load_profile(PROFILE)
    assert selected.reviewer_role["model"] == "gpt-6.2-sol"
    assert selected.reviewer_role["effort"] == "high"
    assert launch.policy(selected, "author").settings["features.code_mode_host"] is False
    assert launch.policy(selected, "reviewer").settings["features.code_mode_host"] is True
    evidence = json.loads(EVIDENCE.read_bytes())
    assert evidence["provider_inference_calls"] == 0
    assert evidence["model_requested"] == "gpt-6.2-sol"
    assert evidence["effort_requested"] == "low"
    raw = "\n".join(map(json.dumps, evidence["inert_journal"])).encode()
    checked = transport.blind_journal(raw, selected, input_cap=24000, output_cap=16000)
    assert len(validate_grammars(strict_json(checked["response"].encode()))) == 2


def test_actual_sol_previews_replay():
    entries = json.loads(EVIDENCE.read_bytes())["previews"]
    if not all(Path(row["session"]).exists() for row in entries):
        pytest.skip("retained local previews unavailable")
    checked = [
        launch.verify(Path(row["session"]), PROFILE, row["receipt_sha256"], before_call=True)
        for row in entries
    ]
    assert {row["role"] for row in checked} == {
        "author",
        "reader",
        "custodian",
        "terra",
        "reviewer",
    }
    assert all(row["auth_ready"] and row["client_context_matches"] for row in checked)


def test_sol_fallback_keeps_existing_role_and_science_caps():
    old = roles.load(ROOT / launch.BUDGET_STORAGE_ROLES_PATH)
    new = roles.load(ROOT / launch.SOL_FALLBACK_ROLES_PATH)
    assert new.terra == roles.Role("gpt-6.2-sol", "medium", 48000, 24000)
    assert (new.author, new.reader, new.custodian, new.transport) == (
        old.author,
        old.reader,
        old.custodian,
        old.transport,
    )
    assert (
        new.max_cpu_seconds,
        new.max_elapsed_seconds,
        new.max_audit_bytes,
        new.max_context_bytes,
        new.max_input_bytes,
        new.max_row_bytes,
    ) == (
        old.max_cpu_seconds,
        old.max_elapsed_seconds,
        old.max_audit_bytes,
        old.max_context_bytes,
        old.max_input_bytes,
        old.max_row_bytes,
    )
    before = measured.load(ROOT / old.integration_config)
    after = measured.load(ROOT / new.integration_config)
    assert after.roles_config == launch.SOL_FALLBACK_ROLES_PATH
    assert after.launch_profile == new.launch_profile == launch.SOL_FALLBACK_PROFILE_PATH
    assert after.fallback_identity == (new.terra.model, new.terra.effort)
    assert after.custody_dir == new.custody_dir != old.custody_dir
    assert (
        after.smoke,
        after.dry,
        after.memory,
        after.development,
        after.final,
        after.build_contract_sha256,
    ) == (
        before.smoke,
        before.dry,
        before.memory,
        before.development,
        before.final,
        before.build_contract_sha256,
    )
    profile = launch.load_profile(ROOT / after.launch_profile)
    assert launch.policy(profile, "terra").settings["features.code_mode_host"] is False
    assert launch.policy(profile, "reviewer").settings["features.code_mode_host"] is True
    assert launch.author_packets(ROOT, profile) == launch.author_packets(
        ROOT, launch.load_profile(ROOT / launch.BUDGET_STORAGE_PROFILE_PATH)
    )


def test_sol_fallback_actual_inert_previews_replay():
    profile_path = ROOT / launch.SOL_FALLBACK_PROFILE_PATH
    evidence = EVIDENCE.with_name("sol-fallback-preflight-v1-2026-11-18.json")
    entries = json.loads(evidence.read_bytes())["previews"]
    if not all(Path(row["session"]).exists() for row in entries):
        pytest.skip("retained local previews unavailable")
    receipts = [
        launch.verify(Path(row["session"]), profile_path, row["receipt_sha256"], before_call=True)
        for row in entries
    ]
    assert all(row["auth_ready"] and row["client_context_matches"] for row in receipts)
    fallback = next(row for row in receipts if row["role"] == "terra")
    assert (fallback["model"], fallback["effort"]) == ("gpt-6.2-sol", "medium")


def test_terra_readers_only_change_primary_reader_and_route_paths():
    old = roles.load(ROOT / launch.SOL_FALLBACK_ROLES_PATH)
    new = roles.load(ROOT / launch.TERRA_READERS_ROLES_PATH)
    assert new.reader == roles.Role("gpt-6.1-terra", "medium", 48000, 24000)
    assert (new.author, new.custodian, new.terra, new.transport) == (
        old.author,
        old.custodian,
        old.terra,
        old.transport,
    )
    assert (new.build_config, new.max_context_bytes, new.max_audit_bytes) == (
        old.build_config,
        old.max_context_bytes,
        old.max_audit_bytes,
    )
    before = measured.load(ROOT / old.integration_config)
    after = measured.load(ROOT / new.integration_config)
    assert after.roles_config == launch.TERRA_READERS_ROLES_PATH
    assert after.launch_profile == new.launch_profile == launch.TERRA_READERS_PROFILE_PATH
    assert after.reader_identity == (new.reader.model, new.reader.effort)
    assert after.fallback_identity == before.fallback_identity
    assert after.custody_dir == new.custody_dir != old.custody_dir
    assert (after.smoke, after.dry, after.memory, after.development, after.final) == (
        before.smoke,
        before.dry,
        before.memory,
        before.development,
        before.final,
    )
    profile = launch.load_profile(ROOT / after.launch_profile)
    assert launch.policy(profile, "reader").settings["features.code_mode_host"] is False
    assert launch.policy(profile, "reviewer").settings["features.code_mode_host"] is True


def test_terra_readers_actual_inert_previews_replay():
    path = ROOT / launch.TERRA_READERS_PROFILE_PATH
    proof = EVIDENCE.with_name("terra-readers-preflight-v1-2026-11-18.json")
    entries = json.loads(proof.read_bytes())["previews"]
    if not all(Path(row["session"]).exists() for row in entries):
        pytest.skip("retained local previews unavailable")
    receipts = [
        launch.verify(Path(row["session"]), path, row["receipt_sha256"], before_call=True)
        for row in entries
    ]
    assert all(row["auth_ready"] and row["client_context_matches"] for row in receipts)
    roles_seen = {row["role"]: (row["model"], row["effort"]) for row in receipts}
    assert roles_seen["reader"] == ("gpt-6.1-terra", "medium")
    assert roles_seen["custodian"] == ("gpt-6-luna", "high")
    assert roles_seen["terra"] == ("gpt-6.2-sol", "medium")


@pytest.mark.parametrize("mode", ["development", "final"])
@pytest.mark.parametrize(
    "roles_path",
    [
        pytest.param(launch.SOL_ROLES_PATH, id="initial"),
        pytest.param(launch.SOL_FALLBACK_ROLES_PATH, id="sol_fallback"),
        pytest.param(launch.TERRA_READERS_ROLES_PATH, id="terra_readers"),
    ],
)
def test_sol_author_and_fallback_identity_in_actual_seal_consumer(tmp_path, mode, roles_path):
    rc = roles.load(ROOT / roles_path)
    c = measured.load(ROOT / rc.integration_config)
    audit = receipt()
    audit["roles"]["author"].update(model="gpt-6.2-sol", effort="low")
    for role in ("reader0", "reader1"):
        audit["roles"][role].update(model=rc.reader.model, effort=rc.reader.effort)
    item = audit["items"][0]
    item["reads"]["reader0"]["flag"] = True
    item["terra"] = dict(item["reads"]["reader0"], flag=False)
    audit["fallback"] = [0]
    audit["roles"]["terra"] = dict(
        context="fallback",
        process="fallback",
        model=rc.terra.model,
        effort=rc.terra.effort,
        provider="OpenAI",
        backend="unattested",
        access=["assigned-text"],
        sessions=[dict(id="fallback-0", input_tokens=1, output_tokens=1)],
        input="",
        output="",
    )
    manifests(audit)
    parent_keys = [
        dict(parent=p["id"], family=p["family"], grammar=f"final-grammar-{p['grammar']}")
        for p in audit["parents"]
    ]
    parent_file = tmp_path / "parents.json"
    parent_file.write_text(json.dumps({"parents": parent_keys}, separators=(",", ":")) + "\n")
    sealed = dict(
        version="exp047-custody-v5",
        audit=audit,
        bindings=audit["bindings"],
        bank_bytes=5,
        parents_sha256=custody.sha(parent_file),
        seal_sha256="",
    )
    custody_dir, releases, attempts = (tmp_path / n for n in ("custody", "releases", "attempts"))
    custody_dir.mkdir()
    releases.mkdir()
    (attempts / "development").mkdir(parents=True)
    (tmp_path / "development.jsonl").write_text("INERT")
    jc = SimpleNamespace(artifact_dir=".", final_spec=SimpleNamespace(parents=256))
    release = SimpleNamespace(
        mode=mode,
        parents_sha256=sealed["parents_sha256"],
        bank_sha256=audit["bindings"]["bank"],
        bank_bytes=5,
    )
    original = custody_dir / "seal.json"
    original.write_text(json.dumps(sealed))
    pointer = releases / "seal.json"
    pointer.write_text(
        json.dumps(
            dict(
                version="exp047-custody-pointer-v5",
                file="custody/seal.json",
                sha256=custody.sha(original),
            )
        )
    )
    if mode == "final":
        sealed = deepcopy(sealed)
        sealed["seal_sha256"] = custody.sha(pointer)
        sealed["audit"]["development_first_ns"] = 3
        (attempts / "development/access.json").write_text(
            json.dumps(
                dict(
                    version="exp047-access-v5",
                    mode="development",
                    observed_ns=3,
                    custody_sha256=sealed["seal_sha256"],
                )
            )
        )
    args = (
        sealed,
        release,
        jc,
        {"bank_sha256": audit["bindings"]["bank"]},
        tmp_path,
        attempts,
        releases,
        custody_dir,
    )
    banks = custody.sealed_banks(
        *args,
        author_identity=c.author_identity,
        reader_identity=c.reader_identity,
        fallback_identity=c.fallback_identity,
    )
    assert banks[mode] == (release.bank_sha256, 5)
    with pytest.raises(ValueError, match="role model/access differs"):
        custody.sealed_banks(
            *args,
            author_identity=("gpt-6.2-sol", "high"),
            reader_identity=c.reader_identity,
            fallback_identity=c.fallback_identity,
        )
    with pytest.raises(ValueError, match="role model/access differs"):
        custody.sealed_banks(*args)
    if roles_path != launch.SOL_ROLES_PATH:
        with pytest.raises(ValueError, match="role model/access differs"):
            custody.sealed_banks(
                *args, author_identity=c.author_identity, reader_identity=c.reader_identity
            )
        with pytest.raises(ValueError, match="role model/access differs"):
            custody.sealed_banks(
                *args,
                author_identity=c.author_identity,
                reader_identity=c.reader_identity,
                fallback_identity=("gpt-6.2-sol", "low"),
            )
    if roles_path == launch.TERRA_READERS_ROLES_PATH:
        for identity in [("gpt-6-luna", "high"), ("gpt-6.1-terra", "high")]:
            with pytest.raises(ValueError, match="role model/access differs"):
                custody.sealed_banks(
                    *args,
                    author_identity=c.author_identity,
                    reader_identity=identity,
                    fallback_identity=c.fallback_identity,
                )
