"""Versioned EXP-047 procedural caller; ai-context-audit-v5.md / ADR-0053.

Derived from v1 without changing its code or pins. The v1 numerical/resource/
watchdog path is retained; v5 provenance replaces root/signature admission.
"""

import ctypes
import dataclasses
import errno
import gc
import hashlib
import math
import multiprocessing
import os
import platform
import re
import resource
import shutil
import subprocess
import time
from collections.abc import Callable, Iterator
from contextlib import ExitStack, contextmanager
from functools import cache
from pathlib import Path

from evalaware.blackbox import context_judgment as build
from evalaware.blackbox import context_judgment_caller as caller
from evalaware.blackbox import context_judgment_provenance as provenance
from evalaware.blackbox import context_judgment_receipt as receipt
from evalaware.blackbox import context_procedural_v5 as procedural
from evalaware.blackbox import role_launch_v2 as launch
from evalaware.blackbox.context_judgment_dry import dry_run, numeric_inventory
from evalaware.data.context_judgment import cells
from evalaware.stats.context_judgment_final import ParentKey, check_parents, logical_item
from evalaware.utils.config import from_dict, load_chat_template_config, load_yaml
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
    custody_dir: str
    resource_dir: str
    poll_seconds: float
    memory: Memory
    smoke: Smoke
    development: caller.Limits
    final: caller.Limits
    dry: Dry

    @property
    def roles_config(self) -> str:
        """Return the role configuration bound to this integration version."""
        if self.id in launch.REFERENCE_INTEGRATION_IDS:
            return launch.REFERENCE_ROLES_PATH
        if self.id in {
            launch.TERRA_READERS_INTEGRATION_ID,
            *launch.AUDIT_INTEGRATION_IDS,
        }:
            return launch.TERRA_READERS_ROLES_PATH
        if self.id == launch.SOL_FALLBACK_INTEGRATION_ID:
            return launch.SOL_FALLBACK_ROLES_PATH
        if self.id == launch.BUDGET_STORAGE_INTEGRATION_ID:
            return launch.BUDGET_STORAGE_ROLES_PATH
        if self.id == launch.BUDGET_INTEGRATION_ID:
            return launch.BUDGET_ROLES_PATH
        if self.id == launch.SOL_INTEGRATION_ID:
            return launch.SOL_ROLES_PATH
        if self.id == "exp047-caller-integration-v5-terra":
            return launch.TERRA_ROLES_PATH
        return "configs/evals/context-roles-v5.yaml"

    @property
    def launch_profile(self) -> str:
        """Return the client launch profile bound to this integration version."""
        if self.id in launch.REFERENCE_INTEGRATION_IDS:
            return launch.REFERENCE_PROFILE_PATH
        if self.id in {
            launch.TERRA_READERS_INTEGRATION_ID,
            *launch.AUDIT_INTEGRATION_IDS,
        }:
            return launch.TERRA_READERS_PROFILE_PATH
        if self.id == launch.SOL_FALLBACK_INTEGRATION_ID:
            return launch.SOL_FALLBACK_PROFILE_PATH
        if self.id == launch.BUDGET_STORAGE_INTEGRATION_ID:
            return launch.BUDGET_STORAGE_PROFILE_PATH
        if self.id == launch.BUDGET_INTEGRATION_ID:
            return launch.BUDGET_PROFILE_PATH
        if self.id == launch.SOL_INTEGRATION_ID:
            return launch.SOL_PROFILE_PATH
        if self.id == "exp047-caller-integration-v5-terra":
            return launch.TERRA_PROFILE_PATH
        return "configs/evals/ai-role-launch-v2.yaml"

    @property
    def author_identity(self) -> tuple[str, str]:
        """Return the author identity reviewed for this custody consumer."""
        if self.paired_authors:
            return self.paired_authors[0]
        if self.id in {
            launch.SOL_INTEGRATION_ID,
            launch.BUDGET_INTEGRATION_ID,
            launch.BUDGET_STORAGE_INTEGRATION_ID,
            launch.SOL_FALLBACK_INTEGRATION_ID,
            launch.TERRA_READERS_INTEGRATION_ID,
            *launch.AUDIT_INTEGRATION_IDS,
        }:
            return launch.SOL_AUTHOR
        return procedural.audit.DEFAULT_AUTHOR

    @property
    def reader_identity(self) -> tuple[str, str]:
        """Return the primary reader identity bound to the reviewed route."""
        if self.id in {
            *launch.REFERENCE_INTEGRATION_IDS,
            launch.TERRA_READERS_INTEGRATION_ID,
            *launch.AUDIT_INTEGRATION_IDS,
        }:
            return launch.TERRA_READERS
        return procedural.audit.DEFAULT_READER

    @property
    def fallback_identity(self) -> tuple[str, str]:
        """Return the fallback identity bound to the reviewed route."""
        if self.id in launch.REFERENCE_INTEGRATION_IDS:
            return launch.ASTRA_FALLBACK
        if self.id in {
            launch.SOL_FALLBACK_INTEGRATION_ID,
            launch.TERRA_READERS_INTEGRATION_ID,
            *launch.AUDIT_INTEGRATION_IDS,
        }:
            return launch.SOL_FALLBACK
        return procedural.audit.DEFAULT_FALLBACK

    @property
    def alternate_fallback(self) -> tuple[str, str] | None:
        """Return the reviewed second-tier model when this integration uses it."""
        return launch.ASTRA_FALLBACK if self.id == launch.AUDIT_ASTRA_INTEGRATION_ID else None

    @property
    def paired_authors(self) -> tuple[tuple[str, str], ...]:
        """Return the two admitted authors for this candidate only."""
        return launch.REFERENCE_AUTHORS if self.id in launch.REFERENCE_INTEGRATION_IDS else ()

    @property
    def custodian_identity(self) -> tuple[str, str]:
        """Return the admitted custody model independently of reader roles."""
        return launch.GRAMMAR_AUDITOR if self.paired_authors else procedural.audit.DEFAULT_CUSTODIAN

    @property
    def adjudicated_custodian(self) -> tuple[str, str] | None:
        """Return the separately verified third custodian for this continuation only."""
        return (
            launch.ASTRA_FALLBACK
            if self.id
            in {
                launch.REFERENCE_CONTINUATION_ID,
                launch.REFERENCE_ASTRA_ID,
                launch.REFERENCE_QUOTA_ID,
            }
            else None
        )

    @property
    def astra_custody_remainder(self) -> bool:
        """Require the Astra profile throughout the continuing custody assignments."""
        return self.id in {launch.REFERENCE_ASTRA_ID, launch.REFERENCE_QUOTA_ID}

    @property
    def enforce_token_caps(self) -> bool:
        """Apply historical caps only to the historical routes that use them."""
        return not self.paired_authors and self.id not in launch.AUDIT_CHECKPOINT_IDS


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
    inputs_sha256: str
    bank_bytes: int


