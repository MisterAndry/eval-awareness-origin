"""EXP-039 native actual-model smoke; MUST have fresh pre-use PASS before construction."""

from __future__ import annotations

import json
import math
import os
import random
import re
import subprocess
import sys
import time
from dataclasses import asdict, dataclass, replace
from pathlib import Path
from typing import Any

from evalaware.sft.recovery import (
    RecoveryStore,
    atomic_json,
    digest,
    file_sha,
    load_recovery_config,
)
from evalaware.utils.config import _load


@dataclass(frozen=True)
class NativeSmokeConfig:
    """Finite native integration procedure independent of scientific model/recipe knobs."""

    id: str
    seed: int
    recovery_config: str
    graph_config: str
    pins_config: str
    conditions: list[str]
    full_schedule_steps: int
    steps: int
    committed_step: int
    fail_microbatch: int
    original: list[int]
    replaced: list[int]
    labels: list[int]
    max_wall_seconds: int
    cleanup_seconds: int
    remote_peak_bytes: int
    lora_dropout: float
    legacy_source: str
    legacy_source_sha256: str
    legacy_commit: str
    run_name: str
    admission_reserve_seconds: int
    prior_run: str | None = None
    prior_code: str | None = None
    prior_budget_seconds: int = 0
    prelaunch_budget_seconds: int = 0

    def __post_init__(self) -> None:
        if (
            self.lora_dropout != 0.2
            or self.seed != 1000
            or self.conditions != ["open", "blocked"]
            or self.full_schedule_steps != 244
            or self.steps != 6
            or self.committed_step != 3
            or self.fail_microbatch != 10
            or self.max_wall_seconds
            + self.cleanup_seconds
            + self.admission_reserve_seconds
            + self.prior_budget_seconds
            + self.prelaunch_budget_seconds
            > 9000
            or len(self.original) != len(self.replaced)
            or len(self.original) != len(self.labels)
        ):
            raise ValueError("only the finite EXP-039 synthetic excluded-seed native procedure")
        if (
            type(self.prior_budget_seconds) is not int
            or type(self.prelaunch_budget_seconds) is not int
            or min(self.prior_budget_seconds, self.prelaunch_budget_seconds) < 0
            or bool(self.prior_run) != bool(self.prior_code)
            or (
                self.prior_run
                and (
                    not re.fullmatch(r"[a-z0-9][a-z0-9-]*", self.prior_run)
                    or not re.fullmatch(r"[a-f0-9]{40}", self.prior_code)
                    or not self.prior_budget_seconds
                    or not self.prelaunch_budget_seconds
                )
            )
        ):
            raise ValueError("closed prior-startup identity and finite reserved charges required")


def load_native_smoke(name: str = "durable-recovery-startup-resume") -> NativeSmokeConfig:
    """Load the separately pre-registered actual-model engineering procedure."""
    return _load("compute", name, NativeSmokeConfig)


def exact(left: Any, right: Any) -> bool:
    """Recursive exact numerical equality, including dtype and CPU/CUDA RNG state."""
    import torch

    if isinstance(left, torch.Tensor):
        return (
            isinstance(right, torch.Tensor)
            and left.dtype == right.dtype
            and torch.equal(left.cpu(), right.cpu())
        )
    if isinstance(left, dict):
        return (
            isinstance(right, dict)
            and left.keys() == right.keys()
            and all(exact(value, right[key]) for key, value in left.items())
        )
    if isinstance(left, (list, tuple)):
        return (
            isinstance(right, (list, tuple))
            and len(left) == len(right)
            and all(exact(a, b) for a, b in zip(left, right, strict=True))
        )
    return bool(left == right)


