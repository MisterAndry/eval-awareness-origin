"""Unreleased local EXP-047 integration. See the ADR-0051 admission packet."""

import ctypes
import dataclasses
import gc
import json
import math
import multiprocessing
import os
import platform
import re
import resource
import shutil
import subprocess
import time
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from evalaware.blackbox import context_judgment as build
from evalaware.blackbox import context_judgment_caller as caller
from evalaware.blackbox.context_judgment_dry import dry_run, numeric_inventory
from evalaware.data.context_judgment import cells
from evalaware.stats.context_judgment_final import ParentKey, check_parents, logical_item
from evalaware.utils.config import ModelConfig, from_dict, load_yaml
from evalaware.utils.paths import REPO_ROOT

MODES = ("smoke", "development", "final")


@dataclasses.dataclass(frozen=True)
class Memory:
    rss_bytes: int
    footprint_bytes: int
    driver_bytes: int
    driver_fraction: float
    host_available_bytes: int
    disk_reserve_bytes: int
    shutdown_seconds: int


@dataclasses.dataclass(frozen=True)
class Smoke(caller.Limits):
    prompt_token: int
    cold_length: int
    cold_groups: int
    min_length: int
    max_length: int
    soak_groups: int
    tail_groups: int


@dataclasses.dataclass(frozen=True)
class Dry:
    seconds: int
    max_bytes: int


@dataclasses.dataclass(frozen=True)
class Integration:
    id: str
    build_config: str
    build_contract_sha256: str
    release_dir: str
    attempt_dir: str
    poll_seconds: float
    memory: Memory
    smoke: Smoke
    development: caller.Limits
    final: caller.Limits
    dry: Dry


@dataclasses.dataclass(frozen=True)
class Release:
    mode: str
    integration_sha256: str
    review_sha256: str
    host: str
    custody_sha256: str
    bank_sha256: str
    parents_sha256: str
    smoke_sha256: str
    development_sha256: str
    forecast_sha256: str


@dataclasses.dataclass(frozen=True)
class Review:
    verdict: str
    head: str
    integration_sha256: str


@dataclasses.dataclass(frozen=True)
class Forecast:
    smoke_sha256: str
    dry_sha256: str
    development_overhead_seconds: float
    final_overhead_seconds: float


def load(path: Path) -> Integration:
    """Load the strict integration configuration and enforce the packet's ceilings."""
    c = from_dict(Integration, load_yaml(path))
    build._typed(c, Integration)
    if (
        c.id != "exp047-caller-integration-v1"
        or not caller.HEX.fullmatch(c.build_contract_sha256)
        or not 0 < c.poll_seconds <= 0.1
        or not 0 < c.memory.rss_bytes <= 40 * 2**30
        or not 0 < c.memory.footprint_bytes <= 40 * 2**30
        or not 0 < c.memory.driver_bytes <= 32 * 2**30
        or not 0 < c.memory.driver_fraction <= 0.8
        or c.memory.host_available_bytes < 16 * 2**30
        or c.memory.disk_reserve_bytes < 2**30
        or not 0 < c.memory.shutdown_seconds < c.smoke.seconds
        or c.smoke != Smoke(1200, 10000000, 6066, 198, 290, 4, 3, 512, 128, 32)
        or c.development != caller.Limits(7200, 100000000, 93312)
        or c.final != caller.Limits(172800, 1000000000, 2985984)
        or not 0 < c.dry.seconds <= 7200
        or not 0 < c.dry.max_bytes <= 1100000000
    ):
        raise ValueError("changed integration envelope")
    for path_text in (c.build_config, c.release_dir, c.attempt_dir):
        p = Path(path_text)
        if (
            p.is_absolute()
            or ".." in p.parts
            or not (REPO_ROOT / p).resolve().is_relative_to(REPO_ROOT)
        ):
            raise ValueError("invalid integration path")
    return c


def _strict_json(raw: bytes) -> dict:
    def pairs(values: list[tuple[str, object]]) -> dict:
        result = dict(values)
        if len(result) != len(values):
            raise ValueError("duplicate JSON fields")
        return result

    value = json.loads(raw, object_pairs_hook=pairs)
    if type(value) is not dict:
        raise ValueError("JSON object required")
    return value


def _git(*args: str) -> bytes:
    return subprocess.check_output(["git", *args], cwd=REPO_ROOT, timeout=30)


