"""Known-zero-exposure startup controller negatives; no remote/model construction."""

import hashlib
import importlib.util
import io
import json
import subprocess
import tarfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

P = str(
    Path(__file__).resolve().parents[1]
    / "experiments/EXP-039-s3-durable-recovery-smoke/results/v2"
    / "native-operator-v2-deferred-cache.py.txt"
)


def _verified_test_revision(m, original, expected):
    """Resolve a test-only archive after checking all five original tree entries."""
    from evalaware.release.cli import mapped
    from evalaware.release.history import git

    repo = m.REPO_ROOT
    revision = original
    if subprocess.run(
        ["git", "cat-file", "-e", original + "^{commit}"], cwd=repo, stderr=subprocess.DEVNULL
    ).returncode:
        revision = mapped(repo / "docs/paper/commit-map.tsv")[original]
    entries = git(repo, "ls-tree", revision, "--", *m.sr.ARCHIVE_PATHS)
    assert hashlib.sha256(entries).hexdigest() == expected
    return revision


def fixture(tmp_path, monkeypatch):
    from importlib.machinery import SourceFileLoader

    spec = importlib.util.spec_from_file_location(
        "op_under_test", P, loader=SourceFileLoader("op_under_test", P)
    )
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    monkeypatch.setattr(m, "ROOT", tmp_path / "native")
    m.ROOT.mkdir()
    ledger = SimpleNamespace(
        stopped=m.HOLD,
        pending_stop=None,
        flush_pending=None,
        jobs=[SimpleNamespace(key="train:open:0", done=True, attempts=[])],
    )
    r = SimpleNamespace(
        ledger=ledger,
        state={"commit": "4a2d6ba38430bdb318c99e8dad747489dc4a6323", "admitted": {"one": "fixed"}},
        spark=None,
        acc=SimpleNamespace(probe=Mock(return_value=SimpleNamespace())),
        save=Mock(),
    )
    monkeypatch.setattr(m, "Runner", lambda c: r)
    monkeypatch.setattr(m, "verify_prior_startup", lambda *a: None)
    monkeypatch.setattr(m, "ARTIFACTS_DIR", tmp_path)
    (tmp_path / "EXP-038").mkdir()
    monkeypatch.setattr(
        m,
        "source_check",
        lambda: (
            SimpleNamespace(run_name="fixed", prelaunch_budget_seconds=120),
            SimpleNamespace(state_bytes=1),
            SimpleNamespace(),
            {},
        ),
    )
    monkeypatch.setattr(m.sr, "sft_root", lambda s: "fixed")
    monkeypatch.setattr(m, "native_command", lambda *a, **k: ("inner", "outer"))
    return m, r


@pytest.mark.parametrize("case", ["peak", "family", "cumulative", "platform", "source"])
def test_actual_launch_refreshes_complete_admission_before_intent_or_submit(
    tmp_path, monkeypatch, case
):
    m, r = fixture(tmp_path, monkeypatch)
    m.put(
        m.ROOT / "prepared.json",
        {"legacy_admission_sha256": m.digest(r.state["admitted"]), "stage_seconds": 1},
    )
    fresh = Mock(side_effect=ValueError(case + " no longer fits"))
    monkeypatch.setattr(m, "full_admission", fresh)
    drv = Mock()
    monkeypatch.setattr(m, "driver", lambda: drv)
    monkeypatch.setattr(m.sys, "argv", [P, "launch"])
    with pytest.raises(ValueError, match=case):
        m.main()
    assert fresh.call_count == 1
    assert not (m.ROOT / "launch-intent.json").exists()
    drv.start_run.assert_not_called()


def test_actual_prepare_rejects_old_unknown_marker_even_when_memory_is_healthy(
    tmp_path, monkeypatch
):
    m, r = fixture(tmp_path, monkeypatch)
    m.put(m.ROOT / "flush-intent.json", {"time": "old"})
    drv = Mock()
    monkeypatch.setattr(m, "driver", lambda: drv)
    monkeypatch.setattr(m.sys, "argv", [P, "prepare"])
    with pytest.raises(ValueError, match="unknown native flush"):
        m.main()
    assert not (m.ROOT / "prepared.json").exists()
    drv.start_run.assert_not_called()


