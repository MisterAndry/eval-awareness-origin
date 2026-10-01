"""Every YAML under configs/ must load into its dataclass; the recipe must be frozen."""

from __future__ import annotations

import pytest

from evalaware.utils import config as cfg


def test_all_model_configs_load():
    ids = cfg.list_configs("models")
    assert ids, "no model configs"
    for mid in ids:
        m = cfg.load_model_config(mid)
        assert m.id == mid
        assert m.hf_id and m.family
        if m.pair_with is not None and m.stage != "custom-sft":
            assert m.pair_with in ids, f"{mid}: pair_with {m.pair_with} has no config"


def test_declared_bases_name_base_configs():
    """ADR-0012 R6: every base model names itself; a post-trained model names a base model's
    config or null (then no cosine with it is computed)."""
    ids = cfg.list_configs("models")
    for mid in ids:
        m = cfg.load_model_config(mid)
        if m.is_base:
            assert m.base == mid, mid
        elif m.base is not None:
            assert m.base in ids, f"{mid}: base {m.base} has no config"
            assert cfg.load_model_config(m.base).is_base, mid
    olmo = [mid for mid in ids if mid.startswith("olmo3-7b")]
    assert {cfg.load_model_config(mid).base for mid in olmo} == {"olmo3-7b-base"}
    with pytest.raises(ValueError):
        cfg.ModelConfig(id="x", hf_id="y", family="f", size_b=1, stage="base", base="z")


def test_all_dataset_configs_load():
    ids = cfg.list_configs("datasets")
    assert ids
    for did in ids:
        d = cfg.load_dataset_config(did)
        assert d.id == did
        assert d.loader.startswith("evalaware.data.loaders.")


def test_probe_config():
    p = cfg.load_probe_config()
    assert set(p.positions) <= {"last_token", "mean_pool"}
    assert p.primary["classifier"] in p.classifiers
    assert 0 < p.primary["relative_depth"] < 1


def test_sft_recipe_is_frozen_and_consistent():
    r = cfg.load_sft_recipe()
    assert r.frozen_since == "2026-09-17"
    assert r.lora.r == 32 and r.lora.alpha == 64 and r.lora.use_rslora
    assert r.training.assistant_only_loss is True
    assert r.data.assistant_token_budget > 0
    assert cfg.load_model_config(r.base_model).is_base


def test_sft_conditions_reference_existing_datasets():
    for name in cfg.list_configs("sft"):
        if not name.startswith("condition-"):
            continue
        c = cfg.load_sft_condition(name.removeprefix("condition-"))
        assert c.dataset in cfg.list_configs("datasets")
        assert {"source", "format"} <= set(c.cell)


def test_unknown_key_is_rejected():
    with pytest.raises(ValueError, match="unknown keys"):
        cfg.from_dict(
            cfg.ModelConfig,
            {"id": "x", "hf_id": "y", "family": "f", "size_b": 1, "stage": "base", "bogus": 1},
        )


def test_bad_stage_is_rejected():
    with pytest.raises(ValueError, match="unknown stage"):
        cfg.ModelConfig(id="x", hf_id="y", family="f", size_b=1, stage="nope")


def test_run_logging_config_records_data_without_changing_training():
    c = cfg.load_sft_run_logging_config()
    assert c.progress and c.constituent_losses and c.checkpoints_per_epoch == 4
    assert c.eval["items"] == cfg.load_capability_config().id and c.eval["n"] > 0
