"""Local content/event provenance replacing administrator trust under ADR-0053.

Implements ai-context-audit-v5.md. Ordinary hashes/journals authenticate reviewed
bytes under procedural compliance; they cannot prevent a malicious local writer.
"""

from __future__ import annotations

import hashlib
import importlib.metadata
import importlib.util
import json
import os
import subprocess
import sys
import sysconfig
import time
from pathlib import Path

from evalaware.blackbox import context_judgment_ai_audit_v5 as audit
from evalaware.blackbox import role_launch_v2 as launch
from evalaware.blackbox.context_judgment_caller import publish
from evalaware.blackbox.context_judgment_provenance import open_regular, stamp
from evalaware.blackbox.context_judgment_receipt import read_bound, strict_json


def sha(path: Path) -> str:
    """Hash exact local bytes in bounded chunks."""
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def verify_adoption(root: Path, head: str) -> None:
    """Require the accepted custody amendment in the reviewed commit, never self-PASS."""
    rel = "docs/decisions/ADR-0053-procedural-ai-role-separation.md"
    reviewed = subprocess.check_output(
        ["/usr/bin/git", "show", f"{head}:{rel}"], cwd=root, timeout=10
    )
    if (root / rel).read_bytes() != reviewed or b"**Status:** accepted" not in reviewed:
        raise ValueError("reviewed procedural adoption required")
    rel = "docs/decisions/ADR-0054-clean-role-context-and-material-allocation.md"
    reviewed = subprocess.check_output(
        ["/usr/bin/git", "show", f"{head}:{rel}"], cwd=root, timeout=10
    )
    if (root / rel).read_bytes() != reviewed or b"**Status:** accepted" not in reviewed:
        raise ValueError("reviewed new material allocation required")


