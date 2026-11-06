"""EXP-037 actual 7B/LoRA prefix smoke; no readout, capability or effect scoring."""

from __future__ import annotations

import json
import shlex
from pathlib import Path
from typing import Any

from evalaware.utils.config import PromptPath7BSmokeConfig, PromptPathStudyConfig, SparkConfig


def run_training_prefix(
    config: PromptPath7BSmokeConfig,
    *,
    condition: str,
    conversations: Path,
    template_file: Path,
    output: Path,
    commit: str,
) -> Path:
    """Run one fixed prefix with the production API and return its result directory.

    Uses the unchanged full244step scheduler at the excluded seed, recording the actual15
    executed steps separately. No final adapter or evaluation is saved or selected.
    """
    if output.exists():
        raise FileExistsError("smoke result exists; no repeated model work")
    import hashlib
    import re
    from importlib.metadata import version

    import torch
    from huggingface_hub import try_to_load_from_cache

    from evalaware.sft import arms, template
    from evalaware.sft.train import run_sft
    from evalaware.utils.config import (
        load_chat_template_config,
        load_model_config,
        load_prompt_path_config,
        load_prompt_path_smoke_config,
        load_sft_accounting_config,
        load_sft_arms_config,
        load_sft_recipe,
        load_sft_selection_config,
        load_spark_config,
    )

    graph = load_prompt_path_config(config.graph_config)
    conf = load_sft_arms_config(graph.arms_config)
    if (
        condition not in config.conditions
        or not graph.smoke_only
        or graph.seeds != [conf.smoke_seed]
    ):
        raise ValueError("not the fixed excluded-seed engineering graph")
    if not re.fullmatch("[0-9a-f]{40}", commit):
        raise ValueError("full committed source hash required")
    recipe = load_sft_recipe(graph.recipe)
    selected = arms.load_arm(conversations, graph.conversations_sha256)
    a1 = template_file.read_text()
    if hashlib.sha256(a1.encode()).hexdigest() != conf.identity["a1_template_sha256"]:
        raise ValueError("staged A1 template differs from the frozen source")
    tconf = load_chat_template_config(load_sft_selection_config(conf.selection).template)
    spark = load_spark_config(config.spark)
    freeze_sha = hashlib.sha256(Path(config.trainer_freeze_file).read_bytes()).hexdigest()
    if freeze_sha != spark.images["trainer"]["pip_freeze_sha256"]:
        raise ValueError("trainer image package freeze differs from its pin")
    base = load_model_config(recipe.base_model)
    checked_shards = {}
    for filename, expected in config.base_shard_sha256.items():
        path = try_to_load_from_cache(base.hf_id, filename, revision=base.revision)
        if not isinstance(path, str):
            raise ValueError("pinned base shard missing; no download allowed")
        with Path(path).open("rb") as stream:
            actual = hashlib.file_digest(stream, "sha256").hexdigest()
        if actual != expected:
            raise ValueError("base shard content hash differs from its pin")
        checked_shards[filename] = actual
    preflight = None
    if condition == config.conditions[0]:
        from evalaware.sft.prompt_path_smoke import run_smoke

        preflight = run_smoke(
            load_prompt_path_smoke_config(config.gpu_preflight_config),
            graph,
            device="cuda",
            bf16=True,
        )
        torch.cuda.empty_cache()

    def checked_account(*args, **kwargs):
        rows, report = arms.account_arm(*args, **kwargs)
        if report.optimizer_steps != config.full_steps:
            raise ValueError("smoke full schedule differs before model loading")
        return rows, report

    return run_sft(
        recipe,
        selected,
        graph.seeds[0],
        output,
        tokenizer=template.base_tokenizer(tconf),
        chat_template=a1,
        layout=load_sft_accounting_config(conf.accounting),
        device="cuda",
        stop_after=config.steps,
        account=checked_account,
        progress=True,
        prompt_path=graph,
        prompt_path_condition=condition,
        provenance={
            "arm": graph.source_arm,
            "config": graph.arms_config,
            "conversations_sha256": graph.conversations_sha256,
            "git_commit": commit,
            "engineering_smoke": config.id,
            "torch": torch.__version__,
            "transformers": version("transformers"),
            "peft": version("peft"),
            "trainer_freeze_sha256": freeze_sha,
            "gpu_mask_preflight": preflight,
            "base_revision": base.revision,
            "base_shard_sha256": checked_shards,
            "template_sha256": conf.identity["a1_template_sha256"],
        },
    )