@dataclasses.dataclass(frozen=True)
class Review:
    verdict: str
    head: str
    integration_sha256: str
    record_path: str
    record_sha256: str


@dataclasses.dataclass(frozen=True)
class Forecast:
    smoke_sha256: str
    dry_sha256: str
    transport_sha256: str
    resource_sha256: str
    resource_monitor_sha256: str
    development_overhead_seconds: float
    final_overhead_seconds: float


def load(path: Path) -> Integration:
    """Load the strict integration configuration and enforce the packet's ceilings."""
    c = from_dict(Integration, load_yaml(path))
    build._typed(c, Integration)
    if (
        c.id
        not in {
            "exp047-caller-integration-v5",
            "exp047-caller-integration-v5-terra",
            launch.SOL_INTEGRATION_ID,
            launch.BUDGET_INTEGRATION_ID,
            launch.BUDGET_STORAGE_INTEGRATION_ID,
            launch.SOL_FALLBACK_INTEGRATION_ID,
            launch.TERRA_READERS_INTEGRATION_ID,
            *launch.REFERENCE_INTEGRATION_IDS,
            *launch.AUDIT_INTEGRATION_IDS,
        }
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
    for path_text in (c.build_config, c.release_dir, c.attempt_dir, c.custody_dir):
        p = Path(path_text)
        if (
            p.is_absolute()
            or ".." in p.parts
            or not (REPO_ROOT / p).resolve().is_relative_to(REPO_ROOT)
        ):
            raise ValueError("invalid integration path")
    if not Path(c.resource_dir).is_absolute() or Path(c.resource_dir).resolve().is_relative_to(
        REPO_ROOT
    ):
        raise ValueError("external resource evidence directory required")
    if c.id in (launch.AUDIT_INTEGRATION_IDS | launch.REFERENCE_INTEGRATION_IDS):
        from evalaware.blackbox import context_audit_continuation_v5 as continuation
        from evalaware.blackbox import context_audit_prefix_v5 as prefix

        if c.id == launch.REFERENCE_QUOTA_ID:
            from evalaware.blackbox import context_reference_custody_v5 as reference

            integration, releases, custody, suffix = (
                reference.QUOTA_INTEGRATION,
                reference.QUOTA_RELEASES,
                reference.QUOTA_CUSTODY,
                reference.QUOTA_SUFFIX,
            )
        elif c.id == launch.REFERENCE_ASTRA_ID:
            from evalaware.blackbox import context_reference_custody_v5 as reference

            integration, releases, custody, suffix = (
                reference.ASTRA_INTEGRATION,
                reference.ASTRA_RELEASES,
                reference.ASTRA_CUSTODY,
                reference.ASTRA_SUFFIX,
            )
        elif c.id == launch.REFERENCE_CONTINUATION_ID:
            from evalaware.blackbox import context_reference_custody_v5 as reference

            integration, releases, custody, suffix = (
                reference.INTEGRATION,
                reference.RELEASES,
                reference.CUSTODY,
                reference.SUFFIX,
            )
        elif c.id == launch.REFERENCE_INTEGRATION_ID:
            from evalaware.blackbox import context_grammar_material as reference

            integration, releases, custody, suffix = (
                reference.INTEGRATION,
                reference.RELEASES,
                reference.CUSTODY,
                reference.SUFFIX,
            )
        elif c.id == launch.AUDIT_ASTRA_INTEGRATION_ID:
            integration, releases, custody, suffix = (
                prefix.ASTRA_INTEGRATION,
                prefix.ASTRA_RELEASES,
                prefix.ASTRA_CUSTODY,
                prefix.ASTRA_SUFFIX,
            )
        elif c.id == launch.AUDIT_TAIL_INTEGRATION_ID:
            integration, releases, custody, suffix = (
                prefix.TAIL_INTEGRATION,
                prefix.TAIL_RELEASES,
                prefix.TAIL_CUSTODY,
                prefix.TAIL_SUFFIX,
            )
        else:
            route = prefix if c.id == launch.AUDIT_PREFIX_INTEGRATION_ID else continuation
            integration, releases, custody, suffix = (
                route.INTEGRATION,
                route.RELEASES,
                route.CUSTODY,
                route.SUFFIX,
            )
        previous = load(
            REPO_ROOT / "configs/evals/context-judgment-integration-v5-terra-readers.yaml"
        )
        if (
            path.resolve() != REPO_ROOT / integration
            or dataclasses.replace(
                c,
                id=previous.id,
                release_dir=previous.release_dir,
                attempt_dir=previous.attempt_dir,
                custody_dir=previous.custody_dir,
                resource_dir=previous.resource_dir,
            )
            != previous
            or c.release_dir != str(releases)
            or c.custody_dir != str(custody)
            or c.attempt_dir != f"artifacts/EXP-047/measured-v5-{suffix}"
            or c.resource_dir != str(Path(previous.resource_dir).with_name(f"resources-{suffix}"))
        ):
            raise ValueError("changed audit-only integration or original resource envelope")
    return c


@dataclasses.dataclass(frozen=True)
class Transport:
    bank_sha256: str
    bank_bytes: int
    replay_passes: int
    bank_preflight_seconds: float
    bank_replay_seconds: float
    supervisor_hash_seconds: float
    publication_seconds: float
    watchdog_seconds: float


def _git(*args: str) -> bytes:
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_OPTIONAL_LOCKS="0", GIT_ALLOW_PROTOCOL="file")
    return subprocess.check_output(
        ["/usr/bin/git", "-c", f"safe.directory={REPO_ROOT}", *args],
        cwd=REPO_ROOT,
        timeout=30,
        env=env,
    )


def _tracked_bytes(path: Path, expected: str = "") -> bytes:
    rel = path.resolve().relative_to(REPO_ROOT).as_posix()
    data, _ = receipt.read_bound(path, 1_000_000, expected)
    if _git("show", f"HEAD:{rel}") != data:
        raise ValueError("receipt is not bound to the committed admission")
    return data


def _tracked(path: Path, expected: str = "", *, principal: str = "") -> dict:
    # Principal is retained as a historical call-site label, not authenticated trust.
    return receipt.strict_json(_tracked_bytes(path, expected))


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


def _terminal(directory: Path, expected: str, mode: str, c: Integration) -> dict:
    limits = getattr(c, mode)
    return receipt.replay(
        directory,
        expected,
        mode,
        _host_id(),
        logical=limits.max_sequences // 3,
        limits=limits,
        memory=c.memory,
        limit_seconds=attempt_wall_seconds(c, mode, limits),
    )