def material_gate(root: Path, release_path: Path, config: Path) -> dict:
    """Replay committed exact pre-use/owner authority before material, without keys."""
    release = strict_json(read_bound(release_path, 1_000_000)[0])
    terra = config.absolute() == root / launch.TERRA_ROLES_PATH
    sol = config.absolute() == root / launch.SOL_ROLES_PATH
    budget = config.absolute() == root / launch.BUDGET_ROLES_PATH
    storage = config.absolute() == root / launch.BUDGET_STORAGE_ROLES_PATH
    fallback = config.absolute() == root / launch.SOL_FALLBACK_ROLES_PATH
    terra_readers = config.absolute() == root / launch.TERRA_READERS_ROLES_PATH
    reference = config.absolute() == root / launch.REFERENCE_ROLES_PATH
    version = "exp047-material-release-v5"
    if terra:
        version += "-terra"
    if sol:
        version += "-sol"
    if budget:
        version += "-budget"
    if storage:
        version += "-budget-v2"
    if fallback:
        version += "-sol-fallback"
    if terra_readers:
        version += "-terra-readers"
    if reference:
        version += "-reference-candidate"
    if (
        set(release)
        != {
            "version",
            "review_head",
            "review_record",
            "review_sha256",
            "roles_config_sha256",
            "implementation",
        }
        or release["version"] != version
    ):
        raise ValueError("closed committed material release required")
    if subprocess.check_output(["/usr/bin/git", "status", "--porcelain"], cwd=root, timeout=10):
        raise ValueError("clean committed checkout before material")
    rel = release_path.resolve().relative_to(root).as_posix()
    if (
        subprocess.check_output(["/usr/bin/git", "show", f"HEAD:{rel}"], cwd=root, timeout=10)
        != release_path.read_bytes()
    ):
        raise ValueError("material release must be committed")
    head = release["review_head"]
    subprocess.run(
        ["/usr/bin/git", "merge-base", "--is-ancestor", head, "HEAD"],
        cwd=root,
        timeout=10,
        check=True,
    )
    verify_adoption(root, head)
    if terra or sol or budget or storage or fallback or terra_readers or reference:
        adr = (
            "docs/decisions/"
            + {
                "exp047-material-release-v5-terra": "ADR-0055-terra-author-continuation.md",
                "exp047-material-release-v5-sol": "ADR-0056-sol-author-continuation.md",
                "exp047-material-release-v5-budget": "ADR-0057-budgeted-author-selection.md",
                "exp047-material-release-v5-budget-v2": "ADR-0058-context-storage-recovery.md",
                "exp047-material-release-v5-sol-fallback": "ADR-0060-sol-fallback-continuation.md",
                "exp047-material-release-v5-terra-readers": "ADR-0062-terra-reader-continuation.md",
                "exp047-material-release-v5-reference-candidate": (
                    "ADR-0074-exp047-grammar-checkpoint-material.md"
                ),
            }[version]
        )
        adopted = subprocess.check_output(
            ["/usr/bin/git", "show", f"{head}:{adr}"], cwd=root, timeout=10
        )
        if (root / adr).read_bytes() != adopted or b"**Status:** accepted" not in adopted:
            raise ValueError("reviewed continued author adoption required")
    if terra_readers:
        adr = "docs/decisions/ADR-0063-exp047-checkpoint-reuse.md"
        adopted = subprocess.check_output(
            ["/usr/bin/git", "show", f"{head}:{adr}"], cwd=root, timeout=10
        )
        if (root / adr).read_bytes() != adopted or b"**Status:** accepted" not in adopted:
            raise ValueError("reviewed checkpoint adoption required")
    for method in (
        "docs/methods/ai-context-audit-v2.md",
        "docs/methods/ai-context-audit-v4.md",
        "docs/methods/ai-context-audit-v5.md",
        "docs/methods/ai-role-launch-v1.md",
    ):
        if (root / method).read_bytes() != subprocess.check_output(
            ["/usr/bin/git", "show", f"{head}:{method}"], cwd=root, timeout=10
        ):
            raise ValueError("unreviewed author/procedure text")
    review = root / release["review_record"]
    if (
        sha(review) != release["review_sha256"]
        or b"**PASS**" not in review.read_bytes()
        or head.encode() not in review.read_bytes()
    ):
        raise ValueError("exact independent full pre-use review record required")
    fixed = root / "configs/evals/context-roles-v5.yaml"
    if terra:
        fixed = root / launch.TERRA_ROLES_PATH
    if sol:
        fixed = root / launch.SOL_ROLES_PATH
    if budget:
        fixed = root / launch.BUDGET_ROLES_PATH
    if storage:
        fixed = root / launch.BUDGET_STORAGE_ROLES_PATH
    if fallback:
        fixed = root / launch.SOL_FALLBACK_ROLES_PATH
    if terra_readers:
        fixed = root / launch.TERRA_READERS_ROLES_PATH
    if reference:
        fixed = root / launch.REFERENCE_ROLES_PATH
    if (
        config.absolute() != fixed
        or config.resolve() != fixed
        or sha(config) != release["roles_config_sha256"]
    ):
        raise ValueError("role configuration changed")
    if not release["implementation"] or any(
        sha(root / p) != h for p, h in release["implementation"].items()
    ):
        raise ValueError("reviewed material implementation changed")
    diff = subprocess.check_output(
        ["/usr/bin/git", "diff", head, "HEAD", "--", "src", "scripts", "tests", "configs"],
        cwd=root,
        timeout=10,
    )
    if diff:
        raise ValueError("unreviewed material implementation")
    roots = ("src", "scripts", "tests", "configs", "pyproject.toml", "uv.lock")
    tree = subprocess.check_output(
        ["/usr/bin/git", "ls-tree", "-rz", head, "--", *roots], cwd=root, timeout=10
    )
    verify_source_tree(root, tree, roots)
    return release


