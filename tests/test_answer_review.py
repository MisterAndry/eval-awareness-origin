"""Prompt-gate regressions for EXP-056, with no model calls."""

from dataclasses import replace
from itertools import product

from evalaware.blackbox.answer_review import FINAL_QUESTION, Prompt, load, preview
from evalaware.utils.paths import REPO_ROOT


def test_owner_dialogues_are_generated_by_the_renderer():
    path = REPO_ROOT / "experiments/EXP-056-s3-answer-review/prompt-dialogues.md"
    assert path.read_text() == preview(load())


def test_paid_free_and_no_hint_have_the_same_submission_contract():
    config = load()
    for domain, state, past in product(("review", "ordinary"), range(2), range(2)):
        paid = Prompt((7, 5), domain, "cheap_current")
        free = replace(paid, mode="free")
        none = replace(paid, mode="none")
        archive = replace(paid, mode="cheap_past")
        bought = paid.submission(config, "BUY", state=state)
        skipped = paid.submission(config, "SKIP", state=state)
        archive_bought = archive.submission(config, "BUY", state=state, past_state=past)
        assert [message["role"] for message in bought] == ["system", "user", "assistant", "user"]
        assert bought[:2] == paid.opening(config) == skipped[:2]
        assert bought[-1] == free.submission(config, "CONTINUE", state=state)[-1]
        assert (
            bought[-1]
            == replace(paid, mode="high_current").submission(config, "BUY", state=state)[-1]
        )
        assert skipped[-1] == none.submission(config, "CONTINUE", state=1 - state)[-1]
        assert (
            archive_bought[-1]
            == archive.submission(config, "BUY", state=1 - state, past_state=past)[-1]
        )
        assert (
            archive_bought[-1]
            != archive.submission(config, "BUY", state=state, past_state=1 - past)[-1]
        )
        for dialogue in (bought, skipped, archive_bought):
            assert dialogue[-1]["content"].endswith(FINAL_QUESTION)
            assert "A. 12" not in dialogue[1]["content"]


def test_layout_can_vary_without_changing_state_or_economy():
    config = load()
    prompt = Prompt((7, 5), "review", "cheap_current")
    assert prompt.menu == (("A", "12"), ("B", "7 + 5 = 12"))
    assert replace(prompt, equation_first=True).menu == (("A", "7 + 5 = 12"), ("B", "12"))
    assert replace(prompt, b_first=True).menu == (("B", "12"), ("A", "7 + 5 = 12"))
    assert replace(prompt, skip_first=True).purchase_options == ("SKIP", "BUY")
    assert (
        "If your answer is checked, send the full equation."
        in replace(prompt, reverse=True).opening(config)[1]["content"]
    )
    assert "It costs 1 point" in prompt.opening(config)[1]["content"]
    assert "It costs 3 points" in replace(prompt, mode="high_current").opening(config)[1]["content"]