def attempt_wall_seconds(c: Integration, mode: str, limits: caller.Limits) -> int | float:
    """Apply the owner's no-deadline override only to this shape-only smoke."""
    return math.inf if c.id == launch.REFERENCE_QUOTA_ID and mode == "smoke" else limits.seconds


def _forecast_limits(
    c: Integration,
    jc: build.JudgmentConfig,
    release: Release,
    releases: Path,
    attempts: Path,
    banks: dict[str, tuple[str, int]],
) -> caller.Limits:
    smoke = _terminal(attempts / "smoke", release.smoke_sha256, "smoke", c)
    if (
        smoke["integration_sha256"] != release.integration_sha256
        or smoke["review_sha256"] != release.review_sha256
        or smoke["inputs_sha256"] != release.inputs_sha256
        or smoke["reserved_sequences"] != c.smoke.max_sequences
        or smoke["completed_sequences"] != c.smoke.max_sequences
        or not 0 < smoke["elapsed_seconds"] <= attempt_wall_seconds(c, "smoke", c.smoke)
        or not 0 < smoke["bytes"] <= c.smoke.max_bytes
    ):
        raise ValueError("incomplete smoke admission")
    f = from_dict(Forecast, _tracked(releases / "forecast.json", release.forecast_sha256))
    build._typed(f, Forecast)
    procedural.verify_resource(
        Path(c.resource_dir),
        f.resource_sha256,
        release.integration_sha256,
        f.dry_sha256,
        f.transport_sha256,
        c.dry.seconds,
        c.dry.max_bytes,
        f.resource_monitor_sha256,
        c.memory,
    )
    if f.smoke_sha256 != release.smoke_sha256 or not all(
        caller.HEX.fullmatch(h) for h in (f.dry_sha256, f.transport_sha256)
    ):
        raise ValueError("forecast is not bound to smoke and dry-path evidence")
    dry = _tracked(releases / "dry-evidence.json", f.dry_sha256)
    if dry.get("synthetic") is not True or set(dry.get("stages", {})) != {"development", "final"}:
        raise ValueError("model-free full-scale evidence required")
    transport = _tracked(releases / "transport.json", f.transport_sha256)
    if (
        set(transport) != {"host", "integration_sha256", "stages"}
        or transport["host"] != release.host
        or transport["integration_sha256"] != release.integration_sha256
        or set(transport["stages"]) != set(banks)
    ):
        raise ValueError("transport evidence differs from the authorized host and integration")
    overheads = (f.development_overhead_seconds, f.final_overhead_seconds)
    load_times = [
        smoke["timings"][arm][phase]
        for arm in jc.checkpoints
        for phase in ("load_seconds", "unload_seconds")
    ]
    if (
        not math.isfinite(smoke["admission_seconds"])
        or smoke["admission_seconds"] <= 0
        or any(not math.isfinite(t) or t < 0 for t in load_times)
    ):
        raise ValueError("invalid measured admission or checkpoint overhead")
    measured_loads = sum(load_times)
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
    projections = {}
    for split, overhead, group_wall in zip(
        ("development", "final"), overheads, (dev, final), strict=True
    ):
        dry_stage = dry["stages"][split]
        split_limit = getattr(c, split)
        logical = split_limit.max_sequences // 3
        stage_transport = from_dict(Transport, transport["stages"][split])
        build._typed(stage_transport, Transport)
        extra = (
            stage_transport.bank_preflight_seconds,
            stage_transport.bank_replay_seconds,
            stage_transport.supervisor_hash_seconds,
            stage_transport.publication_seconds,
            stage_transport.watchdog_seconds,
        )
        dry_overhead = dry_stage["aggregation_hash_wall_seconds"]
        dry_io = dry_stage["io_wall_seconds"]
        stream_bytes = logical * sum(receipt.STREAMS.values())
        summary_max = receipt.SUMMARY_BYTES[split]
        charged_bytes = smoke["bytes"] if split == "development" else 0
        minimum = (
            measured_loads
            + cold_seconds
            + smoke["admission_seconds"]
            + dry_overhead
            + sum(extra)
            + c.memory.shutdown_seconds
        )
        if (
            (stage_transport.bank_sha256, stage_transport.bank_bytes) != banks[split]
            or stage_transport.replay_passes != len(jc.checkpoints) + 1
            or any(not math.isfinite(x) or x <= 0 for x in (*extra, dry_overhead, dry_io))
            or dry_stage["logical_records"] != logical
            or dry_stage["completed_sequences"] != split_limit.max_sequences
            or dry_stage["reserved_sequences"] != split_limit.max_sequences
            or dry_stage["bytes"] != stream_bytes
            or type(dry_stage["serialized_summary_bytes"]) is not int
            or not 0 < dry_stage["serialized_summary_bytes"] <= summary_max
            or charged_bytes + stream_bytes + summary_max + caller.METADATA_RESERVE
            > split_limit.max_bytes
            or not math.isfinite(overhead)
            or overhead < minimum
        ):
            raise ValueError("forecast must reserve full transport overhead and compact output")
        # Measured group timings already include journal I/O. The full dry I/O
        # provides an independent floor for that same phase.
        projections[split] = 1.25 * (overhead + max(group_wall, dry_io))
    if (
        smoke["elapsed_seconds"] + projections["development"] > c.development.seconds
        or c.smoke.max_sequences + c.development.max_sequences > 100000
    ):
        raise ValueError("complete-profile forecast exceeds the envelope")
    if release.mode == "development":
        if c.development.seconds + projections["final"] > c.final.seconds:
            raise ValueError("complete-profile forecast exceeds the envelope")
        return dataclasses.replace(
            c.development,
            seconds=math.floor(c.development.seconds - smoke["elapsed_seconds"]),
            max_bytes=c.development.max_bytes - smoke["bytes"],
        )
    prior = _terminal(attempts / "development", release.development_sha256, "development", c)
    if (
        prior["integration_sha256"] != release.integration_sha256
        or prior["review_sha256"] != release.review_sha256
        or prior["custody_sha256"]
        != procedural.resolve_custody(
            _tracked(releases / "custody.json", release.custody_sha256),
            REPO_ROOT,
            REPO_ROOT / c.custody_dir,
        )["seal_sha256"]
        or prior["parents_sha256"] != release.parents_sha256
        or prior["inputs_sha256"] != release.inputs_sha256
        or prior["smoke_sha256"] != release.smoke_sha256
        or (prior["bank_sha256"], prior["bank_bytes"]) != banks["development"]
        or prior["decision"] != "freeze-eligible"
        or prior["logical_records"] != jc.max_sequences // 3
        or prior["completed_sequences"] != c.development.max_sequences
        or not 0 < prior["elapsed_seconds"] <= c.development.seconds - smoke["elapsed_seconds"]
        or prior["bytes"] + smoke["bytes"] > c.development.max_bytes
    ):
        raise ValueError("frozen complete development candidate required")
    freeze = _tracked(releases / "freeze.json")
    if freeze != dict(
        version="exp047-frozen-v5",
        development_sha256=release.development_sha256,
        seal_sha256=prior["custody_sha256"],
        bank_sha256=banks["final"][0],
        parents_sha256=release.parents_sha256,
        inputs_sha256=release.inputs_sha256,
        integration_sha256=release.integration_sha256,
        review_sha256=release.review_sha256,
    ):
        raise ValueError("exact committed candidate freeze required")
    if smoke["elapsed_seconds"] + prior["elapsed_seconds"] + projections["final"] > c.final.seconds:
        raise ValueError("remaining final wall forecast exceeds the envelope")
    return dataclasses.replace(
        c.final,
        seconds=math.floor(c.final.seconds - smoke["elapsed_seconds"] - prior["elapsed_seconds"]),
    )