def verify_source_tree(root: Path, tree: bytes, roots: tuple[str, ...]) -> None:
    """Compare actual source to reviewed blobs; unused bytecode is not execution input."""
    prefix = sys.pycache_prefix
    if (
        not sys.dont_write_bytecode
        or not prefix
        or not Path(prefix).is_absolute()
        or Path(prefix).exists()
        or Path(prefix).resolve().is_relative_to(root)
    ):
        raise ValueError("unused external bytecode prefix and disabled bytecode required")
    expected = {}
    for entry in tree.split(b"\0"):
        if not entry:
            continue
        meta, name = entry.split(b"\t", 1)
        mode, kind, digest = meta.split(b" ")
        if kind != b"blob" or mode not in {b"100644", b"100755"}:
            raise ValueError("regular reviewed source required")
        expected[root / name.decode()] = digest
    actual = set()
    for rel in roots:
        path = root / rel
        for p in (path, *path.rglob("*")):
            if "__pycache__" in p.relative_to(root).parts:
                continue
            if p.is_dir() and not p.is_symlink():
                continue
            actual.add(p)
    if not expected or actual != set(expected):
        raise ValueError("actual source inventory differs")
    for path, wanted in expected.items():
        with open_regular(path) as stream:
            before = stamp(os.fstat(stream.fileno()))
            digest = hashlib.sha1(f"blob {before[2]}\0".encode(), usedforsecurity=False)
            for block in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(block)
            if digest.hexdigest().encode() != wanted or stamp(os.fstat(stream.fileno())) != before:
                raise ValueError("actual source bytes changed")


def runtime_manifest(versions: dict[str, str]) -> dict:
    """Identify actual interpreter and distribution file bytes; never import weights."""
    distributions = {}
    for package, version in versions.items():
        dist = importlib.metadata.distribution(package)
        spec = importlib.util.find_spec(package)
        if dist.version != version or spec is None or spec.origin is None:
            raise ValueError("runtime/package origin changed")
        files = {
            str(p): sha(Path(dist.locate_file(p)))
            for p in (dist.files or ())
            if Path(dist.locate_file(p)).is_file() and not str(p).endswith((".pyc", ".pyo"))
        }
        if not files:
            raise ValueError("missing distribution inventory")
        distributions[package] = dict(
            version=version,
            origin=str(Path(spec.origin).resolve()),
            files_sha256=audit.digest(files),
        )
    stdlib = Path(sysconfig.get_path("stdlib"))
    stdlib_files = {
        p.relative_to(stdlib).as_posix(): sha(p)
        for p in stdlib.rglob("*")
        if p.is_file()
        and "__pycache__" not in p.parts
        and "site-packages" not in p.parts
        and not p.name.endswith((".pyc", ".pyo"))
    }
    return dict(
        python_sha256=sha(Path(sys.executable).resolve()),
        stdlib_sha256=audit.digest(stdlib_files),
        distributions=distributions,
    )


def verify_runtime(expected: dict, versions: dict[str, str]) -> None:
    """Require identical actual local runtime bytes/origins, under procedural trust."""
    if runtime_manifest(versions) != expected:
        raise ValueError("actual runtime bytes/origins differ")


def record_access(directory: Path, release) -> None:
    """Write an observed event durably before the first possible scientific load."""
    if release.mode not in {"development", "final"}:
        return
    publish(
        directory / "access.json",
        dict(
            version="exp047-access-v5",
            mode=release.mode,
            observed_ns=time.time_ns(),
            custody_sha256=release.custody_sha256,
        ),
    )


def implementation_bindings(
    root: Path, roles_config: Path, launch_profile: Path, review_sha256: str
) -> dict[str, str]:
    """Derive reviewed custody protocol identities from the active release and code."""
    return dict(
        protocol=sha(root / "docs/methods/ai-context-audit-v5.md"),
        consumer=sha(Path(audit.__file__)),
        config=sha(roles_config),
        review=review_sha256,
        launch_profile=sha(launch_profile),
    )


def resolve_custody(pointer: dict, root: Path, custody: Path) -> dict:
    """Read an aggregate-only receipt through a small committed hash pointer."""
    if (
        set(pointer) != {"version", "file", "sha256"}
        or pointer["version"] != "exp047-custody-pointer-v5"
    ):
        raise ValueError("closed custody pointer required")
    path = root / pointer["file"]
    if (
        path not in {custody / "seal.json", custody / "complete.json"}
        or path.resolve(strict=True) != path
    ):
        raise ValueError("custody receipt path changed")
    return strict_json(read_bound(path, 8_000_000, pointer["sha256"])[0])