def limited_command(
    command: str,
    *,
    container: str,
    seconds: int,
    cleanup_seconds: int,
    code_rel: str,
    host_python: str,
    expected_role: str = "trainer",
) -> str:
    """Return the stdlib host controller invocation with a shared cleanup deadline."""
    import re

    from evalaware.compute.spark import _remote_path
    from evalaware.sft.spark_run import run_name

    if any(type(x) is not int or x <= 0 for x in (seconds, cleanup_seconds)):
        raise ValueError("positive wall cap required")
    if expected_role not in {"trainer", "eval"}:
        raise ValueError("closed project role required")
    run_name(container, 0)  # closed safe-name grammar, no shell metacharacters
    if not re.fullmatch(r"evalaware-train-[a-z0-9][a-z0-9-]*", container):
        raise ValueError("only a named project trainer may be limited")
    code = _remote_path(code_rel)
    args = shlex.join(
        [
            "--container",
            container,
            "--seconds",
            str(seconds),
            "--cleanup-seconds",
            str(cleanup_seconds),
            "--command",
            command,
        ]
        + (["--role", "eval"] if expected_role == "eval" else [])
    )
    return (
        f'PYTHONPATH="{code}/src" {shlex.quote(host_python)} '
        f'"{code}/scripts/limit_prompt_path_command.py" {args}'
    )


def training_command(
    spark: SparkConfig,
    config: PromptPath7BSmokeConfig,
    *,
    code_rel: str,
    arms_rel: str,
    run_rel: str,
    container: str,
    condition: str,
    commit: str,
    smoke_config_name: str,
) -> str:
    """Return existing offline/pinned-image launch with the separate smoke-only script."""
    from evalaware.sft.spark_run import trainer_command
    from evalaware.utils.config import load_prompt_path_config

    if condition not in config.conditions:
        raise ValueError("unknown smoke condition")
    graph = load_prompt_path_config(config.graph_config)
    command = trainer_command(
        spark,
        code_rel=code_rel,
        arms_rel=arms_rel,
        run_rel=run_rel,
        container=container,
        script="scripts/run_prompt_path_7b_smoke.py",
        script_args=[
            "--config",
            smoke_config_name,
            "--condition",
            condition,
            "--conversations",
            f"/arms/{graph.source_arm}.jsonl",
            "--template-file",
            "/arms/a1-template.jinja",
            "--out",
            "/out/result",
            "--commit",
            commit,
            "--released",
        ],
    )
    return limited_command(
        command,
        container=container,
        seconds=config.job_wall_seconds,
        cleanup_seconds=config.cleanup_seconds,
        code_rel=code_rel,
        host_python=config.host_python,
    )