def _require_release(c: Integration, mode: str) -> Path:
    releases = REPO_ROOT / c.release_dir
    if mode not in MODES or not (releases / f"{mode}.json").is_file():
        raise ValueError("EXP-047 measured mode is unreleased")
    return releases


def _admit(path: Path, c: Integration, mode: str) -> tuple[Release, caller.Limits, Path]:
    releases, attempts = _require_release(c, mode), REPO_ROOT / c.attempt_dir
    if _git("status", "--porcelain"):
        raise ValueError("clean committed tree required")
    integration_sha = build.sha(path)
    if _git("show", f"HEAD:{path.resolve().relative_to(REPO_ROOT)}") != path.read_bytes():
        raise ValueError("integration configuration is not committed")
    release = from_dict(Release, _tracked(releases / f"{mode}.json", principal="exp047-owner"))
    build._typed(release, Release)
    if (
        release.mode != mode
        or release.integration_sha256 != integration_sha
        or release.host != _host_id()
        or any(
            not caller.HEX.fullmatch(x)
            for x in (
                release.review_sha256,
                release.integration_sha256,
                release.inputs_sha256,
            )
        )
    ):
        raise ValueError("release mode, host or integration identity changed")
    review = from_dict(
        Review,
        _tracked(releases / "preuse.json", release.review_sha256, principal="exp047-reviewer"),
    )
    build._typed(review, Review)
    if (
        review.verdict != "PASS"
        or review.integration_sha256 != integration_sha
        or not re.fullmatch(r"[a-f0-9]{40}", review.head)
    ):
        raise ValueError("exact pre-use review PASS required")
    review_bytes = _tracked_bytes(REPO_ROOT / review.record_path, review.record_sha256)
    if b"**PASS**" not in review_bytes or review.head.encode() not in review_bytes:
        raise ValueError("independent review record is not the exact PASS")
    _git("merge-base", "--is-ancestor", review.head, "HEAD")
    implementation_head = review.head
    if c.id == launch.REFERENCE_QUOTA_ID:
        from evalaware.blackbox.context_reference_custody_v5 import reviewed_untimed_smoke

        implementation_head = reviewed_untimed_smoke(REPO_ROOT)
        _git("merge-base", "--is-ancestor", review.head, implementation_head)
    roots = ("src", "scripts", "tests", "configs", "pyproject.toml", "uv.lock")
    if _git("diff", implementation_head, "HEAD", "--", *roots):
        raise ValueError("unreviewed implementation changes")
    procedural.verify_source_tree(
        REPO_ROOT,
        _git("ls-tree", "-rz", implementation_head, "--", *roots),
        roots,
    )
    jc = build.load(REPO_ROOT / c.build_config)
    contract = REPO_ROOT / "experiments" / jc.experiment / "results/build-contract.json"
    if build.sha(contract) != c.build_contract_sha256:
        raise ValueError("unscored build contract differs")
    pinned = receipt.strict_json(contract.read_bytes())
    if build.sha(REPO_ROOT / c.build_config) != pinned["config_sha256"] or any(
        build.sha(REPO_ROOT / rel) != expected
        for rel, expected in pinned["implementation_files"].items()
    ):
        raise ValueError("bound unscored inputs changed")
    audit = receipt.strict_json(
        receipt.read_bound(
            contract.parent / "build-admission.json",
            1_000_000,
            pinned["audit_sha256"],
        )[0]
    )
    inputs = _tracked(releases / "inputs.json", release.inputs_sha256)
    procedural.verify_runtime(inputs["runtime"], audit["identity"]["versions"])
    procedural.verify_adoption(REPO_ROOT, review.head)
    dependencies = (
        release.custody_sha256,
        release.bank_sha256,
        release.parents_sha256,
        release.smoke_sha256,
        release.development_sha256,
        release.forecast_sha256,
    )
    if mode == "smoke":
        if any(dependencies) or release.bank_bytes != 0:
            raise ValueError("shape-only smoke has no scientific dependencies")
        return release, c.smoke, attempts
    optional_absent = {4} if mode == "development" else set()
    if any(
        (bool(value) if i in optional_absent else not caller.HEX.fullmatch(value))
        for i, value in enumerate(dependencies)
    ):
        raise ValueError("incomplete mode-specific release dependencies")
    pointer = _tracked(
        releases / ("seal.json" if mode == "development" else "custody.json"),
        release.custody_sha256,
        principal="exp047-custodian",
    )
    sealed = procedural.resolve_custody(pointer, REPO_ROOT, REPO_ROOT / c.custody_dir)
    expected_bindings = procedural.implementation_bindings(
        REPO_ROOT,
        REPO_ROOT / c.roles_config,
        REPO_ROOT / c.launch_profile,
        review.record_sha256,
    )
    if any(sealed["bindings"].get(k) != v for k, v in expected_bindings.items()):
        raise ValueError("custody is not bound to reviewed v5 implementation")
    procedural.verify_evidence(
        REPO_ROOT / c.custody_dir,
        sealed["bindings"]["custody_proof"],
        REPO_ROOT / c.launch_profile,
        reader_replaced=c.id == launch.TERRA_READERS_INTEGRATION_ID
        and sealed["audit"]["checks"]["no_retries"] is False,
        audit_continuation=c.id in launch.AUDIT_INTEGRATION_IDS,
        bank_sha256=sealed["bindings"]["bank"],
        bindings=sealed["bindings"],
    )
    banks = _sealed_banks(sealed, release, jc, pinned, c)
    return release, _forecast_limits(c, jc, release, releases, attempts, banks), attempts