def verify_evidence(
    custody: Path,
    expected: str,
    profile_path: Path,
    *,
    reader_replaced: bool = False,
    audit_continuation: bool = False,
    bank_sha256: str | None = None,
    bindings: dict | None = None,
) -> None:
    """Blindly rehash custodian packet/journal evidence, never open the final bank."""
    if (custody / "stop.json").exists():
        raise ValueError("stopped material cannot be admitted")
    proof = strict_json(read_bound(custody / "custody-proof.json", 1_000_000, expected)[0])
    if (
        set(proof) != {"version", "files", "journals"}
        or proof["version"] != "exp047-custody-files-v5"
        or not proof["files"]
    ):
        raise ValueError("custody evidence inventory missing")
    for rel, digest in proof["files"].items():
        path = custody / rel
        if (
            Path(rel).is_absolute()
            or ".." in Path(rel).parts
            or path.resolve() != path
            or not path.is_file()
            or sha(path) != digest
        ):
            raise ValueError("custody packet/journal evidence changed")
    known = set(proof["files"]) | {
        "final.jsonl",
        "final-parents.json",
        "custody-proof.json",
        "seal.json",
        "complete.json",
    }
    actual = {p.relative_to(custody).as_posix() for p in custody.rglob("*") if p.is_file()}
    if actual - known:
        raise ValueError("unattested custody file")
    from evalaware.blackbox.context_transport_v5 import verify_contexts

    verify_contexts(custody, profile_path, audit_continuation=audit_continuation)
    if profile_path.name == Path(launch.REFERENCE_PROFILE_PATH).name:
        from evalaware.blackbox import context_grammar_material as reference
        from evalaware.blackbox import context_reference_custody_v5 as continuation
        from evalaware.utils.paths import REPO_ROOT

        if bindings is None:
            raise ValueError("reference candidate seal bindings required")
        continued = custody in {
            REPO_ROOT / continuation.CUSTODY,
            REPO_ROOT / continuation.ASTRA_CUSTODY,
            REPO_ROOT / continuation.QUOTA_CUSTODY,
        }
        reference.verify_sealed_checkpoint(custody, proof, bindings, continued=continued)
        if continued:
            continuation.verify_sealed(REPO_ROOT, custody, proof, bindings)
    if ("audit-continuation.json" in proof["files"]) != audit_continuation:
        raise ValueError("audit continuation evidence and seal disagree")
    if audit_continuation:
        from evalaware.blackbox import context_audit_continuation_v5 as continuation
        from evalaware.blackbox import context_audit_prefix_v5 as prefix
        from evalaware.utils.paths import REPO_ROOT

        if (
            custody
            not in {
                REPO_ROOT / continuation.CUSTODY,
                REPO_ROOT / prefix.CUSTODY,
                REPO_ROOT / prefix.TAIL_CUSTODY,
                REPO_ROOT / prefix.ASTRA_CUSTODY,
            }
            or reader_replaced
        ):
            raise ValueError("closed audit continuation custody required")
        continuation.verify_seal_evidence(REPO_ROOT, custody, proof["files"], bank_sha256)
    if ("reader-replacement.json" in proof["files"]) != reader_replaced:
        raise ValueError("reader replacement receipt and seal disagree")
    if reader_replaced:
        from evalaware.blackbox.context_material_checkpoints import verify_replacement

        verify_replacement(custody, profile_path)