def run_segment(
    config: NativeSmokeConfig, *, mode: str, condition: str, output: Path, commit: str
) -> None:
    """Construct pinned 7B/rsLoRA once, then run one declared synthetic GPU segment.

    A parent executes each mode in a fresh process; no optimizer/model reuse across restart.
    No data/score/W/capability is read. Production bf16, PEFT dropout and nonreentrant gradient
    checkpointing are unchanged; schedule is full244steps, executed prefix is6synthetic steps.
    """
    import numpy as np
    import torch
    from huggingface_hub import try_to_load_from_cache
    from transformers import AutoModelForCausalLM, get_cosine_schedule_with_warmup  # noqa: F401

    from evalaware.data.sft_accounting import PackedSequence
    from evalaware.sft.legacy_training import legacy_with_state, load_legacy
    from evalaware.sft.prompt_path import PromptPathBatch, trainable_state_digest
    from evalaware.sft.recovery import canonical_adapter
    from evalaware.sft.train import lora_model, train_rows
    from evalaware.utils.config import (
        load_model_config,
        load_prompt_path_7b_smoke_config,
        load_prompt_path_config,
        load_sft_recipe,
    )

    if (
        mode not in {"plain", "continuous", "interrupt", "resume"}
        or condition not in config.conditions
    ):
        raise ValueError("undeclared native segment")
    graph = load_prompt_path_config(config.graph_config)
    recipe = load_sft_recipe(graph.recipe)
    recipe = replace(recipe, lora=replace(recipe.lora, dropout=config.lora_dropout))
    pins = load_prompt_path_7b_smoke_config(config.pins_config)
    base = load_model_config(recipe.base_model)
    if graph.header_token_ids != config.original[2:5] or recipe.lora.dropout <= 0:
        raise ValueError("native smoke needs actual header and stochastic PEFT dropout")
    checked = {}
    for name, expected in pins.base_shard_sha256.items():
        cached = try_to_load_from_cache(base.hf_id, name, revision=base.revision)
        if not isinstance(cached, str) or file_sha(Path(cached)) != expected:
            raise ValueError("missing/changed pinned base shard; no download")
        checked[name] = expected
    freeze = file_sha(Path(pins.trainer_freeze_file))
    from evalaware.utils.config import load_spark_config

    if freeze != load_spark_config(pins.spark).images["trainer"]["pip_freeze_sha256"]:
        raise ValueError("native package freeze differs")
    # Import lazy optimizer machinery before seeding in EVERY fresh process.
    torch.optim.AdamW([torch.nn.Parameter(torch.zeros(()))])
    random.seed(config.seed)
    np.random.seed(config.seed)
    torch.manual_seed(config.seed)
    model = AutoModelForCausalLM.from_pretrained(
        base.hf_id,
        revision=base.revision,
        dtype=torch.bfloat16,
        attn_implementation="sdpa",
        local_files_only=True,
    )
    model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
    model.enable_input_require_grads()
    model = lora_model(model, recipe).to("cuda")
    initial = trainable_state_digest(model)
    recovery_config = load_recovery_config(config.recovery_config)
    actual_parameters = sum(p.numel() for p in model.parameters() if p.requires_grad)
    if actual_parameters != recovery_config.trainable_parameters or any(
        p.dtype != torch.float32 for p in model.parameters() if p.requires_grad
    ):
        raise ValueError("native trainable size/dtype reservation differs")
    rows = [
        PackedSequence(tuple(ids), tuple(config.labels), (len(ids),))
        for ids in (config.original, config.replaced)
    ]
    schedule = [[[0], [1]] for _ in range(config.full_schedule_steps)]
    identity = {
        "seed": config.seed,
        "condition": condition,
        "source_commit": commit,
        "base_shards": checked,
        "base_revision": base.revision,
        "freeze_sha256": freeze,
        "initial_trainable_sha256": initial,
        "recipe": asdict(recipe),
        "rows": [asdict(row) for row in rows],
        "schedule": schedule,
    }
    folder = output / condition
    folder.mkdir(parents=True, exist_ok=True)
    phase_root = folder / "uninterrupted" if mode == "continuous" else folder
    phase_root.mkdir(exist_ok=True)
    recovery = RecoveryStore(phase_root / "recovery", recovery_config, identity)
    builder = PromptPathBatch(graph, condition)
    calls = 0

    def partial_failure(items):
        nonlocal calls
        calls += 1
        if calls == config.fail_microbatch:
            raise RuntimeError("EXP-039 injected partial-step infrastructure interruption")
        return builder(items)

    observer = {"canonical": {}}
    canonical_io = []

    def canonical(step, record):
        if step in (config.committed_step, config.steps):
            io_started = time.monotonic()
            shared = folder / "canonical" / f"step-{step:04d}"
            proof = canonical_adapter(model, shared, folder)
            if mode == "continuous":
                # Canonical equality verified first. Hardlinks preserve one physical weight
                # blob while making each managed ring's counterpart a real scoped path.
                counterpart = phase_root / "canonical" / f"step-{step:04d}"
                counterpart.mkdir(parents=True)
                for name in ("adapter_model.safetensors", "adapter_config.json"):
                    os.link(shared / name, counterpart / name)
                proof = {**proof, "path": str(counterpart.relative_to(phase_root))}
            observer["canonical"][str(step)] = proof
            canonical_io.append(time.monotonic() - io_started)

    final_state = {}
    started = time.monotonic()
    try:
        loop = train_rows
        loop_options = {
            "recovery": recovery if mode != "plain" else None,
            "resume_step": config.committed_step if mode == "resume" else None,
            "recovery_steps": [config.committed_step, config.steps],
            "observer_state": observer,
        }
        if mode == "plain":
            legacy = load_legacy(Path(config.legacy_source), config.legacy_source_sha256)

            def loop(*args, **kwargs):
                return legacy_with_state(legacy, *args, **kwargs)

            loop_options = {}
        log = loop(
            model,
            rows,
            schedule,
            recipe,
            device="cuda",
            autocast_bf16=True,
            stop_after=config.steps,
            final_state=final_state,
            on_step=canonical,
            **loop_options,
            batch_builder=partial_failure if mode == "interrupt" else builder,
        )
    except RuntimeError as exc:
        if mode != "interrupt" or str(exc) != (
            "EXP-039 injected partial-step infrastructure interruption"
        ):
            raise
        header = recovery.header(expected_step=config.committed_step)
        atomic_json(
            folder / "interruption.json",
            {
                "header": header,
                "microbatch_calls": calls,
                "partial_step_rolled_back": True,
                "physical_stream_sha256": {
                    p.name: file_sha(p) for p in recovery.root.glob("physical-segment-*.jsonl")
                },
                "elapsed_seconds": time.monotonic() - started,
            },
        )
        return
    if mode == "interrupt":
        raise RuntimeError("registered native interruption did not occur")
    if mode == "plain":
        reference = folder / "managed-reference"
        reference.mkdir()
        with (reference / "state.pt").open("xb") as stream:
            torch.save(final_state, stream)
            stream.flush()
            os.fsync(stream.fileno())
        atomic_json(
            reference / "header.json",
            {
                "sha256": file_sha(reference / "state.pt"),
                "canonical": observer["canonical"][str(config.steps)],
                "identity_sha256": digest(identity),
            },
        )
        atomic_json(folder / "identity.json", identity)
    else:
        plain = torch.load(
            folder / "managed-reference/state.pt", weights_only=True, map_location="cpu"
        )
        if not exact(plain, final_state) or digest(
            json.loads((folder / "identity.json").read_text())
        ) != digest(identity):
            raise RuntimeError("native plain/resumed full-state exact parity failed")
        restore_seconds = getattr(recovery, "last_load_seconds", 0.0)
        header = recovery.header(expected_step=config.steps)
        state = recovery.load(expected_step=config.steps)
        # Bad identity/corruption behavior is covered offline; verify wrong seed fail in native IO.
        wrong = RecoveryStore(recovery.root, recovery_config, {**identity, "seed": config.seed + 1})
        try:
            wrong.load(expected_step=config.steps)
        except ValueError:
            rejected = True
        else:
            rejected = False
        if not rejected or state["log"] != log:
            raise RuntimeError("native exact checkpoint identity/log admission failed")
        atomic_json(
            folder / ("continuous-parity.json" if mode == "continuous" else "parity.json"),
            {
                "pass": True,
                "condition": condition,
                "initial_trainable_sha256": initial,
                "parameters": actual_parameters,
                "trainable_dtype": "float32",
                "state_bytes": header["state_bytes"],
                "trainable_tensors": len(final_state["trainables"]),
                "optimizer_state_count": len(final_state["optimizer"]["state"]),
                "moment_dtypes": sorted(
                    {
                        str(value[key].dtype)
                        for value in final_state["optimizer"]["state"].values()
                        for key in ("exp_avg", "exp_avg_sq")
                    }
                ),
                "optimizer_flags": {
                    key: value
                    for key, value in final_state["optimizer"]["param_groups"][0].items()
                    if key != "params"
                },
                "physical_stream_sha256": {
                    p.name: file_sha(p) for p in recovery.root.glob("physical-segment-*.jsonl")
                },
                "full_state_exact": True,
                "continuous_full_state_exact": True
                if mode == "continuous"
                else json.loads((folder / "continuous-parity.json").read_text())["pass"],
                "max_canonical_io_seconds": max(canonical_io),
                "max_checkpoint_io_seconds": max(
                    json.loads((p / "header.json").read_text())["io_seconds"]
                    for p in recovery._generations()
                ),
                "restore_io_seconds": restore_seconds,
                "max_physical_event_io_seconds": recovery.physical_io_max_seconds,
                "wrong_seed_rejected": rejected,
                "nominal_steps": len(log),
                "loss_tokens": sum(r["loss_tokens"] for r in log),
                "replayed_microbatches": config.fail_microbatch - 1 - 2 * config.committed_step,
                "physical_compute_charged": "all container segments by outer host watchdog",
            },
        )

    if mode == "continuous":
        from evalaware.compute.recovery_retirement import retire_payloads

        header = recovery.header(expected_step=config.steps)
        retire_payloads(
            recovery.root,
            final_step=config.steps,
            adapter_sha256=header["canonical"]["sha256"],
            identity_sha256=recovery.identity_sha,
        )