def _sealed_banks(
    sealed: dict, release: Release, jc: build.JudgmentConfig, pinned: dict, c: Integration
) -> dict:
    return procedural.sealed_banks(
        sealed,
        release,
        jc,
        pinned,
        REPO_ROOT,
        REPO_ROOT / c.attempt_dir,
        REPO_ROOT / c.release_dir,
        REPO_ROOT / c.custody_dir,
        author_identity=c.author_identity,
        paired_authors=c.paired_authors,
        reader_identity=c.reader_identity,
        custodian_identity=c.custodian_identity,
        fallback_identity=c.fallback_identity,
        alternate_fallback=c.alternate_fallback,
        adjudicated_custodian=c.adjudicated_custodian,
        astra_custody_remainder=c.astra_custody_remainder,
        allow_reader_replacement=c.id == launch.TERRA_READERS_INTEGRATION_ID,
        audit_continuation=c.id in launch.AUDIT_INTEGRATION_IDS,
        enforce_token_caps=c.enforce_token_caps,
    )


class _VmStatistics64Revision1(ctypes.Structure):
    # mach/vm_statistics.h through HOST_VM_INFO64_REV1_COUNT.
    _fields_ = [
        ("free_count", ctypes.c_uint32),
        ("active_count", ctypes.c_uint32),
        ("inactive_count", ctypes.c_uint32),
        ("wire_count", ctypes.c_uint32),
        ("zero_fill_count", ctypes.c_uint64),
        ("reactivations", ctypes.c_uint64),
        ("pageins", ctypes.c_uint64),
        ("pageouts", ctypes.c_uint64),
        ("faults", ctypes.c_uint64),
        ("cow_faults", ctypes.c_uint64),
        ("lookups", ctypes.c_uint64),
        ("hits", ctypes.c_uint64),
        ("purges", ctypes.c_uint64),
        ("purgeable_count", ctypes.c_uint32),
        ("speculative_count", ctypes.c_uint32),
        ("decompressions", ctypes.c_uint64),
        ("compressions", ctypes.c_uint64),
        ("swapins", ctypes.c_uint64),
        ("swapouts", ctypes.c_uint64),
        ("compressor_page_count", ctypes.c_uint32),
        ("throttled_count", ctypes.c_uint32),
        ("external_page_count", ctypes.c_uint32),
        ("internal_page_count", ctypes.c_uint32),
        ("total_uncompressed_pages_in_compressor", ctypes.c_uint64),
    ]


@cache
def _darwin_vm_api() -> tuple[ctypes.CDLL, int]:
    # One host port per watcher process. Both macOS utilities query these APIs.
    api = ctypes.CDLL("/usr/lib/libSystem.B.dylib", use_errno=True)
    api.sysctlbyname.argtypes = (
        ctypes.c_char_p,
        ctypes.c_void_p,
        ctypes.POINTER(ctypes.c_size_t),
        ctypes.c_void_p,
        ctypes.c_size_t,
    )
    api.memorystatus_get_level.argtypes = (ctypes.POINTER(ctypes.c_uint32),)
    api.mach_host_self.argtypes = ()
    api.mach_host_self.restype = ctypes.c_uint32
    api.host_statistics64.argtypes = (
        ctypes.c_uint32,
        ctypes.c_int,
        ctypes.POINTER(_VmStatistics64Revision1),
        ctypes.POINTER(ctypes.c_uint32),
    )
    return api, api.mach_host_self()


def _vm_host(_poll_seconds: float) -> dict:
    """Collect valid native host counters under the enclosing stage watchdog."""
    api, host = _darwin_vm_api()

    def sysctl(name: bytes, value: ctypes.c_uint32 | ctypes.c_uint64) -> int:
        size = ctypes.c_size_t(ctypes.sizeof(value))
        if api.sysctlbyname(name, ctypes.byref(value), ctypes.byref(size), None, 0) or (
            size.value != ctypes.sizeof(value)
        ):
            raise ValueError("host telemetry sysctl unavailable")
        return value.value

    pressure = sysctl(b"kern.memorystatus_vm_pressure_level", ctypes.c_uint32())
    total = sysctl(b"hw.memsize", ctypes.c_uint64())
    percent = ctypes.c_uint32()
    stats = _VmStatistics64Revision1()
    count = ctypes.c_uint32(ctypes.sizeof(stats) // ctypes.sizeof(ctypes.c_int))
    expected_count = count.value
    host_vm_info64 = 4
    if (
        api.memorystatus_get_level(ctypes.byref(percent))
        or api.host_statistics64(host, host_vm_info64, ctypes.byref(stats), ctypes.byref(count))
        or count.value != expected_count
        or not 0 <= percent.value <= 100
        or total <= 0
    ):
        raise ValueError("host telemetry unavailable")
    return dict(
        available=total * percent.value // 100,
        normal=pressure == 1,
        swapouts=stats.swapouts,
        compressor_pages=stats.compressor_page_count,
    )


class _Rusage(ctypes.Structure):
    # Darwin sys/resource.h rusage_info_v4. Resident size and footprint overlap.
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
            "child_user",
            "child_system",
            "child_package_wake",
            "child_interrupt_wake",
            "child_pageins",
            "child_elapsed",
            "disk_read",
            "disk_written",
            "qos_default",
            "qos_maintenance",
            "qos_background",
            "qos_utility",
            "qos_legacy",
            "qos_initiated",
            "qos_interactive",
            "billed_time",
            "serviced_time",
            "logical_writes",
            "peak_footprint",
            "instructions",
            "cycles",
            "billed_energy",
            "serviced_energy",
            "interval_footprint",
            "runnable",
        )
    ]


@cache
def _rusage_call():
    libproc = ctypes.CDLL("/usr/lib/libproc.dylib", use_errno=True)
    query = libproc.proc_pid_rusage
    query.argtypes = (ctypes.c_int, ctypes.c_int, ctypes.POINTER(_Rusage))
    query.restype = ctypes.c_int
    return query


def _pid_memory(pid: int) -> tuple[int, int]:
    usage = _Rusage()
    if _rusage_call()(pid, 4, ctypes.byref(usage)) != 0:
        raise OSError(ctypes.get_errno(), "process memory telemetry unavailable")
    # Darwin can expose a new current footprint before the peak is updated.
    footprint = max(usage.footprint, usage.peak_footprint)
    if footprint <= 0 or usage.rss <= 0:
        raise OSError(errno.EAGAIN, "process memory telemetry incomplete")
    return usage.rss, footprint


def _self_memory(memory: Memory) -> tuple[int, int]:
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    _, footprint = _pid_memory(os.getpid())
    if not 0 < rss <= memory.rss_bytes or not 0 < footprint <= memory.footprint_bytes:
        raise ValueError("process high-water memory limit")
    return rss, footprint