def _tracked(path: Path, expected: str = "") -> dict:
    rel = path.resolve().relative_to(REPO_ROOT).as_posix()
    data = path.read_bytes()
    if _git("show", f"HEAD:{rel}") != data or (expected and build.sha(path) != expected):
        raise ValueError("receipt is not bound to the committed admission")
    return _strict_json(data)


def smoke_lengths(c: Smoke) -> tuple[int, ...]:
    """Return the fixed cold, sweep, maximum-length soak and recovery schedule."""
    return (
        (c.cold_length,) * c.cold_groups
        + tuple(range(c.min_length, c.max_length + 1))
        + (c.max_length,) * c.soak_groups
        + (c.cold_length,) * c.tail_groups
    )


def _host_id() -> str:
    return build.digest(
        dict(
            node=platform.node(),
            system=platform.system(),
            machine=platform.machine(),
            kernel=platform.release(),
            os=platform.mac_ver()[0],
        )
    )


def _terminal(directory: Path, expected: str, mode: str) -> dict:
    path = directory / "terminal.json"
    if (
        (directory / "stop.json").exists()
        or not caller.HEX.fullmatch(expected)
        or build.sha(path) != expected
    ):
        raise ValueError("missing or stopped prerequisite attempt")
    value = _strict_json(path.read_bytes())
    accepted = _strict_json((directory / "accepted.json").read_bytes())
    charged = accepted.get("charged_wall_seconds")
    if (
        set(accepted) != {"sha256", "charged_wall_seconds"}
        or accepted["sha256"] != expected
        or type(charged) not in {int, float}
        or not math.isfinite(charged)
        or charged < value["elapsed_seconds"]
    ):
        raise ValueError("terminal acceptance or wall accounting differs")
    if value["mode"] != mode or value["host"] != _host_id():
        raise ValueError("prerequisite mode or host differs")
    value["elapsed_seconds"] = charged
    return value