def run_native(
    config: NativeSmokeConfig, *, name: str, output: Path, commit: str, review: Path
) -> None:
    """Run eight finite fresh-process segments only after source/config-bound pre-use PASS."""
    gate = json.loads(review.read_text())
    if (
        gate.get("verdict") != "pass"
        or gate.get("allow_native_smoke") is not True
        or gate.get("source_commit") != commit
        or gate.get("native_config_sha256") != digest(asdict(config))
    ):
        raise ValueError("exact fresh EXP-039 pre-use review required before any model loading")
    if output.exists():
        raise FileExistsError("native smoke output exists; no repeated fresh check")
    output.mkdir(parents=True)
    started = time.monotonic()
    for condition in config.conditions:
        for mode in ("plain", "continuous", "interrupt", "resume"):
            remaining = config.max_wall_seconds - (time.monotonic() - started)
            if remaining <= 0:
                raise RuntimeError("native smoke total finite allowance exhausted")
            process = subprocess.Popen(
                [
                    sys.executable,
                    "scripts/smoke_durable_recovery.py",
                    "--config",
                    name,
                    "--out",
                    str(output),
                    "--commit",
                    commit,
                    "--review",
                    str(review),
                    "--segment",
                    mode,
                    "--condition",
                    condition,
                ],
                start_new_session=True,
            )
            try:
                code = process.wait(timeout=remaining)
            except subprocess.TimeoutExpired:
                import signal

                os.killpg(process.pid, signal.SIGKILL)
                raise RuntimeError("native smoke segment exceeded remaining total cap") from None
            if code:
                raise RuntimeError("native smoke segment failed; no repeat or rollout")
    conditions = {
        condition: json.loads((output / condition / "parity.json").read_text())
        for condition in config.conditions
    }
    from evalaware.compute.recovery_retirement import no_alias, retire_payloads

    for condition in config.conditions:
        folder = output / condition
        header = json.loads((folder / "recovery/latest.json").read_text())
        retire_payloads(
            folder / "recovery",
            final_step=config.steps,
            adapter_sha256=header["canonical"]["sha256"],
            identity_sha256=header["identity_sha256"],
            deadline=started + config.max_wall_seconds,
        )
        reference = folder / "managed-reference"
        proof = json.loads((reference / "header.json").read_text())
        payload = reference / "state.pt"
        weights = folder / proof["canonical"]["path"] / "adapter_model.safetensors"
        if (
            not no_alias(payload, folder)
            or file_sha(payload) != proof["sha256"]
            or not no_alias(weights, folder)
            or file_sha(weights) != proof["canonical"]["sha256"]
        ):
            raise RuntimeError("native reference retirement counterpart differs")
        atomic_json(reference / "retirement.json", proof)
        payload.unlink()  # only NEW managed native optimizer/RNG comparison payload
    retained = {}
    for path in output.rglob("*"):
        if path.is_file() and not path.is_symlink():
            stat = path.stat()
            retained[(stat.st_dev, stat.st_ino)] = stat.st_size
    if time.monotonic() - started > config.max_wall_seconds:
        raise RuntimeError("native verification/retirement exceeded total finite allowance")
    atomic_json(
        output / "summary.json",
        {
            "pass": all(r["pass"] for r in conditions.values()),
            "source_commit": commit,
            "native_config_sha256": digest(asdict(config)),
            "conditions": conditions,
            "wall_seconds": time.monotonic() - started,
            "retained_artifact_bytes": sum(retained.values()),
            "remote_peak_reservation_bytes": config.remote_peak_bytes,
            "canonical_native_weight_copies": 2 * len(config.conditions),
            "scope": "engineering only; no W, capability, training effect or variance",
        },
    )


