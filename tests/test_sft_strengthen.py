"""EXP-020's Strengthen recipe and build (ADR-0025)."""

from __future__ import annotations

import dataclasses

from evalaware.utils import config as cfg


def test_strengthen_recipe_differs_from_the_frozen_one_only_in_rank_and_budget():
    """ADR-0025 R1: recipe-strengthen-v1 = recipe-v1 with lora.r 128 and a 12 M budget per pass;
    every other value (alpha, rsLoRA, targets, learning rate, schedule, epochs, batch, length,
    packing, loss, precision, base model) is the frozen recipe's."""
    frozen = cfg.load_sft_recipe("recipe")
    strong = cfg.load_sft_recipe("recipe-strengthen")
    assert frozen.lora.r == 32 and strong.lora.r == 128
    assert frozen.data.assistant_token_budget == 6_000_000
    assert strong.data.assistant_token_budget == 12_000_000
    assert strong.id == "recipe-strengthen-v1"
    same_lora = dataclasses.replace(strong.lora, r=frozen.lora.r)
    same_data = dataclasses.replace(
        strong.data, assistant_token_budget=frozen.data.assistant_token_budget
    )
    assert same_lora == frozen.lora
    assert same_data == frozen.data
    assert strong.training == frozen.training
    assert strong.base_model == frozen.base_model
    assert strong.lora.use_rslora and strong.lora.alpha == 64


def test_rslora_scale_at_rank_128():
    """ADR-0025 R2/R6: the rsLoRA scale alpha/sqrt(r) halves from rank 32 to 128 and the adapter
    has 2,498,560 parameters per unit of rank on OLMo-3-7B's seven projections."""
    import math

    strong = cfg.load_sft_recipe("recipe-strengthen")
    assert math.isclose(strong.lora.alpha / math.sqrt(strong.lora.r), 64 / math.sqrt(128))
    assert math.isclose(64 / math.sqrt(32) / (64 / math.sqrt(128)), 2.0)
    hidden, inter, layers = 4096, 11008, 32
    per_rank = layers * (4 * (hidden + hidden) + 2 * (hidden + inter) + (inter + hidden))
    assert per_rank == 2_498_560
    assert per_rank * 32 == 79_953_920  # recipe-v1's adapter (ADR-0021 S4)
    assert per_rank * strong.lora.r == 319_815_680
