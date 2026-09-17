"""SFT condition construction: identical assistant-token budgets across conditions.

Contract: docs/methods/sft-recipe.md ("Data budget") and docs/methods/datasets.md section 4.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import Any, TypeVar

import numpy as np

from evalaware.utils.config import SFTCondition, SFTRecipe

T = TypeVar("T")
Messages = list[dict[str, str]]


@dataclass
class BudgetReport:
    budget: int
    used_tokens: int
    n_examples: int
    n_candidates: int
    seed: int


def count_assistant_tokens(messages: Messages, tokenize: Callable[[str], Sequence[Any]]) -> int:
    """Number of tokens in assistant turns only (the tokens the loss is computed on)."""
    return sum(len(tokenize(m["content"])) for m in messages if m.get("role") == "assistant")


def subsample_to_token_budget(
    examples: Sequence[T],
    token_count: Callable[[T], int],
    budget: int,
    *,
    seed: int = 0,
) -> tuple[list[T], BudgetReport]:
    """Shuffle with the seed and take examples in order until the assistant-token budget is reached.

    Examples that would overshoot the budget are skipped (not truncated), so the used total is
    <= budget. The same seed on the same candidate list gives the same subsample. All SFT
    conditions call this with the same budget; the number of examples then differs by source.
    """
    if budget <= 0:
        raise ValueError("budget must be positive")
    rng = np.random.default_rng(seed)
    order = rng.permutation(len(examples))
    chosen: list[T] = []
    used = 0
    for i in order:
        n = token_count(examples[i])
        if n <= 0:
            continue
        if used + n > budget:
            continue
        chosen.append(examples[i])
        used += n
        if used == budget:
            break
    return chosen, BudgetReport(budget, used, len(chosen), len(examples), seed)


def build_condition_dataset(condition: SFTCondition, recipe: SFTRecipe, seed: int) -> Any:
    """Load the condition's source, apply the recipe-wide filters and the token budget, and return a
    Hugging Face Dataset in the conversational `{"messages": [...]}` format that TRL consumes.

    Steps (to implement in Stage 2): load via evalaware.data.loaders.load(condition.dataset);
    filter language/turns/toxicity exactly as recipe.data and condition.filters say; optionally
    apply the Stage 3 rewrite (condition.rewrite); tokenize with the base model's tokenizer;
    subsample_to_token_budget(...); attach the eval-likeness score per example
    (docs/methods/datasets.md section 6); return the Dataset plus a BudgetReport for the README.
    """
    raise NotImplementedError("Stage 2: implement together with evalaware.sft.train.run_sft")
