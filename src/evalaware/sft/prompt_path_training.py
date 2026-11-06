"""EXP-038 full-budget graph consumer and exact training admission (ADR-0040/0041)."""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict
from pathlib import Path
from typing import Any

from evalaware.utils.config import PromptPathStudyConfig


def run_training(
    config: PromptPathStudyConfig,
    *,
    condition: str,
    seed: int,
    conversations: Path,
    template_file: Path,
    eval_items: Path,
    output: Path,
    commit: str,
    recovery_name: str | None = None,
    resume_step: int | None = None,
) -> Path:
    """Train one complete fixed endpoint after content/runtime/accounting admission.

    Uses the production library and unchanged logging/recipe; no partial/best checkpoint.
    Base shard hashes and package freeze are verified before model construction, and
    runtime accounting must match the pre-model deterministic eight-seed receipt.
    """
    import re
    from importlib.metadata import version

    import torch
    from huggingface_hub import try_to_load_from_cache

    from evalaware.sft import arms, template
    from evalaware.sft.train import run_sft
    from evalaware.utils.config import (
        load_capability_config,
        load_chat_template_config,
        load_model_config,
        load_prompt_path_7b_smoke_config,
        load_prompt_path_config,
        load_sft_accounting_config,
        load_sft_arms_config,
        load_sft_recipe,
        load_sft_run_logging_config,
        load_sft_selection_config,
        load_spark_config,
    )

    if output.exists() and resume_step is None:
        raise FileExistsError("training output exists; never silently repeat")
    if condition not in {"open", "blocked"} or seed not in config.seeds:
        raise ValueError("unregistered condition/seed")
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise ValueError("full committed source hash required")
    graph = load_prompt_path_config(config.graph_config)
    recipe = load_sft_recipe(graph.recipe)
    conf = load_sft_arms_config(graph.arms_config)
    pins = load_prompt_path_7b_smoke_config(config.smoke_config)
    spark = load_spark_config(config.spark)
    recording = load_sft_run_logging_config(config.logging)
    cap = load_capability_config(config.capability_config)
    selected = arms.load_arm(conversations, graph.conversations_sha256)
    a1 = template_file.read_text()
    if hashlib.sha256(a1.encode()).hexdigest() != conf.identity["a1_template_sha256"]:
        raise ValueError("template changed")
    freeze = hashlib.sha256(Path(pins.trainer_freeze_file).read_bytes()).hexdigest()
    if freeze != spark.images["trainer"]["pip_freeze_sha256"]:
        raise ValueError("package freeze changed")
    base = load_model_config(recipe.base_model)
    shards = {}
    for name, expected in pins.base_shard_sha256.items():
        local = try_to_load_from_cache(base.hf_id, name, revision=base.revision)
        if not isinstance(local, str):
            raise ValueError("missing base shard; no download")
        with Path(local).open("rb") as stream:
            shards[name] = hashlib.file_digest(stream, "sha256").hexdigest()
        if shards[name] != expected:
            raise ValueError("base shard content changed")
    held = arms.load_arm(eval_items, cap.heldout_nll["file_sha256"])
    held = held[: int(recording.eval["n"])]
    tconf = load_chat_template_config(load_sft_selection_config(conf.selection).template)
    expected = config.expected_accounting[seed]

    def checked_account(*args, **kwargs):
        rows, report = arms.account_arm(*args, **kwargs)
        actual = {
            "step_ledger_sha256": hashlib.sha256(
                json.dumps([asdict(s) for s in report.steps], sort_keys=True).encode()
            ).hexdigest(),
            "packed_sha256": report.provenance["packed_sha256"],
            "optimizer_steps": report.optimizer_steps,
            "trained_loss_tokens": report.trained_loss_tokens,
        }
        if actual != expected:
            raise ValueError("runtime accounting differs before model loading")
        return rows, report

    from evalaware.sft.recovery import load_recovery_config

    recovery = load_recovery_config(recovery_name) if recovery_name is not None else None
    if resume_step is not None and recovery is None:
        raise ValueError("adapter-only continuation is forbidden")
    return run_sft(
        recipe,
        selected,
        seed,
        output,
        tokenizer=template.base_tokenizer(tconf),
        chat_template=a1,
        layout=load_sft_accounting_config(conf.accounting),
        device="cuda",
        provenance={
            "arm": graph.source_arm,
            "config": conf.id,
            "conversations_sha256": graph.conversations_sha256,
            "git_commit": commit,
            "study": config.id,
            "torch": torch.__version__,
            "transformers": version("transformers"),
            "peft": version("peft"),
            "trainer_freeze_sha256": freeze,
            "base_revision": base.revision,
            "base_shard_sha256": shards,
            "template_sha256": conf.identity["a1_template_sha256"],
            "eval_items_sha256": cap.heldout_nll["file_sha256"],
            "logging": recording.id,
        },
        account=checked_account,
        control_ids=tconf.mask["outside"],
        control_rows=0,
        checkpoints_per_epoch=recording.checkpoints_per_epoch,
        eval_conversations=held,
        eval_every=int(recording.eval["every_steps"]),
        record_constituents=recording.constituent_losses,
        progress=recording.progress,
        prompt_path=graph,
        prompt_path_condition=condition,
        recovery_config=recovery,
        recovery_root=output.parent / "recovery" if recovery is not None else None,
        resume_step=resume_step,
    )