def test_interrupted_flush_stays_pending_across_new_healthy_probe(tmp_path, monkeypatch):
    m, r = fixture(tmp_path, monkeypatch)
    monkeypatch.setattr(m.sr, "s3_memory_gib", lambda *a: 40)
    r.spark = SimpleNamespace(thresholds={})
    monkeypatch.setattr(m, "free_machine_failures", lambda *a, **k: ["memory"])
    monkeypatch.setattr(m, "memory_only", lambda v: v == ["memory"])
    monkeypatch.setattr(
        m,
        "driver",
        lambda: SimpleNamespace(flush=Mock(side_effect=RuntimeError("lost after mutation"))),
    )
    with pytest.raises(RuntimeError):
        m.require_free_boundary(
            r, SimpleNamespace(run_name="fixed"), SimpleNamespace(state_bytes=1)
        )
    assert r.ledger.flush_pending and (m.ROOT / "flush-intent.json").exists()
    monkeypatch.setattr(m, "free_machine_failures", lambda *a, **k: [])
    with pytest.raises(ValueError, match="unresolved native ledger"):
        m.require_free_boundary(
            r, SimpleNamespace(run_name="fixed"), SimpleNamespace(state_bytes=1)
        )


def test_verified_nothing_done_uses_named_code10_and_records_resolution(tmp_path, monkeypatch):
    m, r = fixture(tmp_path, monkeypatch)
    assert m.FLUSH_NOTHING_DONE == 10
    monkeypatch.setattr(m.sr, "s3_memory_gib", lambda *a: 40)
    r.spark = SimpleNamespace(thresholds={})
    problems = iter([["memory"], []])
    monkeypatch.setattr(m, "free_machine_failures", lambda *a, **k: next(problems))
    monkeypatch.setattr(m, "memory_only", lambda v: v == ["memory"])
    monkeypatch.setattr(
        m, "driver", lambda: SimpleNamespace(flush=Mock(return_value=m.FLUSH_NOTHING_DONE))
    )
    m.require_free_boundary(r, SimpleNamespace(run_name="fixed"), SimpleNamespace(state_bytes=1))
    assert r.ledger.flush_pending is None
    assert json.loads((m.ROOT / "flush-return.json").read_text())["verified"]
    m.check_flush_resolution(r)


def module():
    from importlib.machinery import SourceFileLoader

    spec = importlib.util.spec_from_file_location(
        "actual_v2", P, loader=SourceFileLoader("actual_v2", P)
    )
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_old_receipt_cannot_release_changed_startup_source(monkeypatch):
    m = module()
    monkeypatch.setattr(
        m,
        "REVIEW",
        m.REPO_ROOT / "experiments/EXP-039-s3-durable-recovery-smoke/results/preuse-review-v1.json",
    )
    with pytest.raises(ValueError, match="exact native-only"):
        m.source_check()