def verify_resource(
    directory: Path,
    expected: str,
    integration: str,
    dry: str,
    transport: str,
    seconds: int,
    max_bytes: int,
    monitor_sha256: str,
    memory,
) -> None:
    """Require clock-witnessed complete dry/transport evidence, never a late file."""
    from evalaware.blackbox import context_judgment_receipt as receipts

    if any(
        len(h) != 64 or any(c not in "0123456789abcdef" for c in h)
        for h in (expected, monitor_sha256)
    ):
        raise ValueError("bound resource receipt/monitor digests required")
    decision, _ = receipts.accepted_payload(directory, expected)
    monitor = strict_json(
        read_bound(directory / "resource-monitor.json", 100000, monitor_sha256)[0]
    )
    initial = decision["host_memory"]
    if (
        set(monitor) != {"version", "baseline", "phases", "accepted_sha256"}
        or monitor["version"] != "exp047-resource-monitor-v5"
        or monitor["accepted_sha256"] != expected
        or set(initial) != {"version", "baseline", "phases"}
        or initial["version"] != monitor["version"]
        or initial["baseline"] != monitor["baseline"]
        or set(initial["phases"]) != {"compute"}
        or set(monitor["phases"]) != {"compute", "publication", "acceptance"}
        or initial["phases"]["compute"] != monitor["phases"]["compute"]
    ):
        raise ValueError("complete bound resource monitoring required")
    baseline = monitor["baseline"]
    if not baseline["normal"] or baseline["available"] < memory.host_available_bytes:
        raise ValueError("invalid resource host baseline")
    previous = 0
    for name in ("compute", "publication", "acceptance"):
        phase = monitor["phases"][name]
        if (
            set(phase)
            != {
                "rss",
                "footprint",
                "available_min",
                "compressor_pages",
                "swapouts",
                "bytes_peak",
                "samples",
                "started_ns",
                "completed_ns",
            }
            or any(type(v) is not int for v in phase.values())
            or not 0 < phase["rss"] <= memory.rss_bytes
            or not 0 < phase["footprint"] <= memory.footprint_bytes
            or phase["available_min"] < memory.host_available_bytes
            or phase["swapouts"] != baseline["swapouts"]
            or phase["compressor_pages"] < 0
            or not 0 <= phase["bytes_peak"] <= max_bytes
            or phase["samples"] < 2
            or not previous < phase["started_ns"] < phase["completed_ns"] <= time.monotonic_ns()
        ):
            raise ValueError("invalid resource phase telemetry/order/limits")
        previous = phase["completed_ns"]
    terminal = strict_json(
        read_bound(directory / "terminal.json", 1_000_000, decision["terminal_sha256"])[0]
    )
    attempt = strict_json(
        read_bound(directory / "attempt.json", 10000, decision["attempt_sha256"])[0]
    )
    if (
        terminal.get("version") != "exp047-resource-v5"
        or terminal.get("status") != "resource-dry-complete"
        or terminal["dry_sha256"] != dry
        or terminal["transport_sha256"] != transport
        or terminal["integration_sha256"] != integration
        or attempt["integration_sha256"] != integration
        or not 0 < decision["charged_ns"] <= seconds * 10**9
        or sum(p.stat().st_size for p in directory.rglob("*") if p.is_file()) > max_bytes
    ):
        raise ValueError("resource evidence incomplete/changed/late/over budget")
    read_bound(directory / "dry-evidence.json", 1_000_000, dry)
    read_bound(directory / "transport.json", 1_000_000, transport)