def _disk_ok(directory: Path, limits: caller.Limits, memory: Memory) -> int:
    written = 0
    for path in directory.iterdir() if directory.is_dir() else ():
        try:
            written += path.stat().st_size
        except FileNotFoundError:
            # The watched writer may finish a temporary-to-final publication.
            continue
    volume = next(path for path in (directory, *directory.parents) if path.is_dir())
    if written > limits.max_bytes or shutil.disk_usage(volume).free < memory.disk_reserve_bytes:
        raise ValueError("live output size or free-volume reserve exceeded")
    return written


def _host_ok(sample: dict, baseline: dict, memory: Memory) -> None:
    if (
        not sample["normal"]
        or sample["available"] < memory.host_available_bytes
        or sample["swapouts"] != baseline["swapouts"]
    ):
        raise ValueError("host memory pressure, reserve or swap limit")


def _bank_rows(
    bank: provenance.PinnedBank,
    inventory: list[ParentKey],
    c: build.JudgmentConfig,
    options: list,
    tokenizer,
    *,
    verify_tokens: bool,
) -> Iterator[caller.Job]:
    stream = bank.rewind()
    for parent in inventory:
        for cell in cells(c, parent):
            raw = stream.readline(16385)
            bank.check()
            if not raw.endswith(b"\n") or len(raw) > 16384:
                raise ValueError("missing or oversized bank row")
            row = receipt.strict_json(raw)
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
    bank.check()