@pytest.mark.parametrize(
    "up,code,wrapper,accepted",
    [(0, 1, 0, True), (1, 1, 1, False), (0, 0, 0, False), (0, None, 0, False)],
)
def test_actual_prior_proof_requires_known_end_and_exact_source_checks(
    monkeypatch, up, code, wrapper, accepted
):
    m = module()
    from evalaware.compute.spark import RemoteResult
    from evalaware.utils.config import load_spark_config

    checks = []

    def run(script, **kwargs):
        checks.append(script)
        return RemoteResult(0, "known-pre-model\n", "")

    r = SimpleNamespace(spark=load_spark_config("dgx-spark-b"), acc=SimpleNamespace(run=run))
    monkeypatch.setattr(
        m.sr, "poll_once", lambda *a: ({"up": up, "exit": code, "wrapper": wrapper}, "")
    )
    if accepted:
        cfg = m.load_native_smoke()
        revision = _verified_test_revision(
            m, cfg.prior_code, "58d50e2adb9fb4b58f6b0a069482de96bfe4027051e4bb9c19ca4e7529baa139"
        )

        def read_prior_source(argv, **kwargs):
            assert argv[:2] == ["git", "show"]
            commit, name = argv[2].split(":", 1)
            assert commit == cfg.prior_code
            return subprocess.check_output(["git", "show", revision + ":" + name], **kwargs)

        # Only this offline operator instance sees the mapped object lookup.
        monkeypatch.setattr(m, "subprocess", SimpleNamespace(check_output=read_prior_source))
        m.verify_prior_startup(r, cfg)
        assert (
            len(checks) == 1
            and "watchdog.py" in checks[0]
            and "/native" in checks[0]
            and "sha256sum" in checks[0]
        )
    else:
        with pytest.raises(ValueError, match="prior startup outcome"):
            m.verify_prior_startup(r, m.load_native_smoke())
        assert not checks


def test_control_budget_exhaustion_blocks_new_intent(tmp_path, monkeypatch):
    m, r = fixture(tmp_path, monkeypatch)
    m.put(
        m.ROOT / "prepared.json",
        {"legacy_admission_sha256": m.digest(r.state["admitted"]), "stage_seconds": 1},
    )
    monkeypatch.setattr(m, "full_admission", lambda *a, **k: {"stage_seconds": 121})
    monkeypatch.setattr(m.sys, "argv", [P, "launch"])
    with pytest.raises(ValueError, match="control reserve exhausted"):
        m.main()
    assert not (m.ROOT / "launch-intent.json").exists()


def test_exact_changed_source_config_and_operator_bind_offline_fixture_gate(tmp_path, monkeypatch):
    m = module()
    from dataclasses import asdict

    from evalaware.utils import config

    revision = _verified_test_revision(
        m, m.SOURCE, "de2d4af5e6f6dcf8c9c4072d81ac111fa13046c23135216f87267f76b6b8f743"
    )
    monkeypatch.setattr(m, "SOURCE", revision)
    repo = m.REPO_ROOT
    snapshot = tmp_path / "source"
    snapshot.mkdir()
    archive = subprocess.check_output(
        ["git", "archive", m.SOURCE, "--", *m.sr.ARCHIVE_PATHS], cwd=repo
    )
    with tarfile.open(fileobj=io.BytesIO(archive)) as package:
        package.extractall(snapshot, filter="data")
    git_dir = subprocess.check_output(
        ["git", "rev-parse", "--absolute-git-dir"], cwd=repo, text=True
    ).strip()
    monkeypatch.setenv("GIT_DIR", git_dir)
    monkeypatch.setenv("GIT_WORK_TREE", str(snapshot))
    monkeypatch.setattr(m, "REPO_ROOT", snapshot)
    monkeypatch.setattr(config, "CONFIGS_DIR", snapshot / "configs")
    prefix = m.REPO_ROOT / "experiments/EXP-039-s3-durable-recovery-smoke/results"
    for name in ("startup-stop-v1.json", "v2/prior-startup-proof.json"):
        receipt = prefix / name
        receipt.parent.mkdir(parents=True, exist_ok=True)
        receipt.write_bytes((repo / receipt.relative_to(snapshot)).read_bytes())
    gate = {
        "verdict": "pass",
        "allow_deferred_future_cache_headroom": True,
        "allow_startup_resumption": True,
        "allow_native_smoke": True,
        "source_commit": m.SOURCE,
        "operator_sha256": m.file_sha(Path(m.__file__)),
        "prior_startup_stop_sha256": m.file_sha(prefix / "startup-stop-v1.json"),
        "prior_startup_proof_sha256": m.file_sha(prefix / "v2/prior-startup-proof.json"),
        "native_config_sha256": m.digest(asdict(m.load_native_smoke())),
        "recovery_config_sha256": m.digest(asdict(m.load_recovery_config())),
        "scope": "offline test fixture only; never a release",
    }
    path = tmp_path / "fixture-gate.json"
    path.write_text(json.dumps(gate))
    monkeypatch.setattr(m, "REVIEW", path)
    cfg, _, _, hashes = m.source_check()
    assert len(hashes) >= 314
    assert (
        cfg.prior_budget_seconds
        + cfg.prelaunch_budget_seconds
        + cfg.max_wall_seconds
        + cfg.cleanup_seconds
        + cfg.admission_reserve_seconds
        == 9000
    )
    archived_source = snapshot / "src/evalaware/compute/spark_env.py"
    archived_source.write_bytes(archived_source.read_bytes() + b"\n# changed source\n")
    with pytest.raises(ValueError, match="local native source drift"):
        m.source_check()


