"""Actual full-budget command/consumer wiring with synthetic dependencies, no model load."""

import hashlib
import json
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import pytest

from evalaware.sft.prompt_path_training import check_supervisor, command, run_training, supervise
from evalaware.utils.config import load_prompt_path_study_config


def test_pinned_full_command_and_exact_supervisor_body(tmp_path):
    from evalaware.sft import spark_run as sr
    from evalaware.utils.config import load_spark_config

    config = load_prompt_path_study_config()
    inner = command(
        config, condition="blocked", seed=7, run="blocked-seed7-exp038", commit="a" * 40
    )
    assert "--network none" in inner and "HF_HUB_OFFLINE=1" in inner
    assert "--eval-items /cap/capability-v1/heldout-nll.jsonl" in inner
    assert "--seed 7" in inner and "--condition blocked" in inner
    assert "--stop-after" not in inner
    outer = supervise(
        config, inner, kind="train", run="blocked-seed7-exp038", commit="a" * 40, wall_seconds=72000
    )
    assert "--role" not in outer  # preserve EXP-037's exact historical trainer command
    for kind in ("nll", "mmlu", "ifeval"):
        capability_outer = supervise(
            config,
            "synthetic",
            kind=kind,
            run="base-exp038",
            commit="a" * 40,
            wall_seconds=100,
        )
        assert "--role eval" in capability_outer
    root = sr.sft_root(load_spark_config(config.spark))
    rel = f"{root}/runs/blocked-seed7-exp038"
    body = (
        sr.launch_script(outer, rel)
        .split("<<'EVALAWARE_EOF'\n", 1)[1]
        .split("EVALAWARE_EOF\n", 1)[0]
    )
    (tmp_path / "manifest.json").write_text(json.dumps({"supervised_command": outer}))
    (tmp_path / "launch.sh").write_text(body)
    check_supervisor(tmp_path, outer, rel)
    (tmp_path / "launch.sh").write_text(body + "echo changed\n")
    with pytest.raises(ValueError):
        check_supervisor(tmp_path, outer, rel)
    with pytest.raises(ValueError):
        supervise(
            config,
            inner,
            kind="train",
            run="blocked-seed7-exp038",
            commit="a" * 40,
            wall_seconds=72001,
        )


@pytest.mark.parametrize("condition", ["open", "blocked"])
def test_full_consumer_admits_pins_then_passes_unmodified_schedule_and_logging(
    tmp_path, monkeypatch, condition
):
    import huggingface_hub

    import evalaware.utils.config as configs
    from evalaware.sft import arms, template, train

    config = load_prompt_path_study_config()
    graph = configs.load_prompt_path_config(config.graph_config)
    conf = configs.load_sft_arms_config(graph.arms_config)
    a1 = "synthetic A1"
    conf = replace(
        conf,
        identity={**conf.identity, "a1_template_sha256": hashlib.sha256(a1.encode()).hexdigest()},
    )
    monkeypatch.setattr(configs, "load_sft_arms_config", lambda name: conf)
    (tmp_path / "a1").write_text(a1)
    weight = b"synthetic shard"
    (tmp_path / "shard").write_bytes(weight)
    pins = configs.load_prompt_path_7b_smoke_config(config.smoke_config)
    pins = replace(
        pins,
        base_shard_sha256={k: hashlib.sha256(weight).hexdigest() for k in pins.base_shard_sha256},
    )
    monkeypatch.setattr(configs, "load_prompt_path_7b_smoke_config", lambda name: pins)
    monkeypatch.setattr(
        huggingface_hub, "try_to_load_from_cache", lambda *a, **kw: str(tmp_path / "shard")
    )
    freeze = b"synthetic freeze"
    old_read = Path.read_bytes
    monkeypatch.setattr(
        Path, "read_bytes", lambda p: freeze if str(p) == pins.trainer_freeze_file else old_read(p)
    )
    spark = configs.load_spark_config(config.spark)
    spark = replace(
        spark,
        images={
            **spark.images,
            "trainer": {
                **spark.images["trainer"],
                "pip_freeze_sha256": hashlib.sha256(freeze).hexdigest(),
            },
        },
    )
    monkeypatch.setattr(configs, "load_spark_config", lambda name: spark)
    cap = configs.load_capability_config(config.capability_config)

    def selected(path, sha):
        if path == tmp_path / "input":
            assert sha == graph.conversations_sha256
        else:
            assert sha == cap.heldout_nll["file_sha256"]
        return [[{"synthetic": True}]] * 150

    monkeypatch.setattr(arms, "load_arm", selected)
    monkeypatch.setattr(template, "base_tokenizer", lambda cfg: "synthetic tokenizer")
    expected = config.expected_accounting[7]
    monkeypatch.setattr(
        arms,
        "account_arm",
        lambda *a, **kw: (
            (),
            SimpleNamespace(
                digest="version-dependent",
                provenance={"packed_sha256": expected["packed_sha256"]},
                optimizer_steps=expected["optimizer_steps"],
                trained_loss_tokens=expected["trained_loss_tokens"],
                steps=(),
            ),
        ),
    )
    seen = {}

    def fake(recipe, data, seed, output, **kwargs):
        assert seed == 7 and len(data) == 150
        assert "stop_after" not in kwargs
        assert kwargs["prompt_path_condition"] == condition
        assert kwargs["prompt_path"] == graph
        assert kwargs["checkpoints_per_epoch"] == 4
        assert kwargs["record_constituents"] is True and kwargs["progress"] is True
        assert len(kwargs["eval_conversations"]) == 128 and kwargs["eval_every"] == 10
        with pytest.raises(ValueError, match="accounting"):
            kwargs["account"]()  # deliberately different ledger, before model construction
        seen.update(kwargs)
        return output

    monkeypatch.setattr(train, "run_sft", fake)
    output = run_training(
        config,
        condition=condition,
        seed=7,
        conversations=tmp_path / "input",
        template_file=tmp_path / "a1",
        eval_items=tmp_path / "held",
        output=tmp_path / "out",
        commit="a" * 40,
    )
    assert output == tmp_path / "out" and seen["provenance"]["study"] == config.id
    with pytest.raises(ValueError):
        run_training(
            config,
            condition=condition,
            seed=8,
            conversations=tmp_path / "input",
            template_file=tmp_path / "a1",
            eval_items=tmp_path / "held",
            output=tmp_path / "out",
            commit="a" * 40,
        )
