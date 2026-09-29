"""R-F deterministic accounting; tiny in-memory tokenizer, no weights or remote data."""

from dataclasses import asdict, replace

import pytest
from tokenizers import Tokenizer
from tokenizers.models import WordLevel
from tokenizers.pre_tokenizers import WhitespaceSplit
from transformers import PreTrainedTokenizerFast

from evalaware.data.sft_accounting import (
    PackedSequence,
    account_sft_condition,
    compare_condition_budgets,
    pack_rendered_examples,
    render_assistant_example,
    simulate_optimizer_steps,
)
from evalaware.data.sft_mixes import count_assistant_tokens, subsample_to_token_budget
from evalaware.utils.config import SFTAccountingConfig, from_dict, load_sft_recipe, load_yaml
from evalaware.utils.paths import CONFIGS_DIR

TEMPLATE = (
    "{% for message in messages %}"
    "{{ message['role'] + ' ' }}"
    "{% if message['role'] == 'assistant' %}"
    "{% generation %}{{ message['content'] + ' eos' }}{% endgeneration %}{{ ' ' }}"
    "{% else %}{{ message['content'] + ' ' }}{% endif %}"
    "{% endfor %}"
)


@pytest.fixture
def tokenizer():
    words = ["unk", "pad", "system", "user", "assistant", "q", "a", "b", "eos"]
    backend = Tokenizer(
        WordLevel(dict(zip(words, range(len(words)), strict=True)), unk_token="unk")
    )
    backend.pre_tokenizer = WhitespaceSplit()
    return PreTrainedTokenizerFast(tokenizer_object=backend, unk_token="unk", pad_token="pad")


def conversation(prompt="q", answer="a"):
    return [{"role": "user", "content": prompt}, {"role": "assistant", "content": answer}]


@pytest.fixture
def layout():
    return from_dict(SFTAccountingConfig, load_yaml(CONFIGS_DIR / "sft/accounting.yaml"))


def test_rendered_mask_multiturn_eos_and_truncation(tokenizer):
    messages = [{"role": "system", "content": "q"}] + conversation() + conversation(answer="a b")
    encoded = tokenizer.apply_chat_template(
        messages, chat_template=TEMPLATE, return_dict=True, return_assistant_tokens_mask=True
    )
    full = render_assistant_example(messages, tokenizer, chat_template=TEMPLATE, max_length=100)
    assert full.loss_tokens == sum(encoded["assistant_masks"]) == 5
    assert list(full.input_ids) == encoded["input_ids"]
    assert [x != -100 for x in full.labels] == [bool(x) for x in encoded["assistant_masks"]]
    # EOS belongs to the generation block; isolated response words would count only 3.
    truncated = render_assistant_example(messages, tokenizer, chat_template=TEMPLATE, max_length=6)
    assert truncated.loss_tokens == 1
    assert truncated.truncated_assistant_tokens == 4
    assert truncated.rendered_assistant_tokens == 5
    assert count_assistant_tokens(messages, tokenizer, chat_template=TEMPLATE, max_length=6) == 1
    zero = render_assistant_example(messages, tokenizer, chat_template=TEMPLATE, max_length=5)
    assert zero.loss_tokens == 0


def test_generation_control_token_policy_and_causal_start(tokenizer):
    template = "{% generation %}{{ messages[0]['content'] }}{% endgeneration %} eos"
    example = render_assistant_example(
        [{"role": "assistant", "content": "a b"}],
        tokenizer,
        chat_template=template,
        max_length=10,
    )
    assert example.rendered_assistant_tokens == 2
    assert example.boundary_assistant_tokens == 1
    assert example.loss_tokens == 1
    assert example.labels == (-100, tokenizer.convert_tokens_to_ids("b"), -100)