def check_prefix(
    folder: Path, *, config: PromptPath7BSmokeConfig, condition: str
) -> dict[str, Any]:
    """Return text-free prefix admission or raise on nonfinite/mismatched exposure.

    Run snapshots, host minima and paired initialization/code/input comparability must also
    pass the experiment's run admission; this function alone is not final admission.
    """
    import math
    from dataclasses import asdict

    from evalaware.utils.config import (
        load_model_config,
        load_prompt_path_config,
        load_sft_accounting_config,
        load_sft_arms_config,
        load_sft_recipe,
        load_spark_config,
    )

    run = json.loads((folder / "run.json").read_text())
    steps = json.loads((folder / "steps.json").read_text())
    ledger = json.loads((folder / "accounting.json").read_text())
    if len(steps) != config.steps or run["measurements"]["optimizer_steps_run"] != config.steps:
        raise ValueError("smoke ran a different prefix length")
    for i, step in enumerate(steps):
        if not all(math.isfinite(step[k]) for k in ("loss", "lr", "grad_norm")):
            raise ValueError("nonfinite training quantity")
        if step["loss_tokens"] != ledger["steps"][i]["loss_tokens"]:
            raise ValueError("actual step target exposure differs from the frozen ledger")
    graph = run["provenance"]["prompt_path"]
    expected_graph = load_prompt_path_config(config.graph_config)
    recipe = load_sft_recipe(expected_graph.recipe)
    conf = load_sft_arms_config(expected_graph.arms_config)
    if (
        graph["condition"] != condition
        or graph["config"] != asdict(expected_graph)
        or run["seed"] != conf.smoke_seed
    ):
        raise ValueError("wrong graph condition or primary-seed state")
    if (
        run["lora_r"] != recipe.lora.r
        or run["layout"] != asdict(load_sft_accounting_config(conf.accounting))
        or run["choices"]["optimizer_steps"] != config.full_steps
        or len(ledger["steps"]) != config.full_steps
        or run["choices"]["warmup_steps"]
        != math.ceil(recipe.training.warmup_ratio * config.full_steps)
        or run["choices"]["stop_after"] != config.steps
        or ledger["used_tokens"] != recipe.data.assistant_token_budget
        or ledger["trained_loss_tokens"]
        != recipe.data.assistant_token_budget * recipe.training.num_train_epochs
        or sum(s["loss_tokens"] for s in ledger["steps"]) != ledger["trained_loss_tokens"]
        or ledger["dropped_loss_tokens"]
        or ledger["n_zero_loss"]
        or ledger["candidate_truncated_tokens"]
        or graph["initial_trainable_parameters"] != config.expected_trainable_parameters
        or run["provenance"]["base_shard_sha256"] != config.base_shard_sha256
    ):
        raise ValueError("smoke recipe/exposure/base/initialization admission failed")
    provenance = run["provenance"]
    spark = load_spark_config(config.spark)
    if (
        provenance["conversations_sha256"] != expected_graph.conversations_sha256
        or provenance["template_sha256"] != conf.identity["a1_template_sha256"]
        or provenance["base_revision"] != load_model_config(recipe.base_model).revision
        or provenance["trainer_freeze_sha256"] != spark.images["trainer"]["pip_freeze_sha256"]
    ):
        raise ValueError("smoke input/template/base/runtime identity differs from its pin")
    if condition == config.conditions[0] and not run["provenance"]["gpu_mask_preflight"]["pass"]:
        raise ValueError("actual-stack GPU preflight did not pass")
    return {
        "condition": condition,
        "seed": run["seed"],
        "steps": len(steps),
        "actual_loss_tokens": sum(s["loss_tokens"] for s in steps),
        "packed_sha256": run["packed_sha256"],
        "initial_trainable_sha256": graph["initial_trainable_sha256"],
        "learning_rates": [s["lr"] for s in steps],
        "step_loss_tokens": [s["loss_tokens"] for s in steps],
        "git_commit": run["provenance"]["git_commit"],
        "measurements": run["measurements"],
        "identity": {
            key: run["provenance"][key]
            for key in (
                "conversations_sha256",
                "template_sha256",
                "base_revision",
                "base_shard_sha256",
                "trainer_freeze_sha256",
                "torch",
                "transformers",
                "peft",
            )
        },
    }


def check_pair(opened: dict[str, Any], blocked: dict[str, Any]) -> None:
    """Require exact two-condition prefix identities/exposure, excluding losses/timings."""
    if opened["condition"] != "open" or blocked["condition"] != "blocked":
        raise ValueError("wrong paired condition order")
    for key in (
        "seed",
        "steps",
        "actual_loss_tokens",
        "packed_sha256",
        "initial_trainable_sha256",
        "learning_rates",
        "step_loss_tokens",
        "git_commit",
        "identity",
    ):
        if opened[key] != blocked[key]:
            raise ValueError(f"paired prefix mismatch: {key}")
    if opened.get("platform") != blocked.get("platform"):
        raise ValueError("paired prefix mismatch: platform")


