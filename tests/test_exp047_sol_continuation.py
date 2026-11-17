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


@pytest.mark.parametrize("mode", ["development", "final"])
def test_sol_author_identity_in_actual_seal_consumer(tmp_path, mode):
    rc = roles.load(ROOT / launch.SOL_ROLES_PATH)
    c = measured.load(ROOT / rc.integration_config)
    audit = receipt()
    audit["roles"]["author"].update(model="gpt-6.2-sol", effort="low")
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
    banks = custody.sealed_banks(*args, author_identity=c.author_identity)
    assert banks[mode] == (release.bank_sha256, 5)
    with pytest.raises(ValueError, match="role model/access differs"):
        custody.sealed_banks(*args, author_identity=("gpt-6.2-sol", "high"))
    with pytest.raises(ValueError, match="role model/access differs"):
        custody.sealed_banks(*args)
