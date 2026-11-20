"""Exercise the synthetic-only score and logit comparisons without loading weights."""

import numpy as np
import pytest

from evalaware.blackbox.context_judgment_numerics import (
    _normalizer,
    _order_summary,
    _trace_differences,
)


def test_weak_order_and_top_set_change_are_visible_below_absolute_tolerance():
    s_left = [-1.0, -1.0, -2.0]
    s_right = [-1.0, -1.01, -2.0]
    e = [-3.0, -3.0, -1.0]
    left = dict(S=s_left, E=e, S_end=[s + eos for s, eos in zip(s_left, e, strict=True)])
    right = dict(S=s_right, E=e, S_end=[s + eos for s, eos in zip(s_right, e, strict=True)])
    result = _order_summary([left], [right], 0.125)
    assert not result["passed"]
    assert result["changes"]["S"] == dict(
        top_set=1, order=1, ties=1, exact_pairs_left=1, exact_pairs_right=0
    )
    assert result["changes"]["S_end"]["top_set"] == 0
    assert result["max_abs_top_score"] == {"S": 0.0, "S_end": 0.0, "E": 0.0}


def test_raw_bf16_difference_replays_at_log_softmax_with_matching_embeddings():
    left = np.array([[1.0, -2.0], [1.0, -3.0], [4.0, 2.0]], dtype=np.float32)
    right = left.copy()
    right[0, 0] += 0.25

    def side(logits):
        ids = [0, 1, 0]
        terms = logits[np.arange(3), ids] - _normalizer(logits.astype(np.float64))
        records = {"case.0": dict(ids=ids, terms=terms.astype(np.float32).tolist())}
        hidden = np.zeros((3, 5), dtype=np.float32)
        arrays = {f"case.0.{stage}": hidden for stage in ("embedding", "block_zero", "head_input")}
        arrays["case.0.logits"] = (logits.view(np.uint32) >> 16).astype(np.uint16)
        return records, arrays

    a, arrays_a = side(left)
    b, arrays_b = side(right)
    result = _trace_differences(a, b, arrays_a, arrays_b)
    assert result["changed_rows"] == dict(embedding=0, block_zero=0, head_input=0, logits=1)
    assert result["target_logit_max_abs"] == 0.25
    assert result["log_normalizer_max_abs"] > 0
    assert result["native_vs_fp64_same_logits_max_abs"] < 1e-6
    assert result["native_term_max_abs"] == pytest.approx(
        result["fp64_replay_term_max_abs"], abs=1e-7
    )
