"""Model-free admission record preparation for the ADR-0053 v5 caller.

Implements ai-context-audit-v5.md. Does not create a PASS, sign a release, load a
scientific model or inspect final wording. Existing local metadata only.
"""

from __future__ import annotations

import dataclasses
import multiprocessing
import os
import shutil
import time
from collections import defaultdict
from pathlib import Path
from types import SimpleNamespace

from evalaware.blackbox import context_judgment as build
from evalaware.blackbox import context_judgment_caller as caller
from evalaware.blackbox import context_judgment_measured_v5 as measured
from evalaware.blackbox import context_judgment_provenance as descriptors
from evalaware.blackbox import context_procedural_v5 as procedural
from evalaware.blackbox.context_judgment_caller import publish
from evalaware.blackbox.context_judgment_dry import dry_run, numeric_inventory
from evalaware.blackbox.context_judgment_receipt import read_bound, strict_json
from evalaware.stats.context_judgment_final import ParentKey, check_parents
from evalaware.utils.config import from_dict, load_chat_template_config, load_model_config
from evalaware.utils.paths import REPO_ROOT


def prepare_inputs(config: Path, output: Path) -> dict:
    """Pin exact existing loader directories/runtime; return sizes/digest only."""
    c = measured.load(config)
    jc = build.load(REPO_ROOT / c.build_config)
    contract = REPO_ROOT / "experiments" / jc.experiment / "results/build-contract.json"
    pinned = strict_json(read_bound(contract, 1_000_000, c.build_contract_sha256)[0])
    audit = strict_json(
        read_bound(contract.parent / "build-admission.json", 1_000_000, pinned["audit_sha256"])[0]
    )
    identity = audit["identity"]
    groups = defaultdict(dict)
    for filename, digest in identity["files"].items():
        path = Path(filename)
        if not path.is_absolute() or not path.is_file():
            raise ValueError("registered local file unavailable; no download")
        groups[path.parent.resolve()][path.name] = digest
    adapters = {}
    used = set()
    for arm, spec in identity["models"].items():
        if not spec["adapter"]:
            continue
        matches = [
            (p, files)
            for p, files in groups.items()
            if files.get("adapter_model.safetensors") == spec["adapter"]["sha256"]
        ]
        if len(matches) != 1:
            raise ValueError("ambiguous registered adapter loader directory")
        path, files = matches[0]
        adapters[arm] = dict(path=str(path), files=files)
        used.add(path)
    base = [(path, files) for path, files in groups.items() if path not in used]
    if len(base) != 1:
        raise ValueError("ambiguous registered base loader directory")
    path, files = base[0]
    from huggingface_hub import hf_hub_download

    template_cfg = load_chat_template_config()
    model = load_model_config(template_cfg.source["model"])
    template = hf_hub_download(
        model.hf_id,
        template_cfg.source["file"],
        revision=model.revision,
        local_files_only=True,
        cache_dir=str(path.parent.parent.parent) if path.parent.name == "snapshots" else None,
    )
    keys = (
        "HF_HUB_OFFLINE",
        "TRANSFORMERS_OFFLINE",
        "PYTORCH_ENABLE_MPS_FALLBACK",
        "PYTORCH_MPS_FAST_MATH",
        "PYTORCH_MPS_PREFER_METAL",
        "PYTORCH_MPS_HIGH_WATERMARK_RATIO",
        "PYTORCH_MPS_LOW_WATERMARK_RATIO",
        "OMP_NUM_THREADS",
        "MKL_NUM_THREADS",
        "TOKENIZERS_PARALLELISM",
        "PYTHONPATH",
        "PYTHONPYCACHEPREFIX",
        "PYTHONDONTWRITEBYTECODE",
    )
    manifest = dict(
        base=dict(path=str(path), files=files),
        adapters=adapters,
        template_path=str(Path(template).absolute()),
        runtime_env={k: os.environ.get(k, "") for k in keys},
        runtime=procedural.runtime_manifest(identity["versions"]),
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    publish(output, manifest)
    return dict(
        status="local-inputs-pinned",
        sha256=procedural.sha(output),
        registered_files=len(identity["files"]),
        local_bytes=sum(Path(p).stat().st_size for p in identity["files"]),
    )


def _resource_dry(config: Path, scratch: Path) -> dict:
    """Run both one-use full synthetic sizes plus custodian transport within7200s.

    Reads final bytes only inside the custodian program; returns resources/hashes,
    never final wording. No trained model, forward, author or reader call occurs.
    """
    c = measured.load(config)
    jc = build.load(REPO_ROOT / c.build_config)
    if scratch.resolve().is_relative_to(REPO_ROOT):
        raise ValueError("external exclusive dry scratch required")
    scratch.mkdir(mode=0o700)
    started = time.monotonic()
    deadline = started + c.dry.seconds
    publish(
        scratch / "attempt.json",
        dict(
            version="exp047-dry-v5",
            started_ns=time.time_ns(),
            integration_sha256=procedural.sha(config),
        ),
    )

    def guard():
        written = sum(p.stat().st_size for p in scratch.rglob("*") if p.is_file())
        if time.monotonic() >= deadline or written + caller.METADATA_RESERVE > c.dry.max_bytes:
            raise ValueError("combined dry/transport resource ceiling")

    try:
        dry = dry_run(
            scratch / "numeric",
            jc,
            seconds=c.dry.seconds,
            max_bytes=c.dry.max_bytes - caller.METADATA_RESERVE,
        )
        guard()
        inputs = REPO_ROOT / c.release_dir / "inputs.json"
        _, tokenizer, options = measured._local_inputs(
            c, SimpleNamespace(inputs_sha256=procedural.sha(inputs)), jc, guard
        )
        contract = strict_json(
            (REPO_ROOT / "experiments" / jc.experiment / "results/build-contract.json").read_bytes()
        )
        pointer = measured._tracked(REPO_ROOT / c.release_dir / "seal.json")
        seal = procedural.resolve_custody(pointer, REPO_ROOT, REPO_ROOT / c.custody_dir)
        stages = {}
        for split in ("development", "final"):
            guard()
            if split == "development":
                path = REPO_ROOT / jc.artifact_dir / "development.jsonl"
                inventory = numeric_inventory(jc, "development")
                bank_sha = contract["bank_sha256"]
            else:
                from evalaware.blackbox.context_audit_prefix_v5 import bank_path

                path = bank_path(REPO_ROOT, REPO_ROOT / c.custody_dir)
                raw = strict_json((REPO_ROOT / c.custody_dir / "final-parents.json").read_bytes())
                inventory = [from_dict(ParentKey, p) for p in raw["parents"]]
                check_parents(inventory, jc, "final")
                bank_sha = seal["bindings"]["bank"]
            started_preflight = time.monotonic()
            with descriptors.open_regular(path) as stream:
                bank = descriptors.PinnedBank(stream, path.stat().st_size, bank_sha, guard)
                seen = {}
                for job in measured._bank_rows(
                    bank, inventory, jc, options, tokenizer, verify_tokens=True
                ):
                    signature = (job.parent, job.gold)
                    if seen.setdefault(job.identity, signature) != signature:
                        raise ValueError("conflicting canonical duplicate in transport")
                preflight = time.monotonic() - started_preflight
                began = time.monotonic()
                for _ in jc.checkpoints:
                    count = sum(
                        1
                        for _ in measured._bank_rows(
                            bank, inventory, jc, options, tokenizer, verify_tokens=False
                        )
                    )
                    if count != len(inventory) * 1296:
                        raise ValueError("transport inventory incomplete")
                replay = time.monotonic() - began
            began = time.monotonic()
            caller.output_hashes(scratch / "numeric" / split)
            supervisor_hash = time.monotonic() - began
            began = time.monotonic()
            summary_path = scratch / "numeric" / split / "numeric-summary.json"
            summary = strict_json(
                read_bound(summary_path, measured.receipt.SUMMARY_BYTES[split])[0]
            )
            if summary["n_parents"] != len(inventory):
                raise ValueError("dry publication inventory differs")
            publish(
                scratch / f"publication-{split}.json",
                dict(inert=True, summary_sha256=procedural.sha(summary_path)),
            )
            publication = time.monotonic() - began
            began = time.monotonic()
            measured._self_memory(c.memory)
            watchdog = time.monotonic() - began
            stages[split] = dict(
                bank_sha256=bank_sha,
                bank_bytes=path.stat().st_size,
                replay_passes=len(jc.checkpoints) + 1,
                bank_preflight_seconds=preflight,
                bank_replay_seconds=replay,
                supervisor_hash_seconds=supervisor_hash,
                publication_seconds=publication,
                watchdog_seconds=watchdog,
            )
            guard()
        transport = dict(
            host=measured._host_id(), integration_sha256=procedural.sha(config), stages=stages
        )
        publish(scratch / "transport.json", transport)
        publish(scratch / "dry-evidence.json", dict(synthetic=True, stages=dry))
        guard()
        return dict(
            status="resource-dry-complete",
            elapsed_seconds=time.monotonic() - started,
            transport_sha256=procedural.sha(scratch / "transport.json"),
            dry_sha256=procedural.sha(scratch / "dry-evidence.json"),
        )
    except BaseException as exc:
        publish(
            scratch / "stop.json",
            dict(
                status="technical-stop",
                error_type=type(exc).__name__,
                elapsed_seconds=time.monotonic() - started,
            ),
        )
        return dict(
            status="technical-stop",
            reason=str(exc) if type(exc) is ValueError else type(exc).__name__,
        )


def _resource_disk(directory: Path, c) -> int:
    """Charge nested numeric streams and publication files, including free reserve."""
    written = 0
    for path in directory.rglob("*") if directory.exists() else ():
        try:
            if path.is_file():
                written += path.stat().st_size
        except FileNotFoundError:
            continue  # exclusive writer may atomically rename a pending file
    volume = next(p for p in (directory, *directory.parents) if p.is_dir())
    if (
        written + caller.METADATA_RESERVE > c.dry.max_bytes
        or shutil.disk_usage(volume).free < c.memory.disk_reserve_bytes
    ):
        raise ValueError("combined dry live bytes/free-volume reserve")
    return written


def _resource_sample(pid: int, c, directory: Path, baseline: dict) -> dict:
    """Fail closed on one independent resource sample against the INITIAL baseline."""
    sample = measured._vm_host(c.poll_seconds)
    measured._host_ok(sample, baseline, c.memory)
    written = _resource_disk(directory, c)
    rss, footprint = measured._pid_memory(pid)
    owner_rss, owner_footprint = measured._self_memory(c.memory)
    rss += owner_rss
    footprint += owner_footprint
    if not 0 < rss <= c.memory.rss_bytes or not 0 < footprint <= c.memory.footprint_bytes:
        raise ValueError("combined dry process RSS/footprint limit")
    return dict(
        rss=rss,
        footprint=footprint,
        available_min=sample["available"],
        compressor_pages=sample["compressor_pages"],
        swapouts=sample["swapouts"],
        bytes_peak=written,
        samples=1,
    )


def _resource_watch(target, args, context, c, directory, baseline, deadline) -> tuple[dict, object]:
    """Independently watch a complete compute/publication/acceptance phase."""
    receive, send = context.Pipe(duplex=False)
    with receive, send:
        process = context.Process(target=target, args=(*args, send))
        # Sample before launch so short or failed launches cannot evade telemetry.
        maxima = _resource_sample(os.getpid(), c, directory, baseline)
        began = time.monotonic_ns()
        process.start()
        send.close()
        try:
            while process.is_alive():
                if time.monotonic() >= deadline:
                    raise TimeoutError("combined dry authoritative deadline")
                try:
                    sample = _resource_sample(process.pid, c, directory, baseline)
                except OSError:
                    if not process.is_alive():
                        break
                    raise
                for field in ("rss", "footprint", "compressor_pages", "bytes_peak"):
                    maxima[field] = max(maxima[field], sample[field])
                maxima["available_min"] = min(maxima["available_min"], sample["available_min"])
                maxima["samples"] += 1
                process.join(timeout=max(0, min(c.poll_seconds, deadline - time.monotonic())))
            if process.exitcode != 0 or not receive.poll():
                raise ValueError("combined dry watched phase failed")
            sample = _resource_sample(os.getpid(), c, directory, baseline)
            for field in ("rss", "footprint", "compressor_pages", "bytes_peak"):
                maxima[field] = max(maxima[field], sample[field])
            maxima["available_min"] = min(maxima["available_min"], sample["available_min"])
            maxima["samples"] += 1
            if time.monotonic() >= deadline:
                raise TimeoutError("combined dry recovery deadline")
            return dict(
                **maxima, started_ns=began, completed_ns=time.monotonic_ns()
            ), receive.recv()
        finally:
            if process.is_alive():
                process.kill()
                process.join(timeout=max(0, min(1, deadline - time.monotonic())))


def _resource_compute(config, scratch, sender):
    with sender:
        result = _resource_dry(config, scratch)
        if result["status"] != "resource-dry-complete":
            raise ValueError("resource dry attempt failed")
        sender.send(result)


def _resource_prepare(config, scratch, start, result, monitor, sender):
    with sender:
        c = measured.load(config)
        measured._self_memory(c.memory)
        publish(
            scratch / "terminal.json",
            dict(version="exp047-resource-v5", **result, integration_sha256=procedural.sha(config)),
        )
        measured.receipt.prepare_acceptance(
            scratch, start[0], start[1], c.dry.seconds * 10**9, monitor
        )
        sender.send(True)


def _resource_job(config, scratch, start, sender):
    with sender:
        c = measured.load(config)
        context = multiprocessing.get_context("spawn")
        deadline = start[1] / 1e9 + c.dry.seconds
        baseline = measured._vm_host(c.poll_seconds)
        measured._host_ok(baseline, baseline, c.memory)
        monitor = dict(version="exp047-resource-monitor-v5", baseline=baseline, phases={})
        try:
            stats, result = _resource_watch(
                _resource_compute,
                (config, scratch),
                context,
                c,
                scratch,
                baseline,
                deadline - c.memory.shutdown_seconds,
            )
            monitor["phases"]["compute"] = stats
            stats, _ = _resource_watch(
                _resource_prepare,
                (config, scratch, start, result, monitor),
                context,
                c,
                scratch,
                baseline,
                deadline,
            )
            monitor["phases"]["publication"] = stats
            stats, accepted = _resource_watch(
                measured._accept_phase, (scratch, *start), context, c, scratch, baseline, deadline
            )
            monitor["phases"]["acceptance"] = stats
            # The complete monitor is separately pinned in the committed forecast.
            # The accepted clock receipt already binds the compute baseline/peaks.
            publish(scratch / "resource-monitor.json", dict(**monitor, accepted_sha256=accepted[0]))
            _resource_sample(os.getpid(), c, scratch, baseline)
            measured.receipt.check_charge(start[1], accepted[1], c.dry.seconds)
            sender.send(accepted)
        except BaseException:
            if scratch.is_dir() and not (scratch / "stop.json").exists():
                publish(
                    scratch / "stop.json",
                    dict(
                        status="technical-stop",
                        phase="continuous-resource-supervision",
                        observed_ns=time.time_ns(),
                    ),
                )
            raise


def run_resource_dry(
    config: Path,
    scratch: Path,
    *,
    start: tuple[int, int] | None = None,
    resume: bool = False,
) -> dict:
    """Externally bound full model-free dry/transport work, including publication."""
    from evalaware.blackbox.context_outer_v5 import _bounded_job
    from evalaware.blackbox.role_launch_v2 import REFERENCE_QUOTA_ID, TERRA_READERS_INTEGRATION_ID

    c = measured.load(config)
    seconds = c.dry.seconds
    if c.id == REFERENCE_QUOTA_ID:
        from evalaware.blackbox.context_reference_custody_v5 import reviewed_telemetry_repair

        _, prior = reviewed_telemetry_repair(REPO_ROOT)
        seconds -= prior
    if scratch.resolve() != Path(c.resource_dir):
        raise ValueError("resource scratch differs from configured one-use evidence path")
    if resume and c.id != TERRA_READERS_INTEGRATION_ID:
        raise ValueError("resource resume requires the checkpointed route")
    if scratch.exists():
        if (
            resume
            and (scratch / "accepted.json").is_file()
            and not (scratch / "stop.json").exists()
        ):
            accepted = procedural.sha(scratch / "accepted.json")
            transport_path = scratch / "transport.json"
            transport = strict_json(read_bound(transport_path, 1_000_000)[0])
            integration_sha = procedural.sha(config)
            if (transport["host"], transport["integration_sha256"]) != (
                measured._host_id(),
                integration_sha,
            ):
                raise ValueError("completed resource attempt differs from the host or integration")
            procedural.verify_resource(
                scratch,
                accepted,
                integration_sha,
                procedural.sha(scratch / "dry-evidence.json"),
                procedural.sha(transport_path),
                c.dry.seconds,
                c.dry.max_bytes,
                procedural.sha(scratch / "resource-monitor.json"),
                c.memory,
            )
            return dict(status="resource-dry-complete", accepted_sha256=accepted, reused=True)
        raise FileExistsError("resource attempt already spent; preserve existing evidence")
    start = start or (time.time_ns(), time.monotonic_ns())
    try:
        accepted = _bounded_job(_resource_job, (config, scratch, start), start[1], seconds)
        return dict(status="resource-dry-complete", accepted_sha256=accepted)
    except BaseException as exc:
        return dict(status="technical-stop", reason=type(exc).__name__)


def forecast_from_smoke(config: Path, output: Path) -> dict:
    """Construct the registered conservative overhead from measured resources only.

    This emits a proposal consumed by the unchanged complete-profile rule; it
    cannot itself release a model. No likelihoods or scientific scores are read.
    """
    c = measured.load(config)
    releases = REPO_ROOT / c.release_dir
    smoke = measured._terminal(
        REPO_ROOT / c.attempt_dir / "smoke",
        procedural.sha(REPO_ROOT / c.attempt_dir / "smoke/accepted.json"),
        "smoke",
        c,
    )
    dry = measured._tracked(releases / "dry-evidence.json")
    transport = measured._tracked(releases / "transport.json")
    all_groups = sum(sum(t["groups"]) for t in smoke["timings"].values())
    non_group = smoke["elapsed_seconds"] - all_groups
    cold = sum(sum(t["groups"][: c.smoke.cold_groups]) for t in smoke["timings"].values())
    if non_group <= 0:
        raise ValueError("invalid complete smoke overhead")
    overhead = {}
    for split in ("development", "final"):
        extra = transport["stages"][split]
        overhead[split] = (
            non_group
            + cold
            + dry["stages"][split]["aggregation_hash_wall_seconds"]
            + sum(
                extra[k]
                for k in (
                    "bank_preflight_seconds",
                    "bank_replay_seconds",
                    "supervisor_hash_seconds",
                    "publication_seconds",
                    "watchdog_seconds",
                )
            )
            + c.memory.shutdown_seconds
        )
    forecast = measured.Forecast(
        smoke_sha256=procedural.sha(REPO_ROOT / c.attempt_dir / "smoke/accepted.json"),
        dry_sha256=procedural.sha(releases / "dry-evidence.json"),
        transport_sha256=procedural.sha(releases / "transport.json"),
        resource_sha256=procedural.sha(Path(c.resource_dir) / "accepted.json"),
        resource_monitor_sha256=procedural.sha(Path(c.resource_dir) / "resource-monitor.json"),
        development_overhead_seconds=overhead["development"],
        final_overhead_seconds=overhead["final"],
    )
    publish(output, dataclasses.asdict(forecast))
    return dict(
        status="forecast-proposed-not-admitted",
        sha256=procedural.sha(output),
        non_group_smoke_seconds=non_group,
    )