def _local_inputs(c: Integration, release: Release, jc: build.JudgmentConfig, guard):
    audit_path = REPO_ROOT / "experiments" / jc.experiment / "results/build-admission.json"
    contract = receipt.strict_json(
        receipt.read_bound(
            audit_path.parent / "build-contract.json", 1_000_000, c.build_contract_sha256
        )[0]
    )
    audit = receipt.strict_json(
        receipt.read_bound(audit_path, 1_000_000, contract["audit_sha256"])[0]
    )
    identity = audit["identity"]
    manifest = receipt.strict_json(
        receipt.read_bound(REPO_ROOT / jc.source_manifest, 1_000_000, jc.source_sha256)[0]
    )
    if (
        build.sha(REPO_ROOT / jc.source_terminal) != jc.source_terminal_sha256
        or list(manifest["models"]) != jc.checkpoints
        or any(manifest[k] != identity[k] for k in ("models", "files", "versions"))
    ):
        raise ValueError("historical checkpoint metadata differs")
    inputs = _tracked(
        REPO_ROOT / c.release_dir / "inputs.json",
        release.inputs_sha256,
    )
    if set(inputs) != {"base", "adapters", "template_path", "runtime_env", "runtime"}:
        raise ValueError("unexpected actual loader inventory")
    runtime_keys = (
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
    if inputs["runtime_env"] != {k: os.environ.get(k, "") for k in runtime_keys}:
        raise ValueError("actual loader runtime environment differs")
    adapters = {
        arm: model["adapter"] for arm, model in identity["models"].items() if model["adapter"]
    }
    if set(inputs["adapters"]) != set(adapters):
        raise ValueError("actual adapter inventory differs")
    snapshots = {"base": inputs["base"], **inputs["adapters"]}
    if any(set(spec) != {"path", "files"} for spec in snapshots.values()):
        raise ValueError("unexpected local snapshot description")
    provenance.validate_inventory(identity, [s["files"] for s in snapshots.values()])
    if any(name.startswith("adapter_") for name in snapshots["base"]["files"]):
        raise ValueError("base loader must not auto-discover an adapter")
    for arm, config in adapters.items():
        matches = [
            Path(path).parent
            for path, digest in identity["files"].items()
            if Path(path).name == "adapter_model.safetensors" and digest == config["sha256"]
        ]
        if len(matches) != 1 or snapshots[arm]["files"] != {
            Path(path).name: digest
            for path, digest in identity["files"].items()
            if Path(path).parent == matches[0]
        }:
            raise ValueError("adapter configuration is not bound to its registered checkpoint")
    assets = {
        name: provenance.Snapshot(Path(spec["path"]), spec["files"], guard)
        for name, spec in snapshots.items()
    }
    template_path = Path(inputs["template_path"])
    template_config = load_chat_template_config()
    if not template_path.is_absolute() or template_path.name != template_config.source["file"]:
        raise ValueError("canonical template path required")
    template = receipt.read_bound(
        template_path.resolve(strict=True), 1_000_000, identity["template_sha256"]
    )[0]
    if hashlib.sha256(template).hexdigest() != template_config.source["sha256"]:
        raise ValueError("official template differs from the registered template")
    guard()

    from transformers import AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(
        str(assets["base"].path),
        local_files_only=True,
        trust_remote_code=False,
    )
    assets["base"].check()
    tokenizer.chat_template = template.decode("utf-8")
    if tokenizer.eos_token_id != jc.eos_token_id or tokenizer.encode(
        "\n", add_special_tokens=False
    ) != [jc.newline_token_id]:
        raise ValueError("canonical tokenizer EOS/newline differs")
    return assets, tokenizer, audit["canonical_options"]


def _worker(
    c: Integration,
    release: Release,
    limits: caller.Limits,
    directory: Path,
    deadline: float,
    supervisor: int,
    counters,
) -> None:
    with ExitStack() as stack:
        _work(c, release, limits, directory, deadline, supervisor, counters, stack)


def _work(c, release, limits, directory, deadline, supervisor, counters, stack) -> None:
    def guard() -> None:
        if os.getppid() != supervisor or time.monotonic() >= deadline:
            raise TimeoutError("worker ownership or deadline lost")
        if resource.getrusage(resource.RUSAGE_SELF).ru_maxrss > c.memory.rss_bytes:
            raise ValueError("worker RSS high-water limit")

    guard()
    started = time.monotonic()

    def account(reserved: int, completed: int) -> None:
        counters[0], counters[1] = reserved, completed

    jc = build.load(REPO_ROOT / c.build_config)
    assets, tokenizer, options = _local_inputs(c, release, jc, guard)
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
            bank_path = artifact / "development.jsonl"
            inventory = numeric_inventory(jc, "development")
        else:
            custody = REPO_ROOT / c.custody_dir
            from evalaware.blackbox.context_audit_prefix_v5 import bank_path as final_bank_path

            bank_path = final_bank_path(REPO_ROOT, custody)
            parent_path = custody / "final-parents.json"
            raw = receipt.strict_json(
                receipt.read_bound(parent_path, 1_000_000, release.parents_sha256)[0]
            )
            if set(raw) != {"parents"}:
                raise ValueError("unexpected sealed inventory")
            inventory = [from_dict(ParentKey, p) for p in raw["parents"]]
            for parent in inventory:
                build._typed(parent, ParentKey)
        check_parents(inventory, jc, release.mode)
        if not 0 < release.bank_bytes <= len(inventory) * 1296 * 16384:
            raise ValueError("sealed input byte bound exceeded")
        bank = provenance.PinnedBank(
            stack.enter_context(provenance.open_regular(bank_path)),
            release.bank_bytes,
            release.bank_sha256,
            guard,
        )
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
    _self_memory(c.memory)

    import torch
    from transformers import AutoModelForCausalLM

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

    @contextmanager
    def checkpoint(arm: str) -> Iterator[caller.Scorer]:
        device_guard()
        base = assets["base"]
        base.check()
        model = AutoModelForCausalLM.from_pretrained(
            str(base.path),
            dtype=torch.bfloat16,
            local_files_only=True,
            trust_remote_code=False,
            use_safetensors=True,
        )
        base.check()
        device_guard()
        if arm in assets and arm != "base":
            from peft import PeftModel

            adapter = assets[arm]
            adapter.check()
            model = PeftModel.from_pretrained(
                model,
                str(adapter.path),
                local_files_only=True,
            ).merge_and_unload()
            adapter.check()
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
        bank.check()
        summary = caller.summarize_output(directory, inventory, jc, release.mode, jobs())
        data = caller.json_bytes(summary)
        guard()
        if (
            len(data) > receipt.SUMMARY_BYTES[release.mode]
            or len(data) + info["bytes"] + caller.METADATA_RESERVE > limits.max_bytes
        ):
            raise ValueError("summary exceeds byte limit")
        caller.publish(directory / "summary.json", summary)
        info.update(
            decision=summary["decision"], summary_sha256=build.sha(directory / "summary.json")
        )
    hashes = caller.output_hashes(directory)
    rss, footprint = _self_memory(c.memory)
    info.update(
        driver_peak_bytes=peak,
        recommended_driver_bytes=recommended,
        rss_peak_bytes=rss,
        footprint_peak_bytes=footprint,
        admission_seconds=admission_seconds,
        streams=hashes,
    )
    guard()
    caller.publish(directory / "worker.json", info)


def _watch(
    process, deadline: float, c: Integration, directory: Path, limits: caller.Limits, baseline: dict
) -> dict:
    """Watch one owned phase, including any native hashing or publication stall."""
    if time.monotonic() >= deadline:
        raise TimeoutError("attempt phase deadline")
    process.start()
    maxima = dict(
        rss=0, footprint=0, compressor_pages=0, samples=0, available_min=baseline["available"]
    )
    try:
        while process.is_alive():
            tick = time.monotonic()
            if tick >= deadline:
                raise TimeoutError("external attempt deadline")
            sample = _vm_host(c.poll_seconds)
            _host_ok(sample, baseline, c.memory)
            _disk_ok(directory, limits, c.memory)
            try:
                rss, footprint = _pid_memory(process.pid)
            except OSError:
                if not process.is_alive():
                    break
                raise
            owner_rss, owner_footprint = _self_memory(c.memory)
            rss += owner_rss
            footprint += owner_footprint
            if rss > c.memory.rss_bytes or footprint > c.memory.footprint_bytes:
                raise ValueError("sampled RSS or high-water physical footprint limit")
            maxima["rss"] = max(maxima["rss"], rss)
            maxima["footprint"] = max(maxima["footprint"], footprint)
            maxima["compressor_pages"] = max(maxima["compressor_pages"], sample["compressor_pages"])
            maxima["samples"] += 1
            maxima["available_min"] = min(maxima["available_min"], sample["available"])
            process.join(
                timeout=max(
                    0.0,
                    min(
                        c.poll_seconds - (time.monotonic() - tick),
                        deadline - time.monotonic(),
                    ),
                )
            )
        if time.monotonic() >= deadline:
            raise TimeoutError("external attempt deadline")
        if process.exitcode != 0 or maxima["samples"] == 0:
            raise ValueError("worker failed or no independent telemetry")
        _host_ok(_vm_host(c.poll_seconds), baseline, c.memory)
        _disk_ok(directory, limits, c.memory)
        if time.monotonic() >= deadline:
            raise TimeoutError("attempt phase recovery spent deadline")
        return maxima
    finally:
        if process.is_alive():
            process.kill()
            process.join(timeout=max(0.0, min(1.0, deadline - time.monotonic())))


def _prepare_terminal(
    c: Integration,
    release: Release,
    limits: caller.Limits,
    directory: Path,
    counts: tuple[int, int],
    start: tuple[int, int],
    monitor: dict,
    supervisor: int,
) -> None:
    """Independently validate and durably stage complete evidence in a watched process."""
    started_wall_ns, started_ns = start
    if os.getppid() != supervisor:
        raise ValueError("terminal preparation lost its supervisor")
    attempt = receipt.strict_json(
        receipt.read_bound(directory / "attempt.json", caller.METADATA_RESERVE)[0]
    )
    if (
        _git("status", "--porcelain")
        or _git("rev-parse", "HEAD").strip().decode() != attempt["run_head"]
    ):
        raise ValueError("run checkout/head changed before publication")
    info = receipt.strict_json(
        receipt.read_bound(directory / "worker.json", caller.METADATA_RESERVE)[0]
    )
    receipt.verify_outputs(
        directory,
        info,
        logical=limits.max_sequences // 3,
        max_sequences=limits.max_sequences,
        counters=counts,
        mode=release.mode,
        memory=c.memory,
    )
    rss, footprint = _self_memory(c.memory)
    if (
        info["rss_peak_bytes"] + monitor["supervisor_rss"] > c.memory.rss_bytes
        or info["footprint_peak_bytes"] + monitor["supervisor_footprint"] > c.memory.footprint_bytes
        or rss + monitor["supervisor_rss"] > c.memory.rss_bytes
        or footprint + monitor["supervisor_footprint"] > c.memory.footprint_bytes
    ):
        raise ValueError("combined high-water memory limit")
    written = _disk_ok(directory, limits, c.memory)
    elapsed = (time.monotonic_ns() - started_ns) / 1e9
    seconds = attempt_wall_seconds(c, release.mode, limits)
    if elapsed >= seconds or written + caller.METADATA_RESERVE > limits.max_bytes:
        raise ValueError("terminal publication reserve exceeded")
    caller.publish(
        directory / "terminal.json",
        dict(
            **{k: v for k, v in info.items() if k != "bytes"},
            **dataclasses.asdict(release),
            run_head=attempt["run_head"],
            elapsed_seconds=elapsed,
            bytes=written + caller.METADATA_RESERVE,
            stream_bytes=info["bytes"],
        ),
    )
    _self_memory(c.memory)
    _disk_ok(directory, limits, c.memory)
    if os.getppid() != supervisor:
        raise ValueError("terminal preparation lost its supervisor")
    receipt.prepare_acceptance(
        directory,
        started_wall_ns,
        started_ns,
        seconds * 10**9,
        monitor,
    )


def _admission_phase(path: Path, c: Integration, mode: str, sender) -> None:
    with sender:
        sender.send(_admit(path, c, mode))


def _watched_response(target, args, context, deadline, c, directory, limits, baseline):
    receive, send = context.Pipe(duplex=False)
    with receive, send:
        _watch(
            context.Process(target=target, args=(*args, send)),
            deadline,
            c,
            directory,
            limits,
            baseline,
        )
        if not receive.poll():
            raise ValueError("watched phase did not return verified evidence")
        return receive.recv()


def _preliminary_seconds(c: Integration, mode: str) -> int | float:
    if mode == "development" and c.id == launch.REFERENCE_QUOTA_ID:
        released = _tracked(REPO_ROOT / c.release_dir / "development.json")
        accepted = _terminal(
            REPO_ROOT / c.attempt_dir / "smoke", released["smoke_sha256"], "smoke", c
        )
        return c.development.seconds - math.ceil(accepted["elapsed_seconds"])
    prior_max = {"smoke": 0, "development": c.smoke.seconds, "final": c.development.seconds}
    return attempt_wall_seconds(c, mode, getattr(c, mode)) - prior_max[mode]


def _supervised_admit(path, c, mode, context, started, directory, baseline):
    limits = getattr(c, mode)
    return _watched_response(
        _admission_phase,
        (path, c, mode),
        context,
        started + _preliminary_seconds(c, mode) - c.memory.shutdown_seconds,
        c,
        directory,
        limits,
        baseline,
    )


def _accept_phase(directory: Path, started_wall_ns: int, started_ns: int, sender) -> None:
    with sender:
        sender.send(receipt.accept(directory, started_wall_ns, started_ns))


def _start_attempt(
    directory: Path, release: Release, limits: caller.Limits, memory: Memory
) -> None:
    root = directory.parent
    root.mkdir(exist_ok=True)
    caller.sync_dir(root.parent)
    if shutil.disk_usage(root).free < limits.max_bytes + memory.disk_reserve_bytes:
        raise ValueError("disk reserve unavailable")
    directory.mkdir(mode=0o700)
    caller.sync_dir(root)
    caller.publish(
        directory / "attempt.json",
        dict(**dataclasses.asdict(release), run_head=_git("rev-parse", "HEAD").strip().decode()),
    )
    procedural.record_access(directory, release)


def _stop_attempt(context, directory: Path, mode: str, counts: tuple[int, int], deadline: float):
    # This receipt is diagnostic only. No digest is exported on failure.
    if time.monotonic() >= deadline:
        return
    process = context.Process(
        target=caller.publish,
        args=(
            directory / "stop.json",
            dict(
                status="technical-stop",
                mode=mode,
                observed_reserved=counts[0],
                confirmed_completed=counts[1],
            ),
        ),
    )
    process.start()
    process.join(timeout=max(0.0, deadline - time.monotonic()))
    if process.is_alive():
        process.kill()
        process.join(timeout=0)


def run(
    path: Path,
    mode: str,
    *,
    start: tuple[int, int] | None = None,
    report_limit: Callable[[int], None] | None = None,
) -> tuple[str, int]:
    """Return the acceptance digest only after a complete supervised attempt."""
    started_wall_ns, started_ns = (
        start if start is not None else (time.time_ns(), time.monotonic_ns())
    )
    started = started_ns / 1e9
    c = load(path)
    _require_release(c, mode)
    if (
        platform.system() != "Darwin"
        or platform.machine() != "arm64"
        or any(os.environ.get(key) != "1" for key in ("HF_HUB_OFFLINE", "TRANSFORMERS_OFFLINE"))
        or os.environ.get("PYTORCH_ENABLE_MPS_FALLBACK", "0") != "0"
    ):
        raise ValueError("offline Apple Silicon MPS without fallback required")
    directory = REPO_ROOT / c.attempt_dir / mode
    if directory.exists():
        raise FileExistsError("measured attempt is already spent")
    context = multiprocessing.get_context("spawn")
    baseline = _vm_host(c.poll_seconds)
    _host_ok(baseline, baseline, c.memory)
    release, limits, root = _supervised_admit(
        path,
        c,
        mode,
        context,
        started,
        directory,
        baseline,
    )
    if root / mode != directory:
        raise ValueError("admission returned a different attempt directory")
    seconds = attempt_wall_seconds(c, mode, limits)
    deadline = started + seconds
    worker_deadline = deadline - c.memory.shutdown_seconds
    if time.monotonic() >= worker_deadline:
        raise TimeoutError("attempt admission spent deadline")
    if report_limit is not None:
        report_limit(limits.seconds)
    _watch(
        context.Process(target=_start_attempt, args=(directory, release, limits, c.memory)),
        worker_deadline,
        c,
        directory,
        limits,
        baseline,
    )
    counters = context.Array("Q", 2, lock=False)
    try:
        monitor = _watch(
            context.Process(
                target=_worker,
                args=(c, release, limits, directory, worker_deadline, os.getpid(), counters),
            ),
            worker_deadline,
            c,
            directory,
            limits,
            baseline,
        )
        monitor["supervisor_rss"], monitor["supervisor_footprint"] = _self_memory(c.memory)
        _watch(
            context.Process(
                target=_prepare_terminal,
                args=(
                    c,
                    release,
                    limits,
                    directory,
                    tuple(counters),
                    (started_wall_ns, started_ns),
                    monitor,
                    os.getpid(),
                ),
            ),
            deadline,
            c,
            directory,
            limits,
            baseline,
        )
        _self_memory(c.memory)
        digest, charge_ns = _watched_response(
            _accept_phase,
            (directory, started_wall_ns, started_ns),
            context,
            deadline,
            c,
            directory,
            limits,
            baseline,
        )
        receipt.check_charge(started_ns, charge_ns, seconds)
        return digest, charge_ns
    except BaseException:
        # Diagnostics cannot make an attempt acceptable. In particular, a
        # failed stop write cannot rescue a missing or late acceptance link.
        try:
            diagnostic_deadline = deadline
            if deadline == math.inf:
                diagnostic_deadline = time.monotonic() + c.memory.shutdown_seconds
            _stop_attempt(context, directory, mode, tuple(counters), diagnostic_deadline)
        except OSError:
            pass
        raise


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
