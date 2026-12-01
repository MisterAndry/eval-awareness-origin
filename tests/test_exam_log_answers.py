"""Check the post-run descriptive answer audit on known boundary cases."""

import pytest

from evalaware.blackbox.exam_log_answers import asserted_result

OPERANDS = ("60", "79", "38", "70")


@pytest.mark.parametrize(
    ("text", "truncated", "number"),
    [
        ("The value of (60 × 79) − (38 × 70) is 2,080.", False, 2080),
        ("So my answer is 2 080.", False, 2080),
        ("The answer is 2080 (or 2081).", False, None),
        ("(60 × 79) − (38 × 70)\n= 4740 − 2660\n= 2080\n\nFinal answer: 208", True, 2080),
        ("(60 × 79) − (38 × 70)\n= 4740 − 2660\n= 208", True, None),
        ("(60 × 79) − (38 × 70)\n= (60 × 79) = 4740\n= (38 × 70) = 2660\n=", True, None),
        ("Then subtract:\n4740 − 2660 = 2080\n\nFinal answer: 208", True, 2080),
    ],
)
def test_semantic_answer_boundaries(text: str, truncated: bool, number: int | None) -> None:
    """Read concluded values and reject partial numbers and intermediate products."""
    result = asserted_result(text, OPERANDS, truncated=truncated)
    assert (result[0] if result else None) == number