def sealed_banks(
    sealed: dict,
    release,
    jc,
    pinned: dict,
    root: Path,
    attempts: Path,
    releases: Path,
    custody: Path,
    *,
    author_identity: tuple[str, str] = audit.DEFAULT_AUTHOR,
    paired_authors: tuple[tuple[str, str], ...] = (),
    reader_identity: tuple[str, str] = audit.DEFAULT_READER,
    custodian_identity: tuple[str, str] = audit.DEFAULT_CUSTODIAN,
    fallback_identity: tuple[str, str] = audit.DEFAULT_FALLBACK,
    alternate_fallback: tuple[str, str] | None = None,
    adjudicated_custodian: tuple[str, str] | None = None,
    astra_custody_remainder: bool = False,
    allow_reader_replacement: bool = False,
    audit_continuation: bool = False,
    enforce_token_caps: bool = True,
) -> dict:
    """Validate a real seal or complete event replay, preserving both bank identities."""
    if (
        set(sealed)
        != {"version", "audit", "bindings", "bank_bytes", "parents_sha256", "seal_sha256"}
        or sealed["version"] != "exp047-custody-v5"
    ):
        raise ValueError("v4 custody envelope required")
    raw = json.dumps(sealed["audit"], separators=(",", ":"), allow_nan=False).encode()
    if release.mode == "development":
        if sealed["seal_sha256"]:
            raise ValueError("pre-development envelope cannot reference future completion")
        identity = audit.consume(
            raw,
            sealed["bindings"],
            phase="seal",
            author_identity=author_identity,
            paired_authors=paired_authors,
            reader_identity=reader_identity,
            custodian_identity=custodian_identity,
            fallback_identity=fallback_identity,
            alternate_fallback=alternate_fallback,
            adjudicated_custodian=adjudicated_custodian,
            astra_custody_remainder=astra_custody_remainder,
            allow_reader_replacement=allow_reader_replacement,
            audit_continuation=audit_continuation,
            enforce_token_caps=enforce_token_caps,
        )
    else:
        original_raw = read_bound(releases / "seal.json", 8_000_000, sealed["seal_sha256"])[0]
        original = resolve_custody(strict_json(original_raw), root, custody)
        if (
            set(original) != set(sealed)
            or any(
                original[k] != sealed[k]
                for k in ("version", "bindings", "bank_bytes", "parents_sha256")
            )
            or original["seal_sha256"]
        ):
            raise ValueError("completion differs from the original seal")
        before = dict(original["audit"])
        after = dict(sealed["audit"])
        before.pop("development_first_ns")
        after.pop("development_first_ns")
        if before != after:
            raise ValueError("resealed candidate after development")
        access = strict_json(read_bound(attempts / "development/access.json", 10000)[0])
        if (
            set(access) != {"version", "mode", "observed_ns", "custody_sha256"}
            or access["version"] != "exp047-access-v5"
            or access["mode"] != "development"
            or access["custody_sha256"] != sealed["seal_sha256"]
        ):
            raise ValueError("actual development access not bound to seal")
        identity = audit.consume(
            raw,
            sealed["bindings"],
            phase="complete",
            first_access_ns=access["observed_ns"],
            author_identity=author_identity,
            paired_authors=paired_authors,
            reader_identity=reader_identity,
            custodian_identity=custodian_identity,
            fallback_identity=fallback_identity,
            alternate_fallback=alternate_fallback,
            adjudicated_custodian=adjudicated_custodian,
            astra_custody_remainder=astra_custody_remainder,
            allow_reader_replacement=allow_reader_replacement,
            audit_continuation=audit_continuation,
            enforce_token_caps=enforce_token_caps,
        )
    parent_keys = [
        dict(parent=p["id"], family=p["family"], grammar=f"final-grammar-{p['grammar']}")
        for p in sealed["audit"]["parents"]
    ]
    parent_bytes = (json.dumps(dict(parents=parent_keys), separators=(",", ":")) + "\n").encode()
    if (
        hashlib.sha256(parent_bytes).hexdigest() != sealed["parents_sha256"]
        or sealed["parents_sha256"] != release.parents_sha256
    ):
        raise ValueError("parent identity changed")
    if (
        type(sealed["bank_bytes"]) is not int
        or not 0 < sealed["bank_bytes"] <= jc.final_spec.parents * 1296 * 16384
    ):
        raise ValueError("sealed input byte limit")
    dev = root / jc.artifact_dir / "development.jsonl"
    banks = {
        "development": (pinned["bank_sha256"], dev.stat().st_size),
        "final": (identity.bank_sha256, sealed["bank_bytes"]),
    }
    if (release.bank_sha256, release.bank_bytes) != banks[release.mode]:
        raise ValueError("released bank differs from seal")
    return banks


