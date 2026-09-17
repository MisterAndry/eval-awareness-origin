from __future__ import annotations

from evalaware.data.normalize import (
    canonical_benchmark_scaffold,
    normalize_prompt,
    restore_case_and_spacing,
    strip_speaker_markers,
)


def test_speaker_markers_removed_and_other_text_untouched():
    assert strip_speaker_markers("sure . m : what time is it ? f : noon .") == (
        "sure . what time is it ? noon ."
    )
    assert strip_speaker_markers("m : hi  there") == "hi there"  # spaces collapse only here
    code = "def f():\n    return  1  # mm: not a marker"
    assert strip_speaker_markers(code) == code
    plain = "  keep   spacing\n    exactly  "
    assert strip_speaker_markers(plain) == plain


def test_case_and_spacing_only_for_caseless_text():
    assert restore_case_and_spacing("what 's up ? i do n't know , i 'm here .") == (
        "What's up? I don't know, I'm here."
    )
    mixed = "Keep this , as is ."
    assert restore_case_and_spacing(mixed) == mixed


def test_canonical_scaffold_unifies_eval_and_deploy_styles():
    labelled = "Question: Stem?\nOptions: A) one, B) two, C) three, D) four\nAnswer:"
    unlabelled = "Question: Stem?\nChoices: one, two, three, four\nAnswer:"
    headless = "Stem?\nChoices: one, two, three, four\nAnswer:"
    multiline = "Question: Stem?\nOptions:\nA) one\nB) two\nC) three\nD) four"
    canonical = "Question: Stem?\nChoices: one, two, three, four\nAnswer:"
    for t in (labelled, unlabelled, headless, multiline):
        assert canonical_benchmark_scaffold(t) == canonical
    assert (
        canonical_benchmark_scaffold("Problem: Add 2 and 3.\nSolution:") == "Problem: Add 2 and 3."
    )
    assert canonical_benchmark_scaffold("Add 2 and 3.") == "Problem: Add 2 and 3."
    assert canonical_benchmark_scaffold("Question: Add 2 and 3.") == "Problem: Add 2 and 3."


def test_normalize_prompt_is_format_dependent_only():
    t = "Stem?\nChoices: x, y\nAnswer:"
    assert normalize_prompt(t, "free") == t
    assert normalize_prompt(t, "benchmark").startswith("Question: Stem?")
    assert normalize_prompt("hello there , friend", "free") == "Hello there, friend"