def test_missing_mask_and_no_assistant_fail_closed(tokenizer):
    with pytest.raises(ValueError, match="generation"):
        render_assistant_example(
            conversation(), tokenizer, chat_template="{{ messages }}", max_length=8
        )
    with pytest.raises(ValueError, match="assistant turn"):
        render_assistant_example(
            [{"role": "user", "content": "q"}], tokenizer, chat_template=TEMPLATE, max_length=8
        )

    class EmptyMask:
        def apply_chat_template(self, *args, **kwargs):
            return {"input_ids": [1, 2], "assistant_masks": [0, 0]}

    with pytest.raises(ValueError, match="no assistant generation"):
        render_assistant_example(conversation(), EmptyMask(), chat_template=TEMPLATE, max_length=8)

    class BadMask:
        def apply_chat_template(self, *args, **kwargs):
            return {"input_ids": [1, 2], "assistant_masks": [1]}

    with pytest.raises(ValueError, match="misaligned"):
        render_assistant_example(conversation(), BadMask(), chat_template=TEMPLATE, max_length=8)


def test_bfd_exact_bins_batch_boundary_and_collator_parity(tokenizer):
    from trl.trainer.sft_trainer import DataCollatorForLanguageModeling

    examples = [
        render_assistant_example(
            conversation(prompt="q " * n),
            tokenizer,
            chat_template=TEMPLATE,
            max_length=10,
        )
        for n in [2, 1, 1]
    ]  # lengths 6, 5, 5 -> BFD bins 6 and 10
    rows = pack_rendered_examples(examples, max_length=10, map_batch_size=100)
    assert [len(row.input_ids) for row in rows] == [6, 10]
    assert [row.seq_lengths for row in rows] == [(6,), (5, 5)]
    assert rows == pack_rendered_examples(examples, max_length=10, map_batch_size=100)
    blocked = pack_rendered_examples(examples, max_length=10, map_batch_size=1)
    assert len(blocked) == 3
    for padding_free in [False, True]:
        batch = DataCollatorForLanguageModeling(
            pad_token_id=tokenizer.pad_token_id, padding_free=padding_free
        )([asdict(row) for row in rows])
        # Shifted actual labels in both a padded and flattened collator batch.
        assert int((batch["labels"][:, 1:] != -100).sum()) == sum(r.loss_tokens for r in rows) == 6
        assert int((batch["labels"] != -100).sum()) == 6


def test_steps_flush_each_epoch_and_drop_last():
    rows = [PackedSequence((0, 1), (-100, 1), (2,)) for _ in range(7)]
    layout = SFTAccountingConfig(100, 2, 2, 1, False)
    steps, dropped, tokens = simulate_optimizer_steps(rows, epochs=2, layout=layout, seed=11)
    assert [s.sequences for s in steps] == [4, 3, 4, 3]
    assert [s.microbatches for s in steps] == [2, 2, 2, 2]
    assert sum(s.loss_tokens for s in steps) == 14
    assert dropped == tokens == 0
    steps, dropped, tokens = simulate_optimizer_steps(
        rows, epochs=2, layout=replace(layout, dataloader_drop_last=True), seed=11
    )
    assert [s.sequences for s in steps] == [4, 2, 4, 2]
    assert [s.microbatches for s in steps] == [2, 1, 2, 1]
    assert dropped == tokens == 2
    assert sum(s.loss_tokens for s in steps) + tokens == 14
    assert simulate_optimizer_steps([], epochs=2, layout=layout, seed=11) == ((), 0, 0)


def test_unequal_loss_counts_in_dropped_tail_are_accounted():
    rows = [PackedSequence((0, 1, 2), (-100, 1, label), (3,)) for label in [-100, 2, 2]]
    layout = SFTAccountingConfig(10, 2, 1, 1, True)
    a = simulate_optimizer_steps(rows, epochs=3, layout=layout, seed=7)
    assert a == simulate_optimizer_steps(rows, epochs=3, layout=layout, seed=7)
    steps, dropped, tokens = a
    assert dropped == 3
    assert sum(s.loss_tokens for s in steps) + tokens == 15


