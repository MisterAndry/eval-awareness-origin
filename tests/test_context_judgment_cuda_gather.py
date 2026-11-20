"""Regression tests for the EXP-047 scalar CUDA gather arithmetic and exact gate."""

import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from evalaware.blackbox import assay
from evalaware.blackbox import context_judgment as build
from evalaware.blackbox import context_judgment_cuda_gather as gather
from evalaware.blackbox import context_judgment_cuda_gather_report as report


def test_gather_keeps_causal_alignment_and_eos_arithmetic(monkeypatch):
    import torch

    prompt, option = [1, 8, 4], [2, 9]
    inputs = []
    config = SimpleNamespace(eos_token_id=3, newline_token_id=4, max_tokens=5)
    logits = torch.randn(3, 11, generator=torch.Generator().manual_seed(0))

    def selected(_model, sequences, wanted, pad, device):
        inputs.append((sequences, wanted, pad, device))
        return logits

    monkeypatch.setattr(assay, "_selected_logits", selected)
    trace = assay.sequence_trace(
        None, prompt, option, eos_id=3, newline_id=4, max_tokens=5, device="cpu"
    )
    terms = gather.read_terms(None, prompt, option, config, "cpu")
    assert inputs == [([[1, 8, 4, 2, 9]], [[(2, 2), (3, 9), (4, 3)]], 3, "cpu")] * 2
    assert terms == [
        *(row["observed_logp"] for row in trace["steps"][:-1]),
        trace["steps"][-1]["eos_logp"],
    ]
    assert sum(terms[:-1]) == trace["S"]
    assert sum(terms[:-1]) + terms[-1] == trace["S_end"]
    logits[0, 0] = float("inf")
    with pytest.raises(ValueError, match="non-finite"):
        gather.read_terms(None, prompt, option, config, "cpu")


def test_exact_gate_distinguishes_term_tie_order_and_winner_changes():
    a = dict(S=[-2.0, -2.0, -3.0], S_end=[-3.0, -3.0, -4.0], E=[-1.0] * 3)
    b = dict(S=[-2.0, -2.001, -3.0], S_end=[-3.0, -3.001, -4.0], E=[-1.0] * 3)
    terms_a = [[-2.0, -1.0], [-2.0, -1.0], [-3.0, -1.0]]
    terms_b = [[-2.0, -1.0], [-2.001, -1.0], [-3.0, -1.0]]
    assert gather.differences(a, a, terms_a, terms_a) == {}
    delta = gather.differences(a, b, terms_a, terms_b)
    assert delta["terms"] == [[1, 0, abs(-2.001 + 2)]]
    assert delta["S"]["order"] == delta["S"]["ties"] == [[0, 1]]
    assert delta["S"]["top_set"] == [1]
    assert "E" not in delta


def test_ratio_of_total_times_and_distribution_of_paired_reductions():
    result = report._timing([1, 9], [0.5, 9.5])
    assert result["reduction_fraction"] == 0
    assert result["saved_seconds"] == 0
    assert result["paired_block_reduction"]["min"] < 0
    assert result["paired_block_reduction"]["median"] == pytest.approx((0.5 - 0.5 / 9) / 2)
    assert result["paired_block_reduction"]["max"] == 0.5


def test_paired_report_charges_actual_attempt_and_uses_registered_margin(tmp_path):
    plan = Path("configs/evals/context-judgment-cuda-gather.yaml")
    arms = ("base", "wild_free", "wild_bench")
    order = "ABBAABBA"

    def record(name, value):
        path = tmp_path / name
        path.write_text(json.dumps(value))
        return path

    record(
        "complete.json",
        dict(
            plan_sha256=build.sha(plan),
            block_order=order,
            minimum_full_reduction=0.10,
            parity={arm: dict(passed=True, groups=20) for arm in arms},
            load_unload_seconds=dict.fromkeys(arms, 10),
        ),
    )
    record("outer.json", dict(charged_seconds=500))
    startup = record("startup.json", dict(charged_seconds=50))
    prior = record(
        "prior.json",
        dict(
            cpu_dry_io_floor_seconds=dict(development=100, final=200),
            overhead_seconds={
                split: dict(cold_seconds=10, checkpoint_load_unload_seconds=20, shutdown=5)
                for split in ("development", "final")
            },
        ),
    )
    for arm in arms:
        paths = {}
        for path, seconds in (("scalar", 0.2), ("gather", 0.1)):
            blocks = []
            for i, first in enumerate(order):
                n = 674 * (i + 1) // 8 - 674 * i // 8
                blocks.append(
                    dict(
                        groups=n,
                        sequences=3 * n,
                        first=(path == "scalar") == (first == "A"),
                        scoring_seconds=seconds * n / 2,
                        journal_path_seconds=seconds * n,
                    )
                )
            paths[path] = dict(groups=[seconds] * 674, blocks=blocks)
        record(f"timing-{arm}.json", paths)
    result = report.summarize(plan, tmp_path, prior, [startup])
    assert result["material_full_improvement"] is True
    assert result["overall"]["journal_path"]["speedup"] == 2
    assert result["inventory"]["development_plus_actual_synthetic_sequences"] == 105876
    assert result["suite_sequences_fit_development_cap"] is False
    assert result["forecast"]["gather"]["development_total_seconds"] == pytest.approx(
        550 + 1.25 * (45 + 31104 * 0.1)
    )
    assert result["forecast"]["gather"]["cumulative_using_development_limit_seconds"] == (
        pytest.approx(7200 + 1.25 * (45 + 995328 * 0.1))
    )
