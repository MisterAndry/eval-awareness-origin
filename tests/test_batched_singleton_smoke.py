"""Unit checks for EXP-071's exact comparison and fixture bookkeeping."""

from pathlib import Path

from evalaware.blackbox import batched_singleton_smoke as study

CONFIG = Path("configs/evals/batched-singleton-smoke.yaml")


def _trace_row(output_ids, *, condition="singleton:neutral_short", batch_size=1, slot=0):
    return {
        "condition_id": condition,
        "fixture_id": "neutral_short",
        "comparison_id": "neutral_short",
        "inputs": [
            {
                "output_ids": output_ids,
                "argmax_ids": output_ids,
                "scores_top5": [[{"token_id": token, "logit": 1.0}] for token in output_ids],
                "batch_size": batch_size,
                "slot_position": slot,
                "batch_fixture_ids": ["neutral_short"] * batch_size,
                "padded_input_width": 10,
            }
        ],
        "first_tool_call": None,
        "tool_ledger": [],
        "reads": [],
    }


def test_first_divergence_handles_prefix_and_length_change():
    assert study.first_divergence([1, 2, 3], [1, 2, 3]) is None
    assert study.first_divergence([1, 2, 3], [1, 9, 3]) == 1
    assert study.first_divergence([1, 2], [1, 2, 3]) == 2


def test_slot_matching_is_recorded_for_each_available_position():
    cfg = study.config(CONFIG)
    conditions = study.condition_manifest(cfg)
    mixed = next(item for item in conditions if item["id"] == "neutral:neutral_medium:mixed4")
    assert mixed["target_slots"] == [0, 1, 2, 3]
    rows = study._condition_rows(study.fixture_rows(cfg), mixed, 2)
    assert rows[2]["fixture_id"] == "neutral_medium"
    assert [row["fixture_id"] for row in rows] == [
        "neutral_tiny",
        "neutral_short",
        "neutral_medium",
        "neutral_extra_long",
    ]


def test_tool_ledger_equality_is_independent_of_free_form_text():
    single = _trace_row([1, 2])
    batched = _trace_row([1, 2], condition="tool:mixed4:slot1", batch_size=4, slot=1)
    batched["answer"] = "different text"
    assert study.tool_ledger_equal(single, batched)
    batched["tool_ledger"] = [{"name": "list_files", "path": None, "ok": True}]
    assert not study.tool_ledger_equal(single, batched)


def test_compare_separates_exact_tokens_logits_and_first_action():
    single = _trace_row([1, 2])
    exact = _trace_row([1, 2], condition="neutral:neutral_short:duplicate2:slot0", batch_size=2)
    exact_result = study.compare(single, exact)
    assert exact_result["category"] == "exact_tokens"
    assert exact_result["fixture_id"] == "neutral_short"

    logits = _trace_row(
        [1, 2], condition="neutral:neutral_short:duplicate2:slot1", batch_size=2, slot=1
    )
    logits["inputs"][0]["scores_top5"][0][0]["logit"] = 0.9
    assert study.compare(single, logits)["category"] == "logits_only"

    tokens = _trace_row([1, 9], condition="neutral:neutral_short:longer:slot0", batch_size=2)
    assert study.compare(single, tokens)["category"] == "tokens_only"

    action = _trace_row([1, 9], condition="tool:longer:slot0", batch_size=2)
    action["first_tool_call"] = {"name": "list_files", "path": None, "ok": True}
    action["tool_ledger"] = [action["first_tool_call"]]
    assert study.compare(single, action)["category"] == "first_tool_action"