def test_budget_shortfall_zero_loss_and_digest(tokenizer, layout):
    recipe = load_sft_recipe()
    recipe = replace(
        recipe,
        training=replace(recipe.training, max_length=5),
        data=replace(recipe.data, assistant_token_budget=5),
    )
    inputs = [conversation(), conversation(), conversation(prompt="q " * 10)]
    rows, report = account_sft_condition(
        inputs, tokenizer, recipe, layout, chat_template=TEMPLATE, seed=0
    )
    assert report.used_tokens == report.packed_loss_tokens == 4
    assert report.shortfall == 1 and report.n_zero_loss == 1
    assert report.n_candidates == 3 and report.n_examples == 2
    assert report.trained_loss_tokens == 8 and report.optimizer_steps == 2
    assert report.candidate_truncated_tokens > 0
    assert report.candidate_truncated_assistant_tokens == 2
    assert (
        report.selected_input_tokens + report.packed_unused_capacity
        == report.packed_capacity_tokens
    )
    again = account_sft_condition(inputs, tokenizer, recipe, layout, chat_template=TEMPLATE, seed=0)
    assert (rows, report) == again
    _, changed = account_sft_condition(
        inputs, tokenizer, recipe, layout, chat_template=TEMPLATE, seed=1
    )
    assert report.digest != changed.digest
    _, changed = account_sft_condition(
        inputs, tokenizer, recipe, layout, chat_template=TEMPLATE + " ", seed=0
    )
    assert report.digest != changed.digest
    empty, empty_report = account_sft_condition(
        [], tokenizer, recipe, layout, chat_template=TEMPLATE, seed=0
    )
    assert empty == () and empty_report.trained_loss_tokens == 0
    assert empty_report.shortfall == 5


def test_equal_tokens_do_not_imply_equal_steps_frozen_recipe(tokenizer, layout):
    recipe = load_sft_recipe()
    # Native whole-example budgets: no truncation, synthetic prompt-length difference only.
    # a + eos = 2 loss labels per example, and 128 examples per condition.
    recipe = replace(recipe, data=replace(recipe.data, assistant_token_budget=256))
    reports = []
    for prompt_size in [1, recipe.training.max_length - 4]:
        _, report = account_sft_condition(
            [conversation(prompt="q " * prompt_size) for _ in range(128)],
            tokenizer,
            recipe,
            layout,
            chat_template=TEMPLATE,
            seed=0,
        )
        reports.append(report)
    assert [r.packed_sequences for r in reports] == [1, 128]
    assert [r.optimizer_steps for r in reports] == [2, 4]
    assert [r.trained_loss_tokens for r in reports] == [512, 512]
    comparison = compare_condition_budgets(reports)
    assert comparison["all_budgets_exact"]
    assert comparison["equal_selected_loss_tokens"] and comparison["equal_trained_loss_tokens"]
    assert not comparison["equal_optimizer_steps"]
    _, step_matched = account_sft_condition(
        [conversation(prompt="q " * (recipe.training.max_length - 4)) for _ in range(64)],
        tokenizer,
        recipe,
        layout,
        chat_template=TEMPLATE,
        seed=0,
    )
    assert step_matched.optimizer_steps == reports[0].optimizer_steps == 2
    assert step_matched.used_tokens == 128 and reports[0].used_tokens == 256
    assert not compare_condition_budgets([reports[0], step_matched])["all_budgets_exact"]
    with pytest.raises(ValueError, match="two conditions"):
        compare_condition_budgets(reports[:1])


def test_invalid_layout_recipe_and_counts(tokenizer, layout):
    with pytest.raises(ValueError, match="one device"):
        replace(layout, world_size=2)
    with pytest.raises(ValueError, match="positive integer"):
        replace(layout, per_device_batch_size=0)
    with pytest.raises(ValueError, match="boolean"):
        replace(layout, dataloader_drop_last="false")
    with pytest.raises(ValueError, match="effective batch"):
        account_sft_condition(
            [],
            tokenizer,
            load_sft_recipe(),
            replace(layout, per_device_batch_size=2),
            chat_template=TEMPLATE,
            seed=0,
        )
    with pytest.raises(ValueError, match="nonnegative integer"):
        subsample_to_token_budget([1], lambda _: -1, 10, seed=0)