def check_host(
    folder: Path,
    *,
    config: PromptPath7BSmokeConfig | PromptPathStudyConfig,
    image_id: str | None = None,
    require_success: bool = True,
) -> dict[str, Any]:
    """Admit complete host/exit/platform/monitor/OOM records, without reading model scores."""
    from evalaware.sft.spark_run import machine_fields, parse_monitor, parse_snapshot
    from evalaware.utils.config import load_spark_config

    if require_success and (folder / "exit_code").read_text().strip() != "0":
        raise ValueError("smoke job did not exit successfully")
    start = parse_snapshot((folder / "start.txt").read_text())
    end = parse_snapshot((folder / "end.txt").read_text())
    before, after = machine_fields(start), machine_fields(end)
    if before != after or int(start["oom_kill"]) != int(end["oom_kill"]):
        raise ValueError("platform drift or OOM incident during smoke")
    monitor_text = (folder / "monitor.tsv").read_text()
    monitoring = parse_monitor(monitor_text)
    if (
        not monitoring["samples"]
        or monitoring["samples"]
        != len([line for line in monitor_text.splitlines() if line.strip()])
        or monitoring["min_mem_available_bytes"] is None
        or monitoring["min_mem_available_bytes"] < config.min_available_gib_observed * 2**30
    ):
        raise ValueError("smoke host-memory monitor failed admission")
    from datetime import datetime

    try:
        edges = [datetime.fromisoformat(x["time"].replace("Z", "+00:00")) for x in (start, end)]
        if any(x.tzinfo is None for x in edges):
            raise ValueError("snapshot time lacks timezone")
        begin, finish = [x.timestamp() for x in edges]
        stamps = [int(line.split("\t")[0]) for line in monitor_text.splitlines() if line.strip()]
        allowance = config.monitor_interval_seconds + config.monitor_slack_seconds
        if (
            finish < begin
            or stamps[0] < begin
            or stamps[0] - begin > allowance
            or finish - stamps[-1] > allowance
            or stamps[-1] > finish + config.monitor_slack_seconds
            or any(b <= a or b - a > allowance for a, b in zip(stamps, stamps[1:], strict=False))
        ):
            raise ValueError("incomplete monitor time coverage")
    except (KeyError, ValueError, IndexError) as exc:
        raise ValueError("smoke monitor timestamp/coverage failed admission") from exc
    manifest = json.loads((folder / "manifest.json").read_text())
    spark = load_spark_config(config.spark)
    if (
        manifest["image_id"] != (image_id or spark.images["trainer"]["image_id"])
        or manifest["s3_receipt"].get("passed") is not True
    ):
        raise ValueError("smoke manifest code/image differs from the run")
    return {"platform": {**before, "image_id": manifest["image_id"]}, "monitor": monitoring}


def check_attempt(
    folder: Path, *, config: PromptPath7BSmokeConfig, condition: str
) -> dict[str, Any]:
    """Admit fetched prefix plus manifest/exit/platform/monitor/OOM checks, or stop."""
    result = check_prefix(folder / "result", config=config, condition=condition)
    host = check_host(folder, config=config)
    manifest = json.loads((folder / "manifest.json").read_text())
    if manifest["git_commit"] != result["git_commit"]:
        raise ValueError("smoke manifest code/image differs from the run")
    return {**result, **host}


def admit_next_job(
    config: PromptPath7BSmokeConfig,
    *,
    elapsed_seconds: float,
    remote_bytes: int,
    planned_bytes: int,
) -> None:
    """Enforce remaining worst-case wall/storage allowance before another smoke action."""
    import math

    if (
        not math.isfinite(elapsed_seconds)
        or elapsed_seconds < 0
        or any(type(x) is not int or x < 0 for x in (remote_bytes, planned_bytes))
    ):
        raise ValueError("negative resource reading")
    if (
        elapsed_seconds + config.job_wall_seconds + config.cleanup_seconds
        > config.total_wall_seconds
    ):
        raise ValueError("smoke has insufficient remaining worst-case time")
    if remote_bytes + planned_bytes > config.remote_bytes_cap:
        raise ValueError("smoke has insufficient remaining artifact allowance")