def command(
    config: PromptPathStudyConfig,
    *,
    condition: str,
    seed: int,
    run: str,
    commit: str,
    recovery_name: str | None = None,
    resume_step: int | None = None,
    output_run: str | None = None,
) -> str:
    """Return the pinned inner Docker command; its supervisor is separately recorded."""

    from evalaware.sft import spark_run as sr
    from evalaware.utils.config import (
        load_capability_config,
        load_prompt_path_config,
        load_spark_config,
    )

    if condition not in {"open", "blocked"} or seed not in config.seeds:
        raise ValueError("unregistered training slot")
    graph = load_prompt_path_config(config.graph_config)
    spark = load_spark_config(config.spark)
    cap = load_capability_config(config.capability_config)
    root = sr.sft_root(spark)
    return sr.container_command(
        spark,
        image_id=spark.images["trainer"]["image_id"],
        role="trainer",
        container=f"evalaware-train-{run}",
        mounts=[
            (f"{root}/code/{commit}", "/code"),
            (f"{root}/arms/{graph.arms_config}", "/arms"),
            (f"{root}/capability", "/cap"),
        ],
        run_rel=f"{root}/runs/{output_run or run}",
        script="scripts/run_prompt_path_training.py",
        script_args=[
            "--config",
            config.config_name,
            "--condition",
            condition,
            "--seed",
            str(seed),
            "--conversations",
            f"/arms/{graph.source_arm}.jsonl",
            "--template-file",
            "/arms/a1-template.jinja",
            "--eval-items",
            f"/cap/{cap.id}/{config.heldout_filename}",
            "--out",
            "/out/result",
            "--commit",
            commit,
            "--released",
            *(["--recovery-config", recovery_name] if recovery_name is not None else []),
            *(["--resume-step", str(resume_step)] if resume_step is not None else []),
        ],
    )


def supervise(
    config: PromptPathStudyConfig,
    inner: str,
    *,
    kind: str,
    run: str,
    commit: str,
    wall_seconds: int,
    recovery_name: str | None = None,
) -> str:
    """Build the declared bounded host controller without changing the inner command."""
    from evalaware.sft import spark_run as sr
    from evalaware.sft.prompt_path_7b import limited_command
    from evalaware.utils.config import load_prompt_path_7b_smoke_config, load_spark_config

    if kind not in config.job_wall_hours or type(wall_seconds) is not int:
        raise ValueError("known kind and integer wall cap required")
    if not 0 < wall_seconds <= config.job_wall_hours[kind] * 3600:
        raise ValueError("supervisor exceeds registered job cap")
    pins = load_prompt_path_7b_smoke_config(config.smoke_config)
    root = sr.sft_root(load_spark_config(config.spark))
    if recovery_name is not None:
        from evalaware.sft.durable_training import guarded_command
        from evalaware.sft.recovery import load_recovery_config

        return guarded_command(
            inner,
            code_rel=f"{root}/code/{commit}",
            host_python=pins.host_python,
            run_rel=f"{root}/runs/{run}",
            container=f"evalaware-train-{run}",
            role="trainer" if kind == "train" else "eval",
            remaining_seconds=wall_seconds,
            config=load_recovery_config(recovery_name),
        )
    return limited_command(
        inner,
        container=f"evalaware-train-{run}",
        seconds=wall_seconds,
        cleanup_seconds=config.cleanup_seconds,
        code_rel=f"{root}/code/{commit}",
        host_python=pins.host_python,
        expected_role="trainer" if kind == "train" else "eval",
    )


def check_supervisor(folder: Path, expected: str, run_rel: str) -> None:
    """Require the manifest and actual launched shell body to be exactly the fixed wrapper."""
    from evalaware.sft import spark_run as sr

    manifest = json.loads((folder / "manifest.json").read_text())
    body = sr.launch_script(expected, run_rel).split("<<'EVALAWARE_EOF'\n", 1)[1]
    body = body.split("EVALAWARE_EOF\n", 1)[0]
    if manifest.get("supervised_command") != expected or (folder / "launch.sh").read_text() != body:
        raise ValueError("supervisor or actual launch script differs from the fixed command")