@pytest.mark.parametrize(
    "deferred,free,local,accepted",
    [
        (True, 40_000_000_000, 1_000_000_000, True),
        (False, 40_000_000_000, 1_000_000_000, False),
        (True, 20_099_999_999, 1_000_000_000, False),
        (True, 200_000_000_000, 132_950_000_000, False),
    ],
)
def test_native_actual_resource_policy_defers_only_future_allocation(
    tmp_path, monkeypatch, deferred, free, local, accepted
):
    from dataclasses import replace

    from evalaware.compute.spark import ProbeReading, RemoteResult
    from evalaware.sft import coordinator as co
    from evalaware.sft.prompt_path_study import plan
    from evalaware.utils.config import load_prompt_path_study_config, load_spark_config

    m = module()
    monkeypatch.setattr(m, "ROOT", tmp_path / "native")
    monkeypatch.setattr(m, "ARTIFACTS_DIR", tmp_path)
    monkeypatch.setattr(m.sr, "code_archive", lambda _: b"pinned fixture archive")
    monkeypatch.setattr(m.shutil, "disk_usage", lambda p: SimpleNamespace(free=free))
    cfg = m.load_native_smoke()
    op = replace(m.load_recovery_config(), defer_future_cache_headroom=deferred)
    study = load_prompt_path_study_config()
    spark = load_spark_config("dgx-spark-b")
    images = {key: spark.images[key]["image_id"] for key in ("trainer", "eval")}
    raw = "gpu 610.57.04, 39\ndgx_os 7.2.3\nkernel test-kernel\n" + "".join(
        f"image_{key} {value}\n" for key, value in images.items()
    )

    def run(script, **kwargs):
        if "image_trainer" in script:
            return RemoteResult(0, raw, "")
        if "echo exact" in script:
            return RemoteResult(0, "exact\n", "")
        if "du -sb" in script:
            return RemoteResult(0, "1\n1\n1\n1\n1\n", "")
        pytest.fail("unexpected fake transport command")

    acc = SimpleNamespace(
        run=run,
        probe=lambda: ProbeReading(600 * 2**30, 120 * 2**30, 0, 0, 0, (0.1, 0.1, 0.1), "ok"),
    )
    r = SimpleNamespace(
        spark=spark,
        acc=acc,
        ledger=co.new_ledger(2.5, plan(study)),
        state={
            "reference_platform": {
                "driver": "610.57.04",
                "dgx_os": "7.2.3",
                "kernel": "test-kernel",
            },
            "local_compute_hours": 1,
            "admitted": {},
        },
        remote_bytes=lambda: 1_000_000_000,
        local_bytes=lambda: local,
    )
    if accepted:
        receipt = m.full_admission(r, cfg, op, study, {}, charged_stage_seconds=1)
        assert receipt["required_local_free_bytes"] == 20_100_000_000
        assert receipt["deferred_future_cache_headroom"] is True
        assert receipt["future_full_cache_headroom_confirmed"] is False
    else:
        with pytest.raises(ValueError, match="headroom|artifact ceiling"):
            m.full_admission(r, cfg, op, study, {}, charged_stage_seconds=1)
