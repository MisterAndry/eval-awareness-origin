"""Check the new local-storage-only material route and retained live fixture."""

import json
from pathlib import Path

import pytest

from evalaware.blackbox import context_judgment_measured_v5 as measured
from evalaware.blackbox import context_roles_v5 as roles
from evalaware.blackbox import role_launch_v2 as launch

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = (
    ROOT
    / "experiments/EXP-047-s3-context-judgment-design/results"
    / "context-storage-preflight-v1-2026-11-18.json"
)


def test_storage_route_changes_only_context_capacity_and_paths():
    old = roles.load(ROOT / launch.BUDGET_ROLES_PATH)
    new = roles.load(ROOT / launch.BUDGET_STORAGE_ROLES_PATH)
    assert (old.max_context_bytes, new.max_context_bytes) == (86000000, 129000000)
    assert (old.author, old.reader, old.custodian, old.terra, old.transport) == (
        new.author,
        new.reader,
        new.custodian,
        new.terra,
        new.transport,
    )
    assert (old.max_audit_bytes, old.max_cpu_seconds, old.max_elapsed_seconds) == (
        new.max_audit_bytes,
        new.max_cpu_seconds,
        new.max_elapsed_seconds,
    )
    x, y = (
        measured.load(ROOT / old.integration_config),
        measured.load(ROOT / new.integration_config),
    )
    assert (x.smoke, x.dry, x.memory, x.development, x.final, x.build_config) == (
        y.smoke,
        y.dry,
        y.memory,
        y.development,
        y.final,
        y.build_config,
    )
    assert y.launch_profile == launch.BUDGET_STORAGE_PROFILE_PATH
    assert y.roles_config == launch.BUDGET_STORAGE_ROLES_PATH
    assert y.author_identity == x.author_identity == ("gpt-6.2-sol", "low")


def test_inert_live_runtime_exceeds_old_capacity_but_fits_new():
    e = json.loads(EVIDENCE.read_bytes())
    assert e["runtime"]["provider_inference_calls"] == 0
    assert e["runtime"]["packet_bytes"] == 195000
    assert 2000000 < e["runtime"]["combined_estimated_peak_bytes"] < 3000000
    assert all(row["normalized_context_matches"] for row in e["large_previews"])


def test_retained_actual_contexts_match_and_packets_stay_pinned():
    path = ROOT / launch.BUDGET_STORAGE_PROFILE_PATH
    e = json.loads(EVIDENCE.read_bytes())
    if not all(Path(row["session"]).exists() for row in e["contexts"]):
        pytest.skip("retained actual context previews unavailable")
    old = launch.load_profile(ROOT / launch.BUDGET_PROFILE_PATH)
    new = launch.load_profile(path)
    assert (old.max_snapshot_bytes, new.max_snapshot_bytes) == (2000000, 3000000)
    assert old.catalog_sha256 == new.catalog_sha256
    assert old.expected_context_sha256 == new.expected_context_sha256
    assert launch.author_packets(ROOT, old) == launch.author_packets(ROOT, new)
    for row in e["contexts"]:
        receipt = launch.verify(Path(row["session"]), path, row["receipt_sha256"], before_call=True)
        assert receipt["auth_ready"] and receipt["client_context_matches"]
