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


def test_strengthen_selection_pins_equal_exp017s_but_candidates_and_budget():
    """ADR-0025 R4: the same exact-fill rule, template, data seed and D8 pins as EXP-017's
    selection; two pooled blocks and the 12 M budget of recipe-strengthen."""
    old = cfg.load_sft_selection_config("select-wildchat-bulk")
    new = cfg.load_sft_selection_config("select-wildchat-strengthen")
    assert new.rewrites() == ["rewrite-wildchat-bulk", "rewrite-wildchat-bulk2"]
    assert new.multi_stage() and not old.multi_stage() and old.rewrites() == [old.rewrite]
    assert new.budget == 12_000_000 == 2 * old.budget
    assert new.recipe == "recipe-strengthen"
    for key in ("max_length", "template", "seed", "d8"):
        assert getattr(new, key) == getattr(old, key)


def test_strengthen_stage2_config_is_exp017s_version_with_one_contrast():
    """EXP-020's runner config: EXP-017's measurement version, Γ1 alone (m = 1), wild_free only,
    the next rung as the weak branch, the second Spark, EXP-017's base as the reference."""
    from evalaware.probes import stage2 as s2
    from evalaware.utils.paths import REPO_ROOT

    old = s2.load_stage2_config(REPO_ROOT / "configs/probe/stage2-wildchat.yaml")
    new = s2.load_stage2_config(REPO_ROOT / "configs/probe/stage2-strengthen.yaml")
    for key in ("fit_dataset", "confirmation_dataset", "probe_config", "paired_config",
                "base_model", "reproduction"):  # fmt: skip
        assert getattr(new, key) == getattr(old, key)
    assert new.primary_contrasts() == {"gamma1": ("wild_free", "base")}
    assert old.primary_contrasts() == dict(s2.GAMMA)
    assert new.trained_arms == ["wild_free"] and new.weak_branch == "B-next-rung"
    assert new.spark == "dgx-spark-b" and new.capability == {"root": "EXP-020/capability",
                                                              "tag": "exp020"}  # fmt: skip
    assert new.adapter_ids.format(arm="wild-free", seed=0) == "olmo3-7b-exp020-wild-free-seed0"
    assert new.adapter_ids.format(arm="wild-free", seed=0) != old.adapter_ids.format(
        arm="wild-free", seed=0
    )
    assert (REPO_ROOT / new.reference["checkpoints"]).exists()