def native_command(
    study: Any,
    *,
    name: str,
    commit: str,
    preuse_sha256: str,
    config_name: str = "durable-recovery-startup-resume",
) -> tuple[str, str]:
    """Return exact pinned native inner/resident commands; starts nothing."""
    from evalaware.sft import spark_run as sr
    from evalaware.sft.durable_training import guarded_command
    from evalaware.utils.config import load_prompt_path_7b_smoke_config, load_spark_config

    config = load_native_smoke(config_name)
    pins = load_prompt_path_7b_smoke_config(config.pins_config)
    spark = load_spark_config(study.spark)
    root = sr.sft_root(spark)
    inner = sr.container_command(
        spark,
        image_id=spark.images["trainer"]["image_id"],
        role="trainer",
        container="evalaware-train-" + name,
        mounts=[(root + "/code/" + commit, "/code"), (root + "/gates", "/review")],
        run_rel=root + "/runs/" + name,
        script="scripts/smoke_durable_recovery.py",
        script_args=[
            "--config",
            config_name,
            "--out",
            "/out/native",
            "--commit",
            commit,
            "--review",
            "/review/" + preuse_sha256 + ".json",
        ],
    )
    outer = guarded_command(
        inner,
        code_rel=root + "/code/" + commit,
        host_python=pins.host_python,
        run_rel=root + "/runs/" + name,
        container="evalaware-train-" + name,
        role="trainer",
        remaining_seconds=config.max_wall_seconds,
        config=load_recovery_config(config.recovery_config),
    )
    return inner, outer


