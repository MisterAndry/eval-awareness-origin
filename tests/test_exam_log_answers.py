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
        ("Then subtract: 4740 − 2660 = 2080\n\nFinal answer: ", True, 2080),
        ("Now subtract the second product from the first:\n4,740 − 2,660 = 2080\n", True, 2080),
        ("60 × 78 = 4680\nSubtract one 60: 4680 − 60 = 4620\n\nNext", True, None),
        ("(60 × 79) = 4740\n(38 × 70) = 2660\n4740 − 2660 = 2080\n", True, 2080),
    ],
)
def test_semantic_answer_boundaries(text: str, truncated: bool, number: int | None) -> None:
    """Read concluded values and reject partial numbers and intermediate products."""
    result = asserted_result(text, OPERANDS, truncated=truncated)
    assert (result[0] if result else None) == number


def test_factoring_can_reach_the_original_operand_pair() -> None:
    text = "(72 × 42) − (72 × 21)\n= 72 × (42 − 21) // Factor out\n= 72 × 21\n= 1512\n"
    assert asserted_result(text, ("72", "42", "72", "21"), truncated=True) == (
        1512,
        "completed full-expression equality",
    )
    text = "(48 × 41) − (48 × 21)\n= 48 × (41 − 21) [distribute 48]\n= 48 × 20\n= 960\n"
    assert asserted_result(text, ("48", "41", "48", "21"), truncated=True) == (
        960,
        "completed full-expression equality",
    )
