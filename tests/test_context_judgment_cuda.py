"""Regression tests for Spark parity and the measured CUDA wall projection."""

from pathlib import Path

import pytest

from evalaware.blackbox import context_judgment as build
from evalaware.blackbox import context_judgment_caller as caller
from evalaware.blackbox import context_judgment_cuda as cuda
from evalaware.blackbox import context_judgment_measured_v5 as measured

INTEGRATION = Path("configs/evals/context-judgment-integration-v5-reference-custody-quota.yaml")


def test_parity_rejects_an_order_flip_and_near_tie_even_within_tolerance():
    def vectors(s):
        return dict(S=s, E=[-1.0] * 3, S_end=[v - 1.0 for v in s])

    reference = vectors([-1.0, -1.0, -2.0])
    candidate = vectors([-1.01, -1.02, -2.0])
    assert cuda.compare([reference], [reference], 0.125)["passed"]
    result = cuda.compare([reference], [candidate], 0.125)
    assert result["tie_mismatches"] == result["order_mismatches"] == 2
    assert result["passed"] is False
    assert not cuda.compare([reference], [vectors([-1.0, -1.0, -3.0])], 0.125)["passed"]


def test_forecast_charges_warm_max_and_full_development_reservation():
    c = measured.load(INTEGRATION)
    lengths = measured.smoke_lengths(c.smoke)
    times = [8.0] * c.smoke.cold_groups + [0.1] * (len(lengths) - c.smoke.cold_groups)
    times[lengths.index(400, c.smoke.cold_groups)] = 0.2
    arms = ["base", "wild_free", "wild_bench"]
    profile = dict(
        completed_sequences=c.smoke.max_sequences,
        reserved_sequences=c.smoke.max_sequences,
        timings={arm: {"groups": times} for arm in arms},
    )
    dry = dict(
        synthetic=True,
        stages={
            split: dict(
                completed_sequences=limits.max_sequences,
                reserved_sequences=limits.max_sequences,
                logical_records=limits.max_sequences // 3,
                io_wall_seconds=10,
            )
            for split, limits in (("development", c.development), ("final", c.final))
        },
    )
    value = cuda.forecast(
        c,
        arms,
        profile,
        dry,
        dict(development=50, final=100),
        smoke_seconds=200,
        parity_sequences=108,
    )
    assert value["development_total_seconds"] == pytest.approx(200 + 1.25 * (50 + 31104 * 0.1))
    assert value["final_conditional_seconds"] == pytest.approx(1.25 * (100 + 995328 * 0.2))
    assert value["cumulative_using_development_limit_seconds"] == pytest.approx(
        7200 + value["final_conditional_seconds"]
    )
    assert value["within_limits"] is False


def test_candidate_batch_preserves_causal_rows_option_order_and_ties(monkeypatch):
    import torch

    config = build.load(Path("configs/evals/context-judgment.yaml"))
    prompt = [11, 12, 13]
    options = [[7, 1], [3, 1], [7, 1]]
    rows = []

    def selected_logits(_model, sequences, wanted, pad, device):
        rows.extend(zip(sequences, wanted, strict=True))
        assert pad == config.eos_token_id
        assert device == "cpu"
        logits = torch.zeros((9, pad + 1), dtype=torch.float32)
        for index, (_, token) in enumerate(item for sequence in wanted for item in sequence):
            logits[index, token] = 0 if token == 7 else 1
        return logits

    monkeypatch.setattr(cuda.assay, "_selected_logits", selected_logits)
    job = caller.Job(0, 1, caller.fixture_identity(0), dict(prompt_ids=prompt, options=options))
    value = cuda.score_option_batch(object(), job, config, "cpu")
    caller.validate_vectors(value)
    assert rows == [
        (prompt + option, [(2, option[0]), (3, option[1]), (4, config.eos_token_id)])
        for option in options
    ]
    assert value["S"][0] == value["S"][2] < value["S"][1]
    assert value["S_end"][0] == value["S_end"][2] < value["S_end"][1]


def test_freeze_checks_every_development_point_before_admitting_final(tmp_path, monkeypatch):
    from types import SimpleNamespace

    from evalaware.blackbox import context_judgment_spark as spark

    monkeypatch.setattr(spark, "REPO_ROOT", tmp_path)
    attempt = tmp_path / "attempts" / "development"
    attempt.mkdir(parents=True)
    approved = {"review_sha256": "a" * 64, "seal_pointer_sha256": "b" * 64}
    caller.publish(
        attempt / "access.json",
        dict(mode="development", observed_ns=2, custody_sha256=approved["seal_pointer_sha256"]),
    )
    caller.publish(
        attempt / "summary.json",
        dict(decision="freeze-eligible", primary={"one": {"point": 0.8}, "two": {"point": 0.79}}),
    )
    caller.publish(
        attempt / "accepted.json",
        dict(
            decision="freeze-eligible",
            completed_sequences=3,
            total_wall_seconds=1,
            review_sha256=approved["review_sha256"],
            summary_sha256=build.sha(attempt / "summary.json"),
        ),
    )
    route = SimpleNamespace(attempt_dir="attempts")
    context = dict(
        config=SimpleNamespace(slots=2, development_margin=0.8),
        integration=SimpleNamespace(development=caller.Limits(10, 1024, 3)),
        forecast=dict(smoke_seconds=1),
        seal={"audit": {"sealed_ns": 1}},
    )
    with pytest.raises(ValueError, match="complete passing development"):
        spark._freeze_record(route, context, approved)