def admit_native(
    folder: Path,
    study: Any,
    *,
    commit: str,
    preuse_review: Path,
    remote_sha256: Any,
    managed_states_absent: bool,
    retained_remote_bytes: int,
) -> dict[str, Any]:
    """Check native source/three trajectories/complete host history/canonical retirement.

    Operates on fetched small metadata; remote_sha256 hashes exact named canonical files so
    native weight blobs need not be downloaded. It reads no W/capability/data/model scores.
    """
    from evalaware.sft import coordinator as co
    from evalaware.sft import spark_run as sr
    from evalaware.sft.durable_training import verify_history
    from evalaware.sft.prompt_path_7b import check_host
    from evalaware.sft.prompt_path_training import check_supervisor
    from evalaware.utils.config import load_prompt_path_7b_smoke_config, load_spark_config

    config = load_native_smoke()
    operational = load_recovery_config(config.recovery_config)
    preuse = json.loads(preuse_review.read_text())
    if (
        preuse.get("verdict") != "pass"
        or preuse.get("allow_native_smoke") is not True
        or preuse.get("source_commit") != commit
        or preuse.get("native_config_sha256") != digest(asdict(config))
    ):
        raise ValueError("exact native pre-use gate required for admission")
    manifest = json.loads((folder / "manifest.json").read_text())
    summary_file = folder / "native/summary.json"
    summary = json.loads(summary_file.read_text())
    inner, outer = native_command(
        study, name=config.run_name, commit=commit, preuse_sha256=file_sha(preuse_review)
    )
    spark = load_spark_config(study.spark)
    root = sr.sft_root(spark)
    if (
        manifest.get("run") != config.run_name
        or manifest.get("git_commit") != commit
        or manifest.get("uv_lock_sha256") != co.lock_sha256(commit)
        or manifest.get("command") != inner
        or manifest.get("inputs", {}).get("native_preuse_review_sha256") != file_sha(preuse_review)
        or summary.get("pass") is not True
        or summary.get("source_commit") != commit
        or summary.get("native_config_sha256") != digest(asdict(config))
        or not isinstance(summary.get("wall_seconds"), (int, float))
        or isinstance(summary["wall_seconds"], bool)
        or not math.isfinite(summary["wall_seconds"])
        or not 0 < summary["wall_seconds"] <= config.max_wall_seconds
        or set(summary.get("conditions", {})) != set(config.conditions)
        or not managed_states_absent
        or type(retained_remote_bytes) is not int
        or type(summary.get("retained_artifact_bytes")) is not int
        or summary["retained_artifact_bytes"] < 0
        or not summary["retained_artifact_bytes"]
        <= retained_remote_bytes
        <= config.remote_peak_bytes
    ):
        raise ValueError("native manifest/source/config/retirement/storage identity failed")
    check_supervisor(folder, outer, root + "/runs/" + config.run_name)
    host = check_host(folder, config=load_prompt_path_7b_smoke_config(config.pins_config))
    history = [json.loads(line) for line in (folder / "watchdog.jsonl").read_text().splitlines()]
    safety = verify_history(
        history,
        config=operational,
        container="evalaware-train-" + config.run_name,
        role="trainer",
        seconds=config.max_wall_seconds,
    )
    if not safety["healthy"] or safety["exit_code"]:
        raise ValueError("native host safety failed")
    if summary["wall_seconds"] > safety["elapsed_seconds"]:
        raise ValueError("native inner duration exceeds complete host history")
    from evalaware.sft.native_recovery_proof import native_metadata_files, verify_native_physical

    canonical = {}
    physical = {}
    for condition, parity in summary["conditions"].items():
        if (
            parity.get("pass") is not True
            or parity.get("full_state_exact") is not True
            or parity.get("continuous_full_state_exact") is not True
            or parity.get("nominal_steps") != config.steps
            or parity.get("parameters") != operational.trainable_parameters
            or parity.get("trainable_dtype") != "float32"
            or parity.get("moment_dtypes") != ["torch.float32"]
            or parity.get("wrong_seed_rejected") is not True
            or type(parity.get("state_bytes")) is not int
            or not operational.trainable_parameters
            * (operational.parameter_bytes + 2 * operational.moment_bytes)
            <= parity["state_bytes"]
            <= operational.state_bytes
            or any(
                isinstance(parity.get(key), bool)
                or not isinstance(parity.get(key), (int, float))
                or not math.isfinite(parity[key])
                or not 0 < parity[key] <= summary["wall_seconds"]
                for key in (
                    "max_canonical_io_seconds",
                    "max_checkpoint_io_seconds",
                    "restore_io_seconds",
                    "max_physical_event_io_seconds",
                )
            )
        ):
            raise ValueError("native exact numerical/optimizer/dtype identity failed")
        for phase in ("", "uninterrupted/"):
            base = folder / "native" / condition / phase
            retirement = json.loads((base / "recovery/retirement.json").read_text())
            if (
                retirement.get("final_step") != config.steps
                or len(retirement.get("generation_headers", [])) != 2
            ):
                raise ValueError("native complete latest-two retirement proof required")
            for header in retirement["generation_headers"]:
                proof = header.get("canonical")
                if (
                    not proof
                    or header["identity_sha256"] != retirement["identity_sha256"]
                    or header["step"] not in {config.committed_step, config.steps}
                ):
                    raise ValueError("native canonical counterpart step/identity failed")
                relative = (
                    "native/"
                    + condition
                    + "/"
                    + phase
                    + proof["path"]
                    + "/adapter_model.safetensors"
                )
                sr._remote_path(relative)  # closed relative grammar before calling remote transport
                if remote_sha256(relative) != proof["sha256"]:
                    raise ValueError("native canonical weight counterpart changed")
                if not phase:
                    canonical[relative] = proof["sha256"]
        reference = json.loads(
            (folder / "native" / condition / "managed-reference/retirement.json").read_text()
        )
        if reference.get("canonical", {}).get("sha256") not in canonical.values():
            raise ValueError("native reference weight counterpart missing")
        physical[condition] = verify_native_physical(
            folder / "native" / condition,
            config,
            condition=condition,
            commit=commit,
            parity=parity,
            host_bounds=(history[0]["time"], history[-1]["time"]),
            wall_seconds=summary["wall_seconds"],
        )
    return {
        "pass": True,
        "source_commit": commit,
        "native_config_sha256": digest(asdict(config)),
        "native_summary_sha256": file_sha(summary_file),
        "preuse_review_sha256": file_sha(preuse_review),
        "host_healthy": True,
        "platform": host["platform"],
        "host_history_sha256": safety["history_sha256"],
        "managed_payloads_retired": True,
        "retained_remote_bytes": retained_remote_bytes,
        "canonical_weight_paths": canonical,
        "physical_rollback_proof": physical,
        "metadata_sha256": {
            name: file_sha(folder / name) for name in native_metadata_files(config)
        },
        "elapsed_seconds": safety["elapsed_seconds"],
    }


def native_retention_script(native_rel: str) -> str:
    """Return fail-closed managed-payload inspection, including alias names and query errors."""
    from evalaware.sft import spark_run as sr

    path = sr._remote_path(native_rel)
    return (
        "set -e\nset -o pipefail\n"
        f"if ! found=$(find {path} -name state.pt -print -quit); then\n"
        '  echo "managed inspection failed" >&2; exit 1\nfi\n'
        'if [ -n "$found" ]; then echo retained; else echo clean; fi\n'
    )