def admit_training(
    folder: Path,
    config: PromptPathStudyConfig,
    *,
    condition: str,
    seed: int,
    run: str,
    commit: str,
    expected_supervisor: str,
    recovery_name: str | None = None,
    resume_step: int | None = None,
    output_run: str | None = None,
) -> dict[str, Any]:
    """Admit full final adapter/recipe/graph/runtime/step identities; host checked separately."""
    import math

    from evalaware.sft import coordinator as co
    from evalaware.sft.prompt_path_7b import check_host
    from evalaware.utils.config import (
        load_capability_config,
        load_model_config,
        load_prompt_path_7b_smoke_config,
        load_prompt_path_config,
        load_sft_accounting_config,
        load_sft_arms_config,
        load_sft_recipe,
        load_spark_config,
    )

    graph = load_prompt_path_config(config.graph_config)
    conf = load_sft_arms_config(graph.arms_config)
    recipe = load_sft_recipe(graph.recipe)
    cap = load_capability_config(config.capability_config)
    spark = load_spark_config(config.spark)
    pins = load_prompt_path_7b_smoke_config(config.smoke_config)
    from evalaware.sft import spark_run as sr

    check_supervisor(folder, expected_supervisor, f"{sr.sft_root(spark)}/runs/{run}")
    record = co.admit_training_run(
        folder,
        run=run,
        arm=graph.source_arm,
        seed=seed,
        config_id=conf.id,
        conversations_sha256=graph.conversations_sha256,
        eval_items_sha256=cap.heldout_nll["file_sha256"],
        accounting=config.expected_accounting[seed],
        image_id=spark.images["trainer"]["image_id"],
        commit=commit,
        uv_lock_sha256=co.lock_sha256(commit),
        expected_command=command(
            config,
            condition=condition,
            seed=seed,
            run=run,
            commit=commit,
            recovery_name=recovery_name,
            resume_step=resume_step,
            output_run=output_run,
        ),
    )
    manifest = json.loads((folder / "manifest.json").read_text())
    actual = json.loads((folder / "result/run.json").read_text())
    accounting = json.loads((folder / "result/accounting.json").read_text())
    steps = json.loads((folder / "result/steps.json").read_text())
    if recovery_name is not None:
        from evalaware.sft.recovery import load_recovery_config

        saved_recovery = actual["measurements"].get("recovery", {})
        if (
            saved_recovery.get("config") != asdict(load_recovery_config(recovery_name))
            or saved_recovery.get("resumed_from_step") != resume_step
            or saved_recovery.get("committed_step")
            != config.expected_accounting[seed]["optimizer_steps"]
        ):
            raise ValueError(
                "full-state final producer record missing; resumed join needs its gate"
            )
    provenance = actual["provenance"]
    intervention = provenance["prompt_path"]
    if (
        manifest.get("supervised_command") != expected_supervisor
        or manifest["s3_receipt"].get("passed") is not True
        or intervention["config"] != asdict(graph)
        or intervention["condition"] != condition
        or intervention["initial_trainable_parameters"] != pins.expected_trainable_parameters
        or provenance["trainer_freeze_sha256"] != spark.images["trainer"]["pip_freeze_sha256"]
        or provenance["base_shard_sha256"] != pins.base_shard_sha256
        or provenance["base_revision"] != load_model_config(recipe.base_model).revision
        or provenance["template_sha256"] != conf.identity["a1_template_sha256"]
        or actual["lora_r"] != recipe.lora.r
        or actual["layout"] != asdict(load_sft_accounting_config(conf.accounting))
        or actual["accounting_digest"] != accounting["digest"]
        or accounting["seed"] != seed
        or hashlib.sha256(json.dumps(accounting["steps"], sort_keys=True).encode()).hexdigest()
        != config.expected_accounting[seed]["step_ledger_sha256"]
        or any(
            accounting[k]
            for k in ("dropped_loss_tokens", "n_zero_loss", "candidate_truncated_tokens")
        )
        or sum(s["loss_tokens"] for s in steps)
        != config.expected_accounting[seed]["trained_loss_tokens"]
        or any(not math.isfinite(s[k]) for s in steps for k in ("loss", "lr", "grad_norm"))
        or [s["loss_tokens"] for s in steps] != [s["loss_tokens"] for s in accounting["steps"]]
    ):
        raise ValueError("full graph/identity/exposure admission failed")
    return {
        **record,
        **check_host(folder, config=config),
        "condition": condition,
        "initial_trainable_sha256": intervention["initial_trainable_sha256"],
        "learning_rates": [s["lr"] for s in steps],
        "step_loss_tokens": [s["loss_tokens"] for s in steps],
        "accounting": accounting,
        "runtime": {
            k: provenance[k]
            for k in ("torch", "transformers", "peft", "trainer_freeze_sha256", "base_shard_sha256")
        },
    }
