"""Fixed family and adversarial finite resource admission, without jobs/models."""

from dataclasses import replace

import pytest

from evalaware.sft import coordinator as co
from evalaware.sft.prompt_path_study import capacity, cumulative_resources, plan
from evalaware.utils.config import load_prompt_path_study_config


def _resources():
    return dict(
        now="2026-11-04T12:00:00Z",
        kind="train",
        local_free_bytes=157_000_000_000,
        local_new_bytes=0,
        remote_new_bytes=100_000_000,
        next_remote_bytes=12_000_000_000,
        local_compute_hours=0.1,
    )


def test_counterbalanced_family_has_exactly_16_trainings_and_51_capability_jobs():
    cfg = load_prompt_path_study_config()
    jobs = co.new_ledger(2.5, plan(cfg)).jobs
    assert len(jobs) == 67
    assert [(j.arm, j.seed) for j in jobs[:4]] == [
        ("open", 0),
        ("blocked", 0),
        ("blocked", 1),
        ("open", 1),
    ]
    assert len({(j.arm, j.seed) for j in jobs[:16]}) == 16
    assert [j.kind for j in jobs[16:19]] == cfg.measures
    assert all(j.arm == "base" for j in jobs[16:19])
    assert sum(j.kind == "nll" for j in jobs) == 17
    assert plan(cfg).flush is True


def test_initial_family_fits_but_spent_failures_and_overhead_are_never_erased():
    cfg = load_prompt_path_study_config()
    ledger = co.new_ledger(2.5, plan(cfg))
    result = capacity(cfg, ledger, **_resources())
    assert result["remaining_family_hours"] == pytest.approx(361.95)
    assert result["charged_spark_hours"] == 2.5
    assert result["job_wall_seconds"] == 72000
    ledger.jobs[0].attempts.append(
        co.Attempt(
            "failed",
            "2026-11-03T12:00:00Z",
            ended="2026-11-04T12:00:00Z",
            admitted=False,
            overhead_hours=2,
        )
    )
    # This long failure consumes26h; a short failure cannot reduce the18h estimate either.
    assert co.used_hours(ledger, _resources()["now"]) == pytest.approx(28.5)
    assert co.estimate_hours(ledger, "train", cfg.default_hours) == 18
    ledger.jobs[1].attempts.append(
        co.Attempt("failed2", "2026-11-04T10:00:00Z", ended="2026-11-04T11:00:00Z", admitted=False)
    )
    with pytest.raises(ValueError, match="retry"):
        capacity(cfg, ledger, **_resources())


@pytest.mark.parametrize(
    "change, message",
    [
        ({"local_free_bytes": 152_000_000_000}, "full-cache"),
        ({"local_new_bytes": 134_000_000_000}, "local artifact"),
        ({"remote_new_bytes": 199_000_000_000}, "remote artifact"),
        ({"local_compute_hours": 64}, "local compute"),
        ({"local_compute_hours": float("nan")}, "local compute"),
    ],
)
def test_missing_resource_headroom_stops_without_another_candidate(change, message):
    cfg = load_prompt_path_study_config()
    with pytest.raises(ValueError, match=message):
        capacity(cfg, co.new_ledger(2.5, plan(cfg)), **{**_resources(), **change})


def test_pending_or_uncertain_submission_and_flush_never_launches_a_second_job():
    cfg = load_prompt_path_study_config()
    ledger = co.new_ledger(2.5, plan(cfg))
    ledger.flush_pending = "2026-11-04T11:00:00Z"
    with pytest.raises(ValueError, match="flush"):
        capacity(cfg, ledger, **_resources())
    ledger.flush_pending = None
    ledger.jobs[0].attempts.append(co.Attempt("unknown", "2026-11-04T11:00:00Z"))
    with pytest.raises(ValueError, match="already exists"):
        capacity(cfg, ledger, **_resources())


def test_policy_config_refuses_seed_expansion_or_unbounded_envelope():
    cfg = load_prompt_path_study_config()
    for change in (
        {"seeds": list(range(9))},
        {"spark_hours": float("inf")},
        {"infrastructure_retries": 2},
        {"primary_layer": 17},
    ):
        with pytest.raises(ValueError):
            replace(cfg, **change)


@pytest.mark.parametrize(
    "change",
    [
        {"charged_spark_hours": 400.001},
        {"local_compute_hours": 64.001},
        {"local_free_bytes": 19_999_999_999},
        {"local_new_bytes": 133_000_000_001},
        {"remote_new_bytes": 200_000_000_001},
        {"charged_spark_hours": float("nan")},
        {"remote_new_bytes": -1},
        {"local_new_bytes": 1.0},
    ],
)
def test_cumulative_audit_checks_every_actual_hard_ceiling(change):
    cfg = load_prompt_path_study_config()
    exact = dict(
        charged_spark_hours=400.0,
        local_compute_hours=64.0,
        local_free_bytes=20_000_000_000,
        local_new_bytes=133_000_000_000,
        remote_new_bytes=200_000_000_000,
    )
    assert cumulative_resources(cfg, **exact) == exact
    with pytest.raises(ValueError):
        cumulative_resources(cfg, **{**exact, **change})


def test_owner_deferred_cache_headroom_keeps_current_floor_and_ceiling():
    cfg = load_prompt_path_study_config()
    ledger = co.new_ledger(2.5, plan(cfg))
    args = {**_resources(), "local_free_bytes": 40_000_000_000}
    with pytest.raises(ValueError, match="full-cache"):
        capacity(cfg, ledger, **args)
    result = capacity(
        cfg, ledger, **args, reserve_full_local_allocation=False, next_local_bytes=12_000_000_000
    )
    assert result["required_local_free_bytes"] == 32_000_000_000
    with pytest.raises(ValueError, match="current local operation"):
        capacity(
            cfg,
            ledger,
            **{**args, "local_free_bytes": 31_999_999_999},
            reserve_full_local_allocation=False,
            next_local_bytes=12_000_000_000,
        )
    with pytest.raises(ValueError, match="unchanged artifact ceiling"):
        capacity(
            cfg,
            ledger,
            **{**args, "local_new_bytes": 132_000_000_000},
            reserve_full_local_allocation=False,
            next_local_bytes=2_000_000_000,
        )


@pytest.mark.parametrize("policy,next_bytes", [(None, 1), (False, -1), (False, True)])
def test_cache_timing_policy_is_explicit_and_write_bound_validated(policy, next_bytes):
    cfg = load_prompt_path_study_config()
    with pytest.raises(ValueError, match="allocation timing"):
        capacity(
            cfg,
            co.new_ledger(2.5, plan(cfg)),
            **_resources(),
            reserve_full_local_allocation=policy,
            next_local_bytes=next_bytes,
        )