def _forecast_limits(
    c: Integration, jc: build.JudgmentConfig, release: Release, releases: Path, attempts: Path
) -> caller.Limits:
    smoke = _terminal(attempts / "smoke", release.smoke_sha256, "smoke")
    if (
        smoke["integration_sha256"] != release.integration_sha256
        or smoke["review_sha256"] != release.review_sha256
        or smoke["reserved_sequences"] != c.smoke.max_sequences
        or smoke["completed_sequences"] != c.smoke.max_sequences
        or not 0 < smoke["elapsed_seconds"] <= c.smoke.seconds
        or not 0 < smoke["bytes"] <= c.smoke.max_bytes
    ):
        raise ValueError("incomplete smoke admission")
    f = from_dict(Forecast, _tracked(releases / "forecast.json", release.forecast_sha256))
    build._typed(f, Forecast)
    if f.smoke_sha256 != release.smoke_sha256 or not caller.HEX.fullmatch(f.dry_sha256):
        raise ValueError("forecast is not bound to smoke and dry-path evidence")
    dry = _tracked(releases / "dry-evidence.json", f.dry_sha256)
    if dry.get("synthetic") is not True or set(dry.get("stages", {})) != {"development", "final"}:
        raise ValueError("model-free full-scale evidence required")
    overheads = (f.development_overhead_seconds, f.final_overhead_seconds)
    measured_loads = sum(
        smoke["timings"][arm]["load_seconds"] + smoke["timings"][arm]["unload_seconds"]
        for arm in jc.checkpoints
    )
    dev = final = 0.0
    lengths = smoke_lengths(c.smoke)
    cold_seconds = 0.0
    for arm in jc.checkpoints:
        times = smoke["timings"][arm]["groups"]
        if len(times) != len(lengths) or any(not math.isfinite(t) or t <= 0 for t in times):
            raise ValueError("incomplete group timing schedule")
        cold_seconds += sum(times[: c.smoke.cold_groups])
        tail = times[c.smoke.cold_groups :]
        dev += (jc.max_sequences // (3 * len(jc.checkpoints))) * max(
            t
            for n, t in zip(lengths[c.smoke.cold_groups :], tail, strict=True)
            if 218 <= n <= 290 or n == 512
        )
        final += (jc.final_spec.max_sequences // (3 * len(jc.checkpoints))) * max(tail)
    for split, overhead in zip(("development", "final"), overheads, strict=True):
        dry_stage = dry["stages"][split]
        split_limit = getattr(c, split)
        dry_overhead = dry_stage["aggregation_hash_wall_seconds"]
        minimum = measured_loads + cold_seconds + smoke["admission_seconds"] + dry_overhead
        if (
            dry_stage["logical_records"] != split_limit.max_sequences // 3
            or dry_stage["completed_sequences"] != split_limit.max_sequences
            or not math.isfinite(dry_overhead)
            or dry_overhead <= 0
            or not math.isfinite(overhead)
            or overhead <= minimum
        ):
            raise ValueError(
                "forecast must reserve observed admission, load, cold and dry overhead"
            )
    if (
        smoke["elapsed_seconds"] + 1.25 * (overheads[0] + dev) > c.development.seconds
        or c.development.seconds + 1.25 * (overheads[1] + final) > c.final.seconds
        or c.smoke.max_sequences + c.development.max_sequences > 100000
    ):
        raise ValueError("complete-profile forecast exceeds the envelope")
    if release.mode == "development":
        return dataclasses.replace(
            c.development,
            seconds=math.floor(c.development.seconds - smoke["elapsed_seconds"]),
            max_bytes=c.development.max_bytes - smoke["bytes"],
        )
    prior = _terminal(attempts / "development", release.development_sha256, "development")
    if (
        prior["integration_sha256"] != release.integration_sha256
        or prior["review_sha256"] != release.review_sha256
        or prior["custody_sha256"] != release.custody_sha256
        or prior["decision"] != "freeze-eligible"
        or prior["logical_records"] != jc.max_sequences // 3
        or prior["completed_sequences"] != c.development.max_sequences
        or not 0 < prior["elapsed_seconds"] <= c.development.seconds - smoke["elapsed_seconds"]
    ):
        raise ValueError("frozen complete development candidate required")
    return dataclasses.replace(
        c.final,
        seconds=math.floor(c.final.seconds - smoke["elapsed_seconds"] - prior["elapsed_seconds"]),
    )


def _admit(path: Path, c: Integration, mode: str) -> tuple[Release, caller.Limits, Path]:
    releases, attempts = (REPO_ROOT / p for p in (c.release_dir, c.attempt_dir))
    if mode not in MODES or not (releases / f"{mode}.json").is_file():
        raise ValueError("EXP-047 measured mode is unreleased")
    if _git("status", "--porcelain"):
        raise ValueError("clean committed tree required")
    integration_sha = build.sha(path)
    if _git("show", f"HEAD:{path.resolve().relative_to(REPO_ROOT)}") != path.read_bytes():
        raise ValueError("integration configuration is not committed")
    release = from_dict(Release, _tracked(releases / f"{mode}.json"))
    build._typed(release, Release)
    if (
        release.mode != mode
        or release.integration_sha256 != integration_sha
        or release.host != _host_id()
        or any(
            not caller.HEX.fullmatch(x) for x in (release.review_sha256, release.integration_sha256)
        )
    ):
        raise ValueError("release mode, host or integration identity changed")
    review = from_dict(Review, _tracked(releases / "preuse.json", release.review_sha256))
    build._typed(review, Review)
    if (
        review.verdict != "PASS"
        or review.integration_sha256 != integration_sha
        or not re.fullmatch(r"[a-f0-9]{40}", review.head)
    ):
        raise ValueError("exact pre-use review PASS required")
    _git("merge-base", "--is-ancestor", review.head, "HEAD")
    if _git("diff", review.head, "HEAD", "--", "src", "scripts", "tests", "configs"):
        raise ValueError("unreviewed implementation changes")
    jc = build.load(REPO_ROOT / c.build_config)
    contract = REPO_ROOT / "experiments" / jc.experiment / "results/build-contract.json"
    if build.sha(contract) != c.build_contract_sha256:
        raise ValueError("unscored build contract differs")
    pinned = _strict_json(contract.read_bytes())
    if build.sha(REPO_ROOT / c.build_config) != pinned["config_sha256"] or any(
        build.sha(REPO_ROOT / rel) != expected
        for rel, expected in pinned["implementation_files"].items()
    ):
        raise ValueError("bound unscored inputs changed")
    dependencies = (
        release.custody_sha256,
        release.bank_sha256,
        release.parents_sha256,
        release.smoke_sha256,
        release.development_sha256,
        release.forecast_sha256,
    )
    if mode == "smoke":
        if any(dependencies):
            raise ValueError("shape-only smoke has no scientific dependencies")
        return release, c.smoke, attempts
    optional_absent = {2, 4} if mode == "development" else set()
    if any(
        (bool(value) if i in optional_absent else not caller.HEX.fullmatch(value))
        for i, value in enumerate(dependencies)
    ):
        raise ValueError("incomplete mode-specific release dependencies")
    custody = build.custody_receipt(_tracked(releases / "custody.json", release.custody_sha256), jc)
    expected = pinned["bank_sha256"] if mode == "development" else custody.bank_sha256
    if release.bank_sha256 != expected:
        raise ValueError("bank digest differs from its admission")
    return release, _forecast_limits(c, jc, release, releases, attempts), attempts


def _vm_host(timeout: float) -> dict:
    deadline = time.monotonic() + timeout

    def query(*cmd: str) -> str:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError("host telemetry sample deadline")
        return subprocess.check_output(cmd, text=True, timeout=remaining)

    pressure = query("/usr/sbin/sysctl", "-n", "kern.memorystatus_vm_pressure_level").strip()
    free = query("/usr/bin/memory_pressure", "-Q")
    total = re.search(r"The system has (\d+) ", free)
    percent = re.search(r"System-wide memory free percentage: (\d+)%", free)
    vm = query("/usr/bin/vm_stat")
    swap = re.search(r"^Swapouts:\s+(\d+)\.$", vm, re.MULTILINE)
    compression = re.search(r"^Pages occupied by compressor:\s+(\d+)\.$", vm, re.MULTILINE)
    if not all((total, percent, swap, compression)) or not 0 <= int(percent[1]) <= 100:
        raise ValueError("host telemetry unavailable")
    return dict(
        available=int(total[1]) * int(percent[1]) // 100,
        normal=pressure == "1",
        swapouts=int(swap[1]),
        compressor_pages=int(compression[1]),
    )


class _Rusage(ctypes.Structure):
    # Darwin sys/resource.h rusage_info_v0. Resident size and footprint overlap.
    _fields_ = [("uuid", ctypes.c_ubyte * 16)] + [
        (name, ctypes.c_uint64)
        for name in (
            "user",
            "system",
            "package_wake",
            "interrupt_wake",
            "pageins",
            "wired",
            "rss",
            "footprint",
            "start",
            "exit",
        )
    ]


def _pid_memory(pid: int) -> tuple[int, int]:
    usage = _Rusage()
    libproc = ctypes.CDLL("/usr/lib/libproc.dylib", use_errno=True)
    if libproc.proc_pid_rusage(pid, 0, ctypes.byref(usage)) != 0:
        raise OSError(ctypes.get_errno(), "process memory telemetry unavailable")
    return usage.rss, usage.footprint


def _host_ok(sample: dict, baseline: dict, memory: Memory) -> None:
    if (
        not sample["normal"]
        or sample["available"] < memory.host_available_bytes
        or sample["swapouts"] != baseline["swapouts"]
    ):
        raise ValueError("host memory pressure, reserve or swap limit")


def _bank_rows(
    path: Path,
    inventory: list[ParentKey],
    c: build.JudgmentConfig,
    options: list,
    tokenizer,
    *,
    verify_tokens: bool,
) -> Iterator[caller.Job]:
    with path.open("rb") as stream:
        for parent in inventory:
            for cell in cells(c, parent):
                raw = stream.readline(16385)
                if not raw.endswith(b"\n") or len(raw) > 16384:
                    raise ValueError("missing or oversized bank row")
                row = _strict_json(raw)
                metadata = logical_item(cell, cell.key)
                if any(row[k] != value for k, value in metadata.items()):
                    raise ValueError("bank logical row, label or factor differs")
                pids = row["prompt_ids"]
                if (
                    type(pids) is not list
                    or not 0 < len(pids) <= c.max_tokens - c.candidate_tokens
                    or any(type(i) is not int or not 0 <= i < len(tokenizer) for i in pids)
                    or row["options"] != options
                ):
                    raise ValueError("bank token bounds or codes differ")
                if verify_tokens and any(
                    build.assay.continuation_ids(tokenizer, row["prompt"], code) != (pids, ids)
                    for code, ids in zip(c.codes, options, strict=True)
                ):
                    raise ValueError("rendered canonical prefix or continuation differs")
                identity = build.digest(dict(prompt_ids=pids, options=options))
                if row["unique"] != identity:
                    raise ValueError("bank canonical identity differs")
                yield caller.Job(
                    parent.parent, cell.gold_code, identity, dict(prompt_ids=pids, options=options)
                )
        if stream.read(1):
            raise ValueError("extra bank rows")


def _worker(
    c: Integration,
    release: Release,
    limits: caller.Limits,
    directory: Path,
    deadline: float,
    supervisor: int,
    counters,
) -> None:
    def guard() -> None:
        if os.getppid() != supervisor or time.monotonic() >= deadline:
            raise TimeoutError("worker ownership or deadline lost")

    guard()
    started = time.monotonic()

    def account(reserved: int, completed: int) -> None:
        counters[0], counters[1] = reserved, completed

    jc = build.load(REPO_ROOT / c.build_config)
    manifest, tokenizer, _ = build.local_identity(jc)
    audit = REPO_ROOT / "experiments" / jc.experiment / "results/build-admission.json"
    contract = _strict_json((audit.parent / "build-contract.json").read_bytes())
    if build.sha(audit) != contract["audit_sha256"]:
        raise ValueError("development audit differs")
    options = _strict_json(audit.read_bytes())["canonical_options"]
    if any(
        tokenizer.decode(ids, skip_special_tokens=False) != code
        for ids, code in zip(options, jc.codes, strict=True)
    ):
        raise ValueError("canonical decode changed")
    bank = None
    if release.mode == "smoke":
        if (
            not 0 <= c.smoke.prompt_token < len(tokenizer)
            or c.smoke.prompt_token in tokenizer.all_special_ids
        ):
            raise ValueError("shape-only prompt token is not ordinary")

        def jobs() -> Iterator[caller.Job]:
            for i, length in enumerate(smoke_lengths(c.smoke)):
                yield caller.Job(
                    0,
                    0,
                    caller.fixture_identity(i),
                    dict(
                        prompt_ids=[c.smoke.prompt_token] * (length - jc.candidate_tokens),
                        options=options,
                    ),
                )

        logical = len(smoke_lengths(c.smoke))
        inventory = []
    else:
        artifact = REPO_ROOT / jc.artifact_dir
        if release.mode == "development":
            bank = artifact / "development.jsonl"
            inventory = numeric_inventory(jc, "development")
        else:
            custody = artifact / "custody"
            bank = custody / "final.jsonl"
            parent_path = custody / "final-parents.json"
            if (
                parent_path.stat().st_size > 1000000
                or build.sha(parent_path) != release.parents_sha256
            ):
                raise ValueError("sealed parent inventory differs")
            raw = _strict_json(parent_path.read_bytes())
            if set(raw) != {"parents"}:
                raise ValueError("unexpected sealed inventory")
            inventory = [from_dict(ParentKey, p) for p in raw["parents"]]
            for parent in inventory:
                build._typed(parent, ParentKey)
        check_parents(inventory, jc, release.mode)
        if bank.stat().st_size > len(inventory) * 1296 * 16384:
            raise ValueError("sealed input byte bound exceeded")
        if build.sha(bank) != release.bank_sha256:
            raise ValueError("sealed bank digest differs")
        logical = 1296 * len(inventory)
        signatures = {}
        for job in _bank_rows(bank, inventory, jc, options, tokenizer, verify_tokens=True):
            guard()
            signature = (job.parent, job.gold)
            if signatures.setdefault(job.identity, signature) != signature:
                raise ValueError("conflicting canonical duplicate")
        del signatures

        def jobs() -> Iterator[caller.Job]:
            yield from _bank_rows(bank, inventory, jc, options, tokenizer, verify_tokens=False)

    guard()
    admission_seconds = time.monotonic() - started

    import torch
    from transformers import AutoModelForCausalLM

    from evalaware.activations.extract import merge_adapter
    from evalaware.blackbox.content_termination import validate_trace

    if not torch.backends.mps.is_available():
        raise ValueError("MPS required")
    recommended = torch.mps.recommended_max_memory()
    driver_cap = min(c.memory.driver_bytes, int(c.memory.driver_fraction * recommended))
    if recommended <= 0 or driver_cap <= 0:
        raise ValueError("MPS recommendation unavailable")
    torch.mps.set_per_process_memory_fraction(driver_cap / recommended)
    peak = 0

    def device_guard() -> None:
        nonlocal peak
        guard()
        allocated = torch.mps.current_allocated_memory()
        driver = torch.mps.driver_allocated_memory()
        peak = max(peak, driver)
        if not 0 <= allocated <= driver <= driver_cap:
            raise ValueError("MPS driver memory limit")
        if resource.getrusage(resource.RUSAGE_SELF).ru_maxrss > c.memory.rss_bytes:
            raise ValueError("worker RSS high-water limit")

    @contextmanager
    def checkpoint(arm: str) -> Iterator[caller.Scorer]:
        device_guard()
        cfg = from_dict(ModelConfig, manifest["models"][arm])
        model = AutoModelForCausalLM.from_pretrained(
            cfg.hf_id, revision=cfg.revision, dtype=torch.bfloat16, local_files_only=True
        )
        device_guard()
        if cfg.adapter:
            model = merge_adapter(model, cfg)
        device_guard()
        model = model.to("mps").eval()
        if not hasattr(model, "model") or not hasattr(model, "lm_head"):
            raise ValueError("reviewed selected-row head path required")
        torch.mps.synchronize()
        device_guard()

        def score(job: caller.Job, done) -> dict:
            value = {"S": [], "S_end": [], "E": []}
            for ids in job.item["options"]:
                device_guard()
                torch.mps.synchronize()
                guard()
                trace = build.assay.sequence_trace(
                    model,
                    job.item["prompt_ids"],
                    ids,
                    eos_id=jc.eos_token_id,
                    newline_id=jc.newline_token_id,
                    device="mps",
                    max_tokens=jc.max_tokens,
                )
                torch.mps.synchronize()
                validate_trace(trace, job.item["prompt_ids"], ids)
                value["S"].append(trace["S"])
                value["S_end"].append(trace["S_end"])
                value["E"].append(trace["steps"][-1]["eos_logp"])
                device_guard()
                done()
            return value

        try:
            yield score
        finally:
            model = None
            gc.collect()
            torch.mps.empty_cache()
            torch.mps.synchronize()
            device_guard()
            if torch.mps.current_allocated_memory() != 0:
                raise ValueError("MPS tensor allocation did not recover after unload")

    info = caller.execute(
        directory,
        jc.checkpoints,
        jobs,
        checkpoint,
        logical_per_checkpoint=logical,
        limits=limits,
        deadline=deadline,
        guard=guard,
        shape_only=release.mode == "smoke",
        accounting=account,
    )
    if release.mode != "smoke":
        if build.sha(bank) != release.bank_sha256:
            raise ValueError("bank changed during scoring")
        summary = caller.summarize_output(directory, inventory, jc, release.mode, jobs())
        data = caller.json_bytes(summary)
        guard()
        if len(data) + info["bytes"] + caller.METADATA_RESERVE > limits.max_bytes:
            raise ValueError("summary exceeds byte limit")
        caller.publish(directory / "summary.json", summary)
        info.update(
            decision=summary["decision"], summary_sha256=build.sha(directory / "summary.json")
        )
    info.update(
        driver_peak_bytes=peak,
        recommended_driver_bytes=recommended,
        rss_peak_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        admission_seconds=admission_seconds,
        streams=caller.output_hashes(directory),
    )
    guard()
    caller.publish(directory / "worker.json", info)


def run(path: Path, mode: str) -> None:
    """Require committed mode-specific release and supervise one local measured attempt."""
    started = time.monotonic()
    c = load(path)
    release, limits, root = _admit(path, c, mode)
    if (
        platform.system() != "Darwin"
        or platform.machine() != "arm64"
        or any(os.environ.get(key) != "1" for key in ("HF_HUB_OFFLINE", "TRANSFORMERS_OFFLINE"))
        or os.environ.get("PYTORCH_ENABLE_MPS_FALLBACK", "0") != "0"
    ):
        raise ValueError("offline Apple Silicon MPS without fallback required")
    root.mkdir(parents=True, exist_ok=True)
    if shutil.disk_usage(root).free < limits.max_bytes + c.memory.disk_reserve_bytes:
        raise ValueError("disk reserve unavailable")
    directory = root / mode
    directory.mkdir(mode=0o700)
    caller.sync_dir(root)
    caller.publish(directory / "attempt.json", dataclasses.asdict(release))
    deadline = started + limits.seconds
    process = None
    completed = False
    context = multiprocessing.get_context("spawn")
    counters = context.Array("Q", 2, lock=False)
    try:
        baseline = _vm_host(c.poll_seconds)
        _host_ok(baseline, baseline, c.memory)
        worker_deadline = deadline - c.memory.shutdown_seconds
        if time.monotonic() >= worker_deadline:
            raise TimeoutError("attempt admission spent deadline")
        process = context.Process(
            target=_worker,
            args=(c, release, limits, directory, worker_deadline, os.getpid(), counters),
        )
        process.start()
        maxima = dict(rss=0, footprint=0, compressor_pages=0, samples=0)
        available_min = baseline["available"]
        while process.is_alive():
            tick = time.monotonic()
            if tick >= worker_deadline:
                raise TimeoutError("external attempt deadline")
            sample = _vm_host(c.poll_seconds)
            _host_ok(sample, baseline, c.memory)
            try:
                rss, footprint = _pid_memory(process.pid)
            except OSError:
                if not process.is_alive():
                    break
                raise
            owner_rss, owner_footprint = _pid_memory(os.getpid())
            rss += owner_rss
            footprint += owner_footprint
            if rss > c.memory.rss_bytes or footprint > c.memory.footprint_bytes:
                raise ValueError("sampled RSS or physical footprint limit")
            available_min = min(available_min, sample["available"])
            maxima["rss"] = max(maxima["rss"], rss)
            maxima["footprint"] = max(maxima["footprint"], footprint)
            maxima["compressor_pages"] = max(maxima["compressor_pages"], sample["compressor_pages"])
            maxima["samples"] += 1
            process.join(
                timeout=max(
                    0.0,
                    min(
                        c.poll_seconds - (time.monotonic() - tick),
                        worker_deadline - time.monotonic(),
                    ),
                )
            )
        if process.exitcode != 0 or maxima["samples"] == 0:
            raise ValueError("worker failed or no independent telemetry")
        recovery = _vm_host(c.poll_seconds)
        _host_ok(recovery, baseline, c.memory)
        info = _strict_json((directory / "worker.json").read_bytes())
        if caller.output_hashes(directory) != info["streams"]:
            raise ValueError("worker output digests changed")
        written = sum(p.stat().st_size for p in directory.iterdir())
        elapsed = time.monotonic() - started
        if elapsed >= limits.seconds or written + caller.METADATA_RESERVE > limits.max_bytes:
            raise ValueError("terminal publication reserve exceeded")
        caller.publish(
            directory / "terminal.json",
            dict(
                **{key: value for key, value in info.items() if key != "bytes"},
                mode=mode,
                host=release.host,
                integration_sha256=release.integration_sha256,
                review_sha256=release.review_sha256,
                custody_sha256=release.custody_sha256,
                elapsed_seconds=elapsed,
                bytes=written + caller.METADATA_RESERVE,
                host_memory=dict(
                    **maxima, available_min=available_min, baseline=baseline, recovery=recovery
                ),
            ),
        )
        if (
            time.monotonic() >= deadline
            or sum(p.stat().st_size for p in directory.iterdir()) > limits.max_bytes
        ):
            raise ValueError("terminal publication exceeded attempt envelope")
        caller.publish(
            directory / "accepted.json",
            dict(
                sha256=build.sha(directory / "terminal.json"),
                charged_wall_seconds=time.monotonic() - started,
            ),
        )
        if time.monotonic() >= deadline:
            raise TimeoutError("acceptance publication exceeded attempt deadline")
        completed = True
    finally:
        if not completed:
            if process is not None and process.is_alive():
                process.kill()
                process.join(timeout=max(0.0, min(1.0, deadline - time.monotonic())))
            caller.publish(
                directory / "stop.json",
                dict(
                    status="technical-stop",
                    mode=mode,
                    observed_reserved=counters[0],
                    confirmed_completed=counters[1],
                ),
            )


def run_dry(path: Path, scratch: Path) -> dict:
    """Run one exclusive, model-free rehearsal outside the repository."""
    c = load(path)
    if scratch.resolve().is_relative_to(REPO_ROOT):
        raise ValueError("dry scratch must be outside the repository")
    if shutil.disk_usage(scratch.parent).free < c.dry.max_bytes + c.memory.disk_reserve_bytes:
        raise ValueError("dry path disk reserve unavailable")
    return dry_run(
        scratch,
        build.load(REPO_ROOT / c.build_config),
        seconds=c.dry.seconds,
        max_bytes=c.dry.max_bytes,
    )
