"""Auth-ready client snapshots for ADR-0054; material execution stays gated in v5.

Uses v1's exact preview normalization; credentials never enter public evidence.
Saved evidence is separate from mutable private client runtime/own review history.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
from dataclasses import dataclass, replace
from pathlib import Path
from types import SimpleNamespace

from evalaware.blackbox import context_author_budget
from evalaware.blackbox import role_launch_v1 as v1
from evalaware.blackbox.context_roles_v4 import NO_TOOLS
from evalaware.utils.config import from_dict, load_yaml

TERRA_PROFILE_ID = "ai-role-launch-v2-terra"
TERRA_PROFILE_PATH = "configs/evals/ai-role-launch-v2-terra.yaml"
TERRA_ROLES_PATH = "configs/evals/context-roles-v5-terra.yaml"
SOL_PROFILE_ID = "ai-role-launch-v2-sol"
SOL_PROFILE_PATH = "configs/evals/ai-role-launch-v2-sol.yaml"
SOL_ROLES_PATH = "configs/evals/context-roles-v5-sol.yaml"
SOL_ROLES_ID = "context-roles-v5-sol"
SOL_INTEGRATION_ID = "exp047-caller-integration-v5-sol"
SOL_AUTHOR = ("gpt-6.2-sol", "low")
BUDGET_PROFILE_ID = "ai-role-launch-v2-budget"
BUDGET_PROFILE_PATH = "configs/evals/ai-role-launch-v2-budget.yaml"
BUDGET_ROLES_PATH = "configs/evals/context-roles-v5-budget.yaml"
BUDGET_ROLES_ID = "context-roles-v5-budget"
BUDGET_INTEGRATION_ID = "exp047-caller-integration-v5-budget"
BUDGET_FOLLOWUP_ID = "ai-review-budget-followup-v1"
BUDGET_STORAGE_PROFILE_ID = "ai-role-launch-v2-budget-v2"
BUDGET_STORAGE_PROFILE_PATH = "configs/evals/ai-role-launch-v2-budget-v2.yaml"
BUDGET_STORAGE_ROLES_PATH = "configs/evals/context-roles-v5-budget-v2.yaml"
BUDGET_STORAGE_ROLES_ID = "context-roles-v5-budget-v2"
BUDGET_STORAGE_INTEGRATION_ID = "exp047-caller-integration-v5-budget-v2"
SOL_FALLBACK = ("gpt-6.2-sol", "medium")
SOL_FALLBACK_PROFILE_ID = "ai-role-launch-v2-sol-fallback"
SOL_FALLBACK_PROFILE_PATH = "configs/evals/ai-role-launch-v2-sol-fallback.yaml"
SOL_FALLBACK_ROLES_PATH = "configs/evals/context-roles-v5-sol-fallback.yaml"
SOL_FALLBACK_ROLES_ID = "context-roles-v5-sol-fallback"
SOL_FALLBACK_INTEGRATION_ID = "exp047-caller-integration-v5-sol-fallback"
TERRA_READERS = ("gpt-6.1-terra", "medium")
TERRA_READERS_PROFILE_ID = "ai-role-launch-v2-terra-readers"
TERRA_READERS_PROFILE_PATH = "configs/evals/ai-role-launch-v2-terra-readers.yaml"
TERRA_READERS_ROLES_PATH = "configs/evals/context-roles-v5-terra-readers.yaml"
TERRA_READERS_ROLES_ID = "context-roles-v5-terra-readers"
TERRA_READERS_INTEGRATION_ID = "exp047-caller-integration-v5-terra-readers"
ASTRA_FALLBACK = ("gpt-6-astra", "high")
ASTRA_FALLBACK_PROFILE_ID = "ai-role-launch-v2-astra-fallback"
ASTRA_FALLBACK_PROFILE_PATH = "configs/evals/ai-role-launch-v2-astra-fallback.yaml"
ASTRA_CUSTODIAN_PROFILE_ID = "ai-role-launch-v2-astra-custodian"
ASTRA_CUSTODIAN_PROFILE_PATH = "configs/evals/ai-role-launch-v2-astra-custodian.yaml"
GRAMMAR_PROFILE_ID = "ai-role-launch-v2-grammar-successor"
GRAMMAR_PROFILE_PATH = "configs/evals/ai-role-launch-v2-grammar-successor.yaml"
GRAMMAR_CASES_PROFILE_ID = "ai-role-launch-v2-grammar-cases"
GRAMMAR_CASES_PROFILE_PATH = "configs/evals/ai-role-launch-v2-grammar-cases.yaml"
GRAMMAR_STYLES_PROFILE_ID = "ai-role-launch-v2-grammar-styles"
GRAMMAR_STYLES_PROFILE_PATH = "configs/evals/ai-role-launch-v2-grammar-styles.yaml"
GRAMMAR_FRAMES_PROFILE_ID = "ai-role-launch-v2-grammar-frames"
GRAMMAR_FRAMES_PROFILE_PATH = "configs/evals/ai-role-launch-v2-grammar-frames.yaml"
GRAMMAR_PROSE_AUTHOR_ID = "ai-role-launch-v2-grammar-prose-author"
GRAMMAR_PROSE_AUTHOR_PATH = "configs/evals/ai-role-launch-v2-grammar-prose-author.yaml"
GRAMMAR_TABLE_AUTHOR_ID = "ai-role-launch-v2-grammar-table-author"
GRAMMAR_TABLE_AUTHOR_PATH = "configs/evals/ai-role-launch-v2-grammar-table-author.yaml"
REFERENCE_PROFILE_ID = "ai-role-launch-v2-reference-candidate"
REFERENCE_PROFILE_PATH = "configs/evals/ai-role-launch-v2-reference-candidate.yaml"
REFERENCE_ROLES_ID = "context-roles-v5-reference-candidate"
REFERENCE_ROLES_PATH = "configs/evals/context-roles-v5-reference-candidate.yaml"
REFERENCE_INTEGRATION_ID = "exp047-caller-integration-v5-reference-candidate"
REFERENCE_CONTINUATION_ID = "exp047-caller-integration-v5-reference-custody-continuation"
REFERENCE_ASTRA_ID = "exp047-caller-integration-v5-reference-custody-astra"
REFERENCE_QUOTA_ID = "exp047-caller-integration-v5-reference-custody-quota"
REFERENCE_INTEGRATION_IDS = {
    REFERENCE_INTEGRATION_ID,
    REFERENCE_CONTINUATION_ID,
    REFERENCE_ASTRA_ID,
    REFERENCE_QUOTA_ID,
}

SEPARATE_AUTHOR_PROFILES = {
    GRAMMAR_PROSE_AUTHOR_ID: context_author_budget.PROSE_ONLY,
    GRAMMAR_TABLE_AUTHOR_ID: context_author_budget.TABLE_ONLY,
}
GRAMMAR_PROFILES = {
    GRAMMAR_PROFILE_ID,
    GRAMMAR_CASES_PROFILE_ID,
    GRAMMAR_STYLES_PROFILE_ID,
    GRAMMAR_FRAMES_PROFILE_ID,
    *SEPARATE_AUTHOR_PROFILES,
}
GRAMMAR_AUDITOR = ("gpt-6.2-sol", "high")
REFERENCE_AUTHORS = (ASTRA_FALLBACK, GRAMMAR_AUDITOR)
AUDIT_CONTINUATION_INTEGRATION_ID = "exp047-caller-integration-v5-audit-continuation"
AUDIT_PREFIX_INTEGRATION_ID = "exp047-caller-integration-v5-audit-prefix"
AUDIT_TAIL_INTEGRATION_ID = "exp047-caller-integration-v5-audit-tail"
AUDIT_ASTRA_INTEGRATION_ID = "exp047-caller-integration-v5-audit-astra"
AUDIT_CHECKPOINT_IDS = {
    AUDIT_PREFIX_INTEGRATION_ID,
    AUDIT_TAIL_INTEGRATION_ID,
    AUDIT_ASTRA_INTEGRATION_ID,
}
AUDIT_INTEGRATION_IDS = {AUDIT_CONTINUATION_INTEGRATION_ID, *AUDIT_CHECKPOINT_IDS}
LARGE_SNAPSHOT_PROFILES = {
    BUDGET_STORAGE_PROFILE_ID,
    SOL_FALLBACK_PROFILE_ID,
    TERRA_READERS_PROFILE_ID,
    ASTRA_FALLBACK_PROFILE_ID,
    ASTRA_CUSTODIAN_PROFILE_ID,
    *GRAMMAR_PROFILES,
    REFERENCE_PROFILE_ID,
}
BUDGET_PROFILE_IDS = {BUDGET_PROFILE_ID, *LARGE_SNAPSHOT_PROFILES}
BUDGET_ROLES_IDS = {
    BUDGET_ROLES_ID,
    BUDGET_STORAGE_ROLES_ID,
    SOL_FALLBACK_ROLES_ID,
    TERRA_READERS_ROLES_ID,
}
HOST_DISABLED_PROFILES = {
    TERRA_PROFILE_ID: TERRA_ROLES_PATH,
    SOL_PROFILE_ID: SOL_ROLES_PATH,
    BUDGET_PROFILE_ID: BUDGET_ROLES_PATH,
    BUDGET_STORAGE_PROFILE_ID: BUDGET_STORAGE_ROLES_PATH,
    SOL_FALLBACK_PROFILE_ID: SOL_FALLBACK_ROLES_PATH,
    TERRA_READERS_PROFILE_ID: TERRA_READERS_ROLES_PATH,
    ASTRA_FALLBACK_PROFILE_ID: TERRA_READERS_ROLES_PATH,
    ASTRA_CUSTODIAN_PROFILE_ID: TERRA_READERS_ROLES_PATH,
    GRAMMAR_PROFILE_ID: TERRA_READERS_ROLES_PATH,
    GRAMMAR_CASES_PROFILE_ID: TERRA_READERS_ROLES_PATH,
    GRAMMAR_STYLES_PROFILE_ID: TERRA_READERS_ROLES_PATH,
    GRAMMAR_FRAMES_PROFILE_ID: TERRA_READERS_ROLES_PATH,
    **{id_: TERRA_READERS_ROLES_PATH for id_ in SEPARATE_AUTHOR_PROFILES},
    REFERENCE_PROFILE_ID: REFERENCE_ROLES_PATH,
}


@dataclass(frozen=True)
class Profile(v1.LaunchProfile):
    executable: str
    catalog_source: str
    credential_source: str
    reviewer_role: dict
    reviewer_instructions: str
    review_verification_command: str
    review_cpu_seconds: int
    review_elapsed_seconds: int
    review_max_bytes: int
    code_mode_host_sha256: str | None = None
    author_variant_sha256: list[str] | None = None


def installed_executable(p: Profile) -> Path:
    """Resolve a retained standalone release even if the installed alias advanced."""
    current = Path(p.executable).resolve(strict=True)
    release = current.parent.parent
    if current.name == "codex" and release.parent.name == "releases":
        _, separator, platform = release.name.partition("-")
        if separator and p.cli_version.startswith("codex-cli "):
            version = p.cli_version.removeprefix("codex-cli ")
            if version and version.replace(".", "").isdigit():
                pinned = release.with_name(f"{version}-{platform}") / "bin/codex"
                if pinned.is_file():
                    return pinned.resolve(strict=True)
    return current


def load_profile(path: Path) -> Profile:
    """Load the explicitly versioned context/credential policy, never a PASS claim."""
    p = from_dict(Profile, load_yaml(path))
    followup = p.id == BUDGET_FOLLOWUP_ID
    if (p.id, p.status) not in {
        ("ai-role-launch-v2", "pre-use-required"),
        ("ai-review-result-v1", "result-only"),
        ("ai-review-exp047-continuation-v1", "continuation-review-only"),
        (TERRA_PROFILE_ID, "pre-use-required"),
        (SOL_PROFILE_ID, "pre-use-required"),
        (BUDGET_PROFILE_ID, "pre-use-required"),
        (BUDGET_STORAGE_PROFILE_ID, "pre-use-required"),
        (SOL_FALLBACK_PROFILE_ID, "pre-use-required"),
        (TERRA_READERS_PROFILE_ID, "pre-use-required"),
        (ASTRA_FALLBACK_PROFILE_ID, "pre-use-required"),
        (ASTRA_CUSTODIAN_PROFILE_ID, "pre-use-required"),
        (GRAMMAR_PROFILE_ID, "pre-use-required"),
        (GRAMMAR_CASES_PROFILE_ID, "pre-use-required"),
        (GRAMMAR_STYLES_PROFILE_ID, "pre-use-required"),
        (GRAMMAR_FRAMES_PROFILE_ID, "pre-use-required"),
        *((id_, "pre-use-required") for id_ in SEPARATE_AUTHOR_PROFILES),
        (REFERENCE_PROFILE_ID, "pre-use-required"),
        (BUDGET_FOLLOWUP_ID, "continuation-review-only"),
    } or p.roles_config != (
        BUDGET_ROLES_PATH
        if followup
        else HOST_DISABLED_PROFILES.get(p.id, "configs/evals/context-roles-v5.yaml")
    ):
        raise ValueError("closed v2 launch policy required")
    # Reuse the strict no-context-source checks without changing the v1 contract.
    data = {k: getattr(p, k) for k in v1.LaunchProfile.__dataclass_fields__}
    proxy = v1.LaunchProfile(**dict(data, id="ai-role-launch-v1", status="preparation-only"))
    expected_snapshot_bytes = 3000000 if p.id in LARGE_SNAPSHOT_PROFILES else 2000000
    if p.max_snapshot_bytes != expected_snapshot_bytes or p.preview_timeout_seconds != 60:
        raise ValueError("changed context evidence allocation")
    if p.id in BUDGET_PROFILE_IDS:
        if p.author_variant_sha256 is None or len(set(p.author_variant_sha256)) != 3:
            raise ValueError("three pinned author packets required")
    elif p.author_variant_sha256 is not None:
        raise ValueError("author packet variants unavailable on historical profiles")
    for key in (
        "skills.include_instructions",
        "features.memories",
        "memories.use_memories",
        "memories.generate_memories",
        "features.hooks",
        "features.plugins",
        "features.apps",
    ):
        if proxy.settings.get(key) is not False:
            raise ValueError("enabled global context source")
    if (
        proxy.settings.get("mcp_servers") != {}
        or proxy.settings.get("history.persistence") != "none"
    ):
        raise ValueError("integrations/history must be absent")
    if not Path(p.credential_source).is_absolute() or not Path(p.scratch_root).is_absolute():
        raise ValueError("explicit external client/credential locations required")
    host_disabled = p.id in HOST_DISABLED_PROFILES
    continuation = p.status == "continuation-review-only" or host_disabled
    input_cap, output_cap = (64000, 8000) if continuation else (128000, 16000)
    if followup:
        input_cap, output_cap = 38000, 4000
    if p.reviewer_role != dict(
        model="gpt-6.2-sol" if host_disabled or followup else "gpt-6.1-sol",
        effort="high",
        input_tokens=input_cap,
        output_tokens=output_cap,
    ):
        raise ValueError("changed authorized reviewer allocation")
    if (
        p.review_cpu_seconds != (150 if followup else 300 if continuation else 600)
        or not 0 < p.review_elapsed_seconds <= 600
        or p.review_max_bytes != (16000000 if followup else 20000000 if continuation else 40000000)
    ):
        raise ValueError("changed finite review resources")
    if host_disabled and (
        p.settings.get("features.code_mode_host") is not False
        or p.settings.get("features.code_mode") is not False
        or p.settings.get("features.shell_tool") is not False
        or p.settings.get("suppress_unstable_features_warning") is not True
    ):
        raise ValueError("blind continuation launch must keep tools disabled")
    if host_disabled or p.status in {"result-only", "continuation-review-only"}:
        host = installed_executable(p).parent / "codex-code-mode-host"
        with host.open("rb") as stream:
            host_hash = hashlib.file_digest(stream, "sha256").hexdigest()
        if (
            host_hash != p.code_mode_host_sha256
            or policy(p, "reviewer").settings.get("features.code_mode_host") is not True
        ):
            raise ValueError("pinned installed verification host required")
    return p


def author_packets(root: Path, p: Profile) -> tuple[bytes, ...]:
    """Return the exact packets registered for this profile."""
    base = v1.abstract_packet(root, p)
    individual = p.id in SEPARATE_AUTHOR_PROFILES
    if individual:
        base = context_author_budget.individual_packet(base, SEPARATE_AUTHOR_PROFILES[p.id])
    elif p.id in GRAMMAR_PROFILES:
        base = context_author_budget.distinct_layout_packet(base)
        if p.id != GRAMMAR_PROFILE_ID:
            base += context_author_budget.REFERENCE_CASE_INSTRUCTIONS
        if p.id not in {GRAMMAR_PROFILE_ID, GRAMMAR_CASES_PROFILE_ID}:
            base += context_author_budget.LEGEND_STYLES
        if p.id == GRAMMAR_FRAMES_PROFILE_ID:
            base += context_author_budget.SYMBOLIC_FRAMES
    if p.id not in BUDGET_PROFILE_IDS:
        return (base,)
    b = context_author_budget.load(root / context_author_budget.CONFIG)
    packets = context_author_budget.packets(base, b, individual=individual)
    if [v1.digest(packet) for packet in packets] != p.author_variant_sha256:
        raise ValueError("budgeted author packet pins changed")
    return packets


def policy(p: Profile, role: str) -> Profile:
    """Return role-specific instructions; only independent reviewers have tools."""
    if role not in {"author", "reader", "custodian", "terra", "reviewer"}:
        raise ValueError("unknown role")
    if p.status == "result-only" and role != "reviewer":
        raise ValueError("result-only profile cannot launch material roles")
    if p.status == "continuation-review-only" and role != "reviewer":
        raise ValueError("continuation review profile cannot launch material roles")
    if role != "reviewer":
        return p
    settings = dict(p.settings)
    settings.update(
        {
            "features.shell_tool": True,
            "sandbox_mode": "workspace-write",
            "shell_environment_policy.inherit": "all",
        }
    )
    if p.id in HOST_DISABLED_PROFILES:
        settings["features.code_mode_host"] = True
    return replace(p, developer_instructions=p.reviewer_instructions, settings=settings)


def inventory(directory: Path) -> dict:
    """Hash noncredential startup files; never hash auth values into public evidence."""
    result = {}
    for path in directory.rglob("*"):
        if path.is_symlink():
            raise ValueError("unexpected client symlink")
        if path.is_file() and path != directory / "auth.json":
            result[path.relative_to(directory).as_posix()] = dict(
                bytes=path.stat().st_size, sha256=v1.digest(path.read_bytes())
            )
    return result


def material_role(p: Profile, rc, role: str):
    """Select the pinned request for this profile without changing the original roles."""
    assigned = getattr(rc, role)
    if p.id == REFERENCE_PROFILE_ID and role == "author":
        raise ValueError("the accepted author checkpoint must be replayed")
    if p.id in SEPARATE_AUTHOR_PROFILES:
        if role != "author":
            raise ValueError("individual grammar profile limited to its blind author")
        model, effort = ASTRA_FALLBACK if p.id == GRAMMAR_PROSE_AUTHOR_ID else GRAMMAR_AUDITOR
        return replace(assigned, model=model, effort=effort)
    if p.id in GRAMMAR_PROFILES:
        if role not in {"author", "custodian"}:
            raise ValueError("successor profile limited to author and grammar custodian")
        model, effort = ASTRA_FALLBACK if role == "author" else GRAMMAR_AUDITOR
        return replace(assigned, model=model, effort=effort)
    if p.id == ASTRA_FALLBACK_PROFILE_ID:
        if role != "terra":
            raise ValueError("Astra profile limited to the assigned fallback role")
        return replace(assigned, model=ASTRA_FALLBACK[0], effort=ASTRA_FALLBACK[1])
    if p.id == ASTRA_CUSTODIAN_PROFILE_ID:
        if role != "custodian":
            raise ValueError("Astra profile limited to the assigned custodian role")
        return replace(assigned, model=ASTRA_FALLBACK[0], effort=ASTRA_FALLBACK[1])
    return assigned


def auth_ready(executable: Path, session: Path, p: Profile, env: dict) -> None:
    """Stage only existing ChatGPT credentials privately and check local login mode."""
    source = Path(p.credential_source)
    if source.is_symlink() or not source.is_file():
        raise ValueError("existing subscription credential file required")
    raw = source.read_bytes()
    auth = json.loads(raw)
    if (
        auth.get("auth_mode") != "chatgpt"
        or not isinstance(auth.get("tokens"), dict)
        or auth.get("OPENAI_API_KEY")
    ):
        raise ValueError("subscription credentials only; no API key")
    target = session / "client" / "auth.json"
    with target.open("xb") as stream:
        stream.write(raw)
    target.chmod(0o600)
    status = subprocess.run(
        [str(executable), "login", "status"],
        env=env,
        cwd=session / "cwd",
        capture_output=True,
        timeout=10,
        check=False,
    )
    if status.returncode or b"Logged in using ChatGPT" not in status.stdout + status.stderr:
        raise ValueError("auth-ready subscription login unavailable")


def capture(
    *,
    root: Path,
    profile_path: Path,
    executable: Path,
    catalog: Path,
    session: Path,
    role: str,
    packet: bytes,
    review_command: str | None = None,
) -> dict:
    """Save the actual local auth-ready preview BEFORE any model call, without one."""
    from evalaware.blackbox.context_roles_v5 import load

    p = policy(load_profile(profile_path), role)
    if review_command is not None and role != "reviewer":
        raise ValueError("verification command belongs to an independent reviewer")
    v1._neutral(session, root)
    if not session.is_relative_to(Path(p.scratch_root)):
        raise ValueError("session outside neutral profile root")
    if executable == Path(p.executable):
        executable = installed_executable(p)
    else:
        executable = executable.resolve(strict=True)
    with executable.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != p.cli_sha256:
            raise ValueError("installed CLI changed")
    catalog_raw = catalog.read_bytes()
    if v1.digest(catalog_raw) != p.catalog_sha256:
        raise ValueError("catalog changed")
    rc = load(root / p.roles_config)
    selected = (
        SimpleNamespace(**p.reviewer_role) if role == "reviewer" else material_role(p, rc, role)
    )
    if role == "author" and packet not in author_packets(root, p):
        raise ValueError("abstract author attachment changed")
    if role != "reviewer" and not packet.startswith(NO_TOOLS.encode()):
        raise ValueError("material role requires unchanged no-tool packet")
    model = next(m for m in json.loads(catalog_raw)["models"] if m["slug"] == selected.model)
    base = model["model_messages"]["instructions_template"].encode()
    if not base:
        raise ValueError("generic base unavailable")
    session.parent.mkdir(parents=True, exist_ok=True)
    session.mkdir()
    for name in ("evidence", "client", "home", "cwd", "tmp", "xdg-config", "xdg-cache", "xdg-data"):
        (session / name).mkdir()
    evidence = session / "evidence"
    env = v1.environment(session)
    env.update(PYTHONDONTWRITEBYTECODE="1", PYTHONPYCACHEPREFIX=str(session / "unused-bytecode"))
    auth_ready(executable, session, p, env)
    initial = {
        "packet.bin": packet,
        "catalog.json": catalog_raw,
        "base-instructions.txt": base,
        "model-messages.json": v1.packed(model["model_messages"]),
        "profile.yaml": profile_path.read_bytes(),
        "roles-config.yaml": (root / p.roles_config).read_bytes(),
    }
    for name, raw in initial.items():
        (evidence / name).write_bytes(raw)
    settings = dict(p.settings)
    settings.update(
        {
            "model": selected.model,
            "model_reasoning_effort": selected.effort,
            "model_catalog_json": str(evidence / "catalog.json"),
            "model_instructions_file": str(evidence / "base-instructions.txt"),
            "developer_instructions": p.developer_instructions,
            "model_provider": rc.transport.id,
        }
    )
    settings.update(
        {
            f"model_providers.{rc.transport.id}.{k}": v
            for k, v in vars(rc.transport).items()
            if k != "id"
        }
    )
    overrides = v1.settings_args(settings)
    preview = [str(executable), "debug", "prompt-input", *overrides, packet.decode()]
    execute = [
        str(executable),
        "exec",
        "--ignore-user-config",
        "--ignore-rules",
        "--strict-config",
        "--skip-git-repo-check",
        "--json",
        "--color",
        "never",
        "--cd",
        str(session / "cwd"),
        *([] if role == "reviewer" else ["--ephemeral"]),
        *overrides,
        "-",
    ]
    online = {
        k: v
        for k, v in env.items()
        if k not in {"HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "NO_PROXY"}
    }
    (evidence / "launch.json").write_bytes(
        v1.packed(
            dict(
                preview_argv=preview,
                exec_argv=execute,
                preview_environment=env,
                exec_environment=online,
                cwd=str(session / "cwd"),
                differences=[
                    "offline proxies removed for subscription exec",
                    "reviewer retains only its own fresh session for changed-risk follow-up",
                ],
                allowed_review_commands=[review_command or p.review_verification_command]
                if role == "reviewer"
                else [],
                auth_mode="chatgpt",
                credential_values_in_evidence=False,
            )
        )
    )
    with (
        (evidence / "preview.json").open("xb") as out,
        (evidence / "preview.stderr").open("xb") as err,
    ):
        done = subprocess.run(
            preview,
            cwd=session / "cwd",
            env=env,
            stdout=out,
            stderr=err,
            timeout=p.preview_timeout_seconds,
            check=False,
        )
    if done.returncode:
        raise ValueError("auth-ready local preview failed")
    # Reviewers' assigned repository packet is intentional context; only startup
    # content is checked for accidental global project injection.
    inspect_policy = replace(
        p, forbidden_context_markers=[] if role == "reviewer" else p.forbidden_context_markers
    )
    checked = v1.inspect_preview(
        (evidence / "preview.json").read_bytes(),
        packet,
        working_directory=session / "cwd",
        profile=inspect_policy,
    )
    if role == "reviewer":
        items = json.loads((evidence / "preview.json").read_bytes())
        startup = v1.packed(
            [
                x
                for x in items
                if not (
                    x.get("role") == "user"
                    and any(c.get("text", "").encode() == packet for c in x.get("content", []))
                )
            ]
        )
        if any(m.casefold() in startup.decode().casefold() for m in p.forbidden_context_markers):
            raise ValueError("reviewer has global project/skill/memory context")
        # Workspace-write permission text includes this assigned private temp root.
        # Preserve all permission language; normalize only that known path identity.
        checked["normalized"] = checked["normalized"].replace(
            str(session / "tmp").encode(), b"<ASSIGNED_TMPDIR>"
        )
        checked["normalized_context_sha256"] = v1.digest(checked["normalized"])
    (evidence / "normalized-input.json").write_bytes(checked.pop("normalized"))
    (evidence / "tools.json").write_bytes(v1.packed(checked.pop("tools")))
    (evidence / "client-startup.json").write_bytes(v1.packed(inventory(session / "client")))
    files = {
        f.name: dict(bytes=f.stat().st_size, sha256=v1.digest(f.read_bytes()))
        for f in evidence.iterdir()
    }
    record = dict(
        version=p.id,
        role=role,
        auth_ready=True,
        independent_review="required",
        model=selected.model,
        effort=selected.effort,
        input_cap=selected.input_tokens,
        output_cap=selected.output_tokens,
        packet_sha256=v1.digest(packet),
        base_sha256=v1.digest(base),
        profile_sha256=v1.digest(profile_path.read_bytes()),
        files=files,
        **checked,
        client_context_matches=checked["normalized_context_sha256"]
        == p.expected_context_sha256.get(role),
        limitations=[
            "not a full wire request",
            "service context/backend/effort unknown",
            "tools remain described; material tool use forbidden",
            "no token fit inferred from bytes",
        ],
    )
    (evidence / "receipt.json").write_bytes(v1.packed(record))
    if size(session) > (p.review_max_bytes if role == "reviewer" else p.max_snapshot_bytes):
        raise ValueError("client context byte ceiling")
    return record


def size(session: Path) -> int:
    """Return complete private-runtime/evidence bytes for the context budget."""
    plan_path = session / "evidence/launch.json"
    executable = (
        Path(json.loads(plan_path.read_bytes())["exec_argv"][0]).resolve()
        if plan_path.exists()
        else None
    )
    total = 0
    for path in session.rglob("*"):
        try:
            if path.is_symlink():
                parts = path.relative_to(session).parts
                if not (
                    len(parts) == 5
                    and parts[:3] == ("client", "tmp", "arg0-macos")
                    and parts[3].startswith("codex-arg0")
                    and parts[4] in {"apply_patch", "applypatch"}
                    and executable is not None
                    and path.resolve(strict=True) == executable
                ):
                    raise ValueError("client context symlink")
                # Stock CLI argv0 aliases borrow the already pinned runtime; charge
                # the link bytes, never the 280MB executable again for each alias.
                total += path.lstat().st_size
            elif path.is_file():
                total += path.stat().st_size
        except FileNotFoundError:
            # CLI-owned temporary runtime entries may disappear on graceful exit;
            # immutable evidence is separately checked after execution.
            continue
    return total


def verify(session: Path, profile_path: Path, expected: str, *, before_call: bool = False) -> dict:
    """Replay exact available evidence; optionally require unchanged fresh startup files."""
    evidence = session / "evidence"
    raw = (evidence / "receipt.json").read_bytes()
    if v1.digest(raw) != expected:
        raise ValueError("externally pinned context receipt changed")
    r = json.loads(raw)
    p = policy(load_profile(profile_path), r["role"])
    if size(session) > (p.review_max_bytes if r["role"] == "reviewer" else p.max_snapshot_bytes):
        raise ValueError("client context byte ceiling")
    if {f.name for f in evidence.iterdir()} != set(r["files"]) | {"receipt.json"}:
        raise ValueError("context evidence inventory changed")
    for name, identity in r["files"].items():
        if Path(name).name != name:
            raise ValueError("unsafe context member")
        data = (evidence / name).read_bytes()
        if len(data) != identity["bytes"] or v1.digest(data) != identity["sha256"]:
            raise ValueError("context evidence bytes changed")
    if (evidence / "profile.yaml").read_bytes() != profile_path.read_bytes():
        raise ValueError("launch profile changed")
    if r["normalized_context_sha256"] != p.expected_context_sha256.get(r["role"]):
        raise ValueError("actual context differs from reviewed pin")
    if r["role"] == "author" and r["packet_sha256"] not in (
        p.author_variant_sha256 or [p.author_packet_sha256]
    ):
        raise ValueError("author packet changed")
    if before_call and json.loads((evidence / "client-startup.json").read_bytes()) != inventory(
        session / "client"
    ):
        raise ValueError("client startup state changed since preview")
    if before_call:
        auth = json.loads((session / "client/auth.json").read_bytes())
        if (
            auth.get("auth_mode") != "chatgpt"
            or not isinstance(auth.get("tokens"), dict)
            or auth.get("OPENAI_API_KEY")
        ):
            raise ValueError("subscription-only authentication changed")
    plan = json.loads((evidence / "launch.json").read_bytes())
    with Path(plan["exec_argv"][0]).open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != p.cli_sha256:
            raise ValueError("CLI changed after preview")
    return r