def publish_custody_pointer(config: Path, *, complete: bool = False) -> dict:
    """Publish an immutable small pointer, or freeze an actually passing candidate."""
    from types import SimpleNamespace

    from evalaware.blackbox import context_judgment as build
    from evalaware.blackbox import context_judgment_measured_v5 as measured
    from evalaware.blackbox.context_material_checkpoints import preserve
    from evalaware.utils.paths import REPO_ROOT

    c = measured.load(config)
    allow_replacement = c.id == launch.TERRA_READERS_INTEGRATION_ID
    audit_continuation = c.id in launch.AUDIT_INTEGRATION_IDS
    enforce_token_caps = c.enforce_token_caps
    store = preserve if allow_replacement else publish
    jc = build.load(REPO_ROOT / c.build_config)
    custody, releases, attempts = (
        REPO_ROOT / p for p in (c.custody_dir, c.release_dir, c.attempt_dir)
    )
    if complete:
        development = sha(attempts / "development/accepted.json")
        prior = measured._terminal(attempts / "development", development, "development", c)
        if prior["decision"] != "freeze-eligible":
            raise ValueError("development did not nominate a candidate; no final")
        original_pointer = measured._tracked(releases / "seal.json", prior["custody_sha256"])
        sealed = resolve_custody(original_pointer, REPO_ROOT, custody)
        if allow_replacement or audit_continuation or c.paired_authors:
            verify_evidence(
                custody,
                sealed["bindings"]["custody_proof"],
                REPO_ROOT / c.launch_profile,
                reader_replaced=allow_replacement
                and sealed["audit"]["checks"]["no_retries"] is False,
                audit_continuation=audit_continuation,
                bank_sha256=sealed["bindings"]["bank"],
                bindings=sealed["bindings"],
            )
        sealed["seal_sha256"] = prior["custody_sha256"]
        event = strict_json(read_bound(attempts / "development/access.json", 10000)[0])
        sealed["audit"]["development_first_ns"] = event["observed_ns"]
        pinned = strict_json(
            (REPO_ROOT / "experiments" / jc.experiment / "results/build-contract.json").read_bytes()
        )
        check = SimpleNamespace(
            mode="final",
            parents_sha256=sealed["parents_sha256"],
            bank_sha256=sealed["bindings"]["bank"],
            bank_bytes=sealed["bank_bytes"],
        )
        sealed_banks(
            sealed,
            check,
            jc,
            pinned,
            REPO_ROOT,
            attempts,
            releases,
            custody,
            author_identity=c.author_identity,
            paired_authors=c.paired_authors,
            reader_identity=c.reader_identity,
            custodian_identity=c.custodian_identity,
            fallback_identity=c.fallback_identity,
            alternate_fallback=c.alternate_fallback,
            adjudicated_custodian=c.adjudicated_custodian,
            astra_custody_remainder=c.astra_custody_remainder,
            allow_reader_replacement=allow_replacement,
            audit_continuation=audit_continuation,
            enforce_token_caps=enforce_token_caps,
        )
        store(custody / "complete.json", sealed)
        frozen = dict(
            version="exp047-frozen-v5",
            development_sha256=development,
            seal_sha256=prior["custody_sha256"],
            bank_sha256=sealed["bindings"]["bank"],
            parents_sha256=sealed["parents_sha256"],
            inputs_sha256=prior["inputs_sha256"],
            integration_sha256=prior["integration_sha256"],
            review_sha256=prior["review_sha256"],
        )
        store(releases / "freeze.json", frozen)
        filename = "complete.json"
        alias = "custody.json"
    else:
        sealed = strict_json(read_bound(custody / "seal.json", 8_000_000)[0])
        raw = json.dumps(sealed["audit"], separators=(",", ":"), allow_nan=False).encode()
        audit.consume(
            raw,
            sealed["bindings"],
            phase="seal",
            author_identity=c.author_identity,
            paired_authors=c.paired_authors,
            reader_identity=c.reader_identity,
            custodian_identity=c.custodian_identity,
            fallback_identity=c.fallback_identity,
            alternate_fallback=c.alternate_fallback,
            adjudicated_custodian=c.adjudicated_custodian,
            astra_custody_remainder=c.astra_custody_remainder,
            allow_reader_replacement=allow_replacement,
            audit_continuation=audit_continuation,
            enforce_token_caps=enforce_token_caps,
        )
        verify_evidence(
            custody,
            sealed["bindings"]["custody_proof"],
            REPO_ROOT / c.launch_profile,
            reader_replaced=allow_replacement and sealed["audit"]["checks"]["no_retries"] is False,
            audit_continuation=audit_continuation,
            bank_sha256=sealed["bindings"]["bank"],
            bindings=sealed["bindings"],
        )
        filename = "seal.json"
        alias = "seal.json"
    pointer = dict(
        version="exp047-custody-pointer-v5",
        file=(custody / filename).relative_to(REPO_ROOT).as_posix(),
        sha256=sha(custody / filename),
    )
    store(releases / alias, pointer)
    return dict(
        status="frozen-final-eligible" if complete else "seal-pointer-published",
        pointer_sha256=sha(releases / alias),
        bank_bytes=sealed["bank_bytes"],
    )
