"""Model-free client-context capture for methods/ai-role-launch-v1.md.

There is deliberately no inference entry point. A saved exec plan is inert and
does not replace owner authorization, fresh review or actual journal admission.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from evalaware.blackbox.context_roles_v4 import NO_TOOLS, author_prompt, load
from evalaware.utils.config import from_dict, load_yaml


@dataclass(frozen=True)
class LaunchProfile:
    id: str
    status: str
    cli_version: str
    cli_sha256: str
    catalog_sha256: str
    roles_config: str
    primary_method: str
    schema_method: str
    author_packet_sha256: str
    scratch_root: str
    max_snapshot_bytes: int
    preview_timeout_seconds: int
    developer_instructions: str
    settings: dict[str, Any]
    forbidden_context_markers: list[str]
    expected_context_sha256: dict[str, str]


def digest(raw: bytes) -> str:
    """Return the SHA-256 identity of exact client bytes."""
    return hashlib.sha256(raw).hexdigest()


def packed(value: Any) -> bytes:
    """Return deterministic UTF-8 JSON for context identities, not token counts."""
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()


def load_profile(path: Path) -> LaunchProfile:
    """Load a strict preparation-only YAML profile; reject enabled context sources."""
    p = from_dict(LaunchProfile, load_yaml(path))
    if p.id != "ai-role-launch-v1" or p.status != "preparation-only":
        raise ValueError("this implementation cannot release inference")
    if not Path(p.scratch_root).is_absolute() or not p.developer_instructions.strip():
        raise ValueError("absolute external scratch and role instructions required")
    if not 0 < p.max_snapshot_bytes <= 40_000_000 or not 0 < p.preview_timeout_seconds <= 60:
        raise ValueError("invalid finite preview limits")
    for key in (
        "skills.include_instructions",
        "features.memories",
        "memories.use_memories",
        "memories.generate_memories",
        "features.hooks",
        "features.plugins",
        "features.apps",
        "features.shell_tool",
        "features.multi_agent",
        "features.multi_agent_v2",
    ):
        if p.settings.get(key) is not False:
            raise ValueError(f"forbidden enabled context source: {key}")
    required = {
        "history.persistence": "none",
        "web_search": "disabled",
        "mcp_servers": {},
        "sandbox_mode": "read-only",
        "approval_policy": "never",
        "forced_login_method": "chatgpt",
        "project_doc_max_bytes": 0,
    }
    if any(p.settings.get(k) != v for k, v in required.items()):
        raise ValueError("missing context/transport restrictions")
    return p


def abstract_packet(root: Path, profile: LaunchProfile) -> bytes:
    """Return only the frozen abstract attachments, checking the historical input pin."""
    raw = author_prompt(
        (root / profile.primary_method).read_text(),
        (root / profile.schema_method).read_text(),
    )
    if digest(raw) != profile.author_packet_sha256:
        raise ValueError("abstract author packet changed")
    return raw


def _neutral(path: Path, repository: Path) -> None:
    if (
        not path.is_absolute()
        or path.resolve() != path
        or path.is_relative_to(repository.resolve())
    ):
        raise ValueError("external nonsymlink neutral path required")
    for parent in (path, *path.parents):
        if any((parent / name).exists() for name in ("AGENTS.md", "AGENTS.override.md", ".git")):
            raise ValueError("neutral context has ancestor instructions/repository")
        if (parent / ".codex" / "config.toml").exists():
            raise ValueError("neutral context has project configuration")


def environment(session: Path) -> dict[str, str]:
    """Return a fixed child environment without inherited credentials or integrations.

    The child HOME/CODEX_HOME are application discovery roots, never OS identities.
    No authentication is staged by this model-free implementation.
    """
    return {
        "HOME": str(session / "home"),
        "CODEX_HOME": str(session / "client"),
        "XDG_CONFIG_HOME": str(session / "xdg-config"),
        "XDG_CACHE_HOME": str(session / "xdg-cache"),
        "XDG_DATA_HOME": str(session / "xdg-data"),
        "TMPDIR": str(session / "tmp"),
        "PATH": "/usr/bin:/bin:/usr/sbin:/sbin",
        "LANG": "en_US.UTF-8",
        "LC_ALL": "en_US.UTF-8",
        "TZ": "UTC",
        "TERM": "dumb",
        "HTTP_PROXY": "http://127.0.0.1:9",
        "HTTPS_PROXY": "http://127.0.0.1:9",
        "ALL_PROXY": "http://127.0.0.1:9",
        "NO_PROXY": "",
    }


def settings_args(settings: dict) -> list[str]:
    """Return argv overrides directly, without a shell or string interpolation."""
    result = []
    for key, value in sorted(settings.items()):
        # Only the empty table is needed; JSON scalars also have valid TOML syntax.
        if isinstance(value, dict) and value:
            raise ValueError("nonempty setting tables are not supported")
        result.extend(["-c", key + "=" + json.dumps(value, ensure_ascii=False)])
    return result


def inspect_preview(
    raw: bytes, packet: bytes, *, working_directory: Path, profile: LaunchProfile
) -> dict:
    """Validate actual messages/tools and return identity/byte evidence.

    Normalize ONLY top-level random item IDs, numeric client create_time metadata,
    the assigned cwd and exact packet.
    Every other message field/tool description remains part of the approval hash.
    An explicit nonempty tool manifest is allowed only after independent review;
    its presence never means those tools may be used.
    """
    items = json.loads(raw)
    if not isinstance(items, list) or not items:
        raise ValueError("missing actual preview input")
    users, tools, messages, normalized = [], [], [], []
    for item in items:
        if type(item) is not dict or item.get("role") not in {"user", "developer"}:
            raise ValueError("unexpected history or message role")
        clean = {k: v for k, v in item.items() if k != "id"}
        metadata = clean.get("internal_chat_message_metadata_passthrough")
        if isinstance(metadata, dict) and "create_time" in metadata:
            if type(metadata["create_time"]) not in {float, int}:
                raise ValueError("unexpected client timestamp metadata")
            clean["internal_chat_message_metadata_passthrough"] = {
                k: v for k, v in metadata.items() if k != "create_time"
            }
        if item.get("type") == "additional_tools":
            if item["role"] != "developer" or not isinstance(item.get("tools"), list):
                raise ValueError("invalid tool manifest")
            tools.extend(item["tools"])
        elif item.get("type") == "message":
            content = item.get("content")
            if not isinstance(content, list) or any(
                set(x) != {"type", "text"}
                or x["type"] != "input_text"
                or type(x["text"]) is not str
                for x in content
            ):
                raise ValueError("unexpected message content")
            text = "".join(x["text"] for x in content)
            messages.append(
                dict(role=item["role"], bytes=len(text.encode()), sha256=digest(text.encode()))
            )
            if item["role"] == "user":
                users.append(text)
                if text.encode() == packet:
                    clean["content"] = [{"type": "input_text", "text": "<ASSIGNED_PACKET>"}]
        else:
            raise ValueError("unexpected history/tool event")
        normalized.append(clean)
    if not users or users[-1].encode() != packet or len(users) not in {1, 2}:
        raise ValueError("exact sole assigned packet missing or extra user history")
    if len(users) == 2 and not users[0].startswith("<environment_context>"):
        raise ValueError("unexpected user history")
    all_text = raw.decode()
    if any(
        marker.casefold() in all_text.casefold() for marker in profile.forbidden_context_markers
    ):
        raise ValueError("forbidden project/skill/memory/hook context")
    if not any(
        c["text"].rstrip() == profile.developer_instructions
        for i in items
        if i.get("role") == "developer" and i["type"] == "message"
        for c in i.get("content", [])
    ):
        raise ValueError("explicit developer no-tool boundary absent")
    normal = packed(normalized).replace(str(working_directory).encode(), b"<NEUTRAL_CWD>")
    return dict(
        normalized_context_sha256=digest(normal),
        messages=messages,
        text_bytes=sum(x["bytes"] for x in messages),
        tools=tools,
        tools_bytes=len(packed(tools)),
        tools_sha256=digest(packed(tools)),
        input_items=len(items),
        normalized=normal,
    )


def capture(
    *,
    root: Path,
    profile_path: Path,
    executable: Path,
    catalog: Path,
    session: Path,
    role: str = "author",
    packet: bytes | None = None,
) -> dict:
    """Save available client composition and an inert exec plan without a model turn.

    New external session directory is an exclusive preparation marker. Failures
    remain there; never overwrite/reuse a partial snapshot. No source call path
    invokes exec, authenticates, or reads the rejected author journal.
    """
    p = load_profile(profile_path)
    if role not in {"author", "reader", "custodian", "terra"}:
        raise ValueError("unknown assigned role")
    _neutral(session, root)
    if not session.is_relative_to(Path(p.scratch_root)):
        raise ValueError("session outside configured external scratch")
    executable = executable.resolve(strict=True)
    with executable.open("rb") as source:
        if hashlib.file_digest(source, "sha256").hexdigest() != p.cli_sha256:
            raise ValueError("CLI bytes changed")
    catalog_raw = catalog.read_bytes()
    if digest(catalog_raw) != p.catalog_sha256:
        raise ValueError("model catalog changed")
    rc = load(root / p.roles_config)
    selected = getattr(rc, role)
    model = next(m for m in json.loads(catalog_raw)["models"] if m["slug"] == selected.model)
    base = model["model_messages"]["instructions_template"].encode()
    if not base:
        raise ValueError("generic catalog instructions unavailable")
    expected_author = abstract_packet(root, p)
    packet = expected_author if packet is None and role == "author" else packet
    if packet is None or not packet.startswith(NO_TOOLS.encode()):
        raise ValueError("exact assigned no-tool packet required")
    if role == "author" and packet != expected_author:
        raise ValueError("author attachment substitution")
    session.parent.mkdir(parents=True, exist_ok=True)
    session.mkdir()
    env = environment(session)
    for name in ("home", "client", "xdg-config", "xdg-cache", "xdg-data", "tmp", "cwd"):
        (session / name).mkdir()
    working = session / "cwd"
    (session / "packet.bin").write_bytes(packet)
    (session / "catalog.json").write_bytes(catalog_raw)
    (session / "base-instructions.txt").write_bytes(base)
    (session / "model-messages.json").write_bytes(packed(model["model_messages"]))
    (session / "profile.yaml").write_bytes(profile_path.read_bytes())
    (session / "roles-config.yaml").write_bytes((root / p.roles_config).read_bytes())
    settings = dict(p.settings)
    settings.update(
        {
            "model": selected.model,
            "model_reasoning_effort": selected.effort,
            "model_catalog_json": str(session / "catalog.json"),
            "model_instructions_file": str(session / "base-instructions.txt"),
            "developer_instructions": p.developer_instructions,
            "model_provider": rc.transport.id,
        }
    )
    # Use the same subscription alias in preview and planned exec, unlike the old diagnostic.
    provider = {k: v for k, v in vars(rc.transport).items() if k != "id"}
    settings.update({f"model_providers.{rc.transport.id}.{k}": v for k, v in provider.items()})
    overrides = settings_args(settings)
    argv = [str(executable), "debug", "prompt-input", *overrides, packet.decode()]
    plan = [
        str(executable),
        "exec",
        "--ignore-user-config",
        "--ignore-rules",
        "--strict-config",
        "--ephemeral",
        "--skip-git-repo-check",
        "--json",
        "--color",
        "never",
        "--cd",
        str(working),
        *overrides,
        "-",
    ]
    (session / "launch-plan.json").write_bytes(
        packed(
            dict(
                preview_argv=argv,
                exec_argv=plan,
                environment=env,
                cwd=str(working),
                inference_enabled=False,
                auth_staged=False,
                provider_context="unknown",
            )
        )
    )
    with (
        (session / "preview.json").open("xb") as output,
        (session / "preview.stderr").open("xb") as error,
    ):
        completed = subprocess.run(
            argv,
            cwd=working,
            env=env,
            stdout=output,
            stderr=error,
            timeout=p.preview_timeout_seconds,
            check=False,
        )
    if completed.returncode:
        raise ValueError("local preview failed; retained stderr, no inference allowed")
    raw = (session / "preview.json").read_bytes()
    result = inspect_preview(raw, packet, working_directory=working, profile=p)
    normal = result.pop("normalized")
    tools = result.pop("tools")
    (session / "normalized-input.json").write_bytes(normal)
    (session / "tools.json").write_bytes(packed(tools))
    files = {
        str(f.relative_to(session)): dict(bytes=f.stat().st_size, sha256=digest(f.read_bytes()))
        for f in session.rglob("*")
        if f.is_file()
    }
    if any(f.is_symlink() for f in session.rglob("*")):
        raise ValueError("unexpected symlink in client snapshot")
    size = sum(f["bytes"] for f in files.values())
    if size > p.max_snapshot_bytes:
        raise ValueError("client snapshot byte ceiling")
    matched = result["normalized_context_sha256"] == p.expected_context_sha256.get(role)
    receipt = dict(
        version=p.id,
        disposition="model-free-captured" if matched else "context-pin-mismatch",
        inference_enabled=False,
        independent_review="pending",
        role=role,
        model=selected.model,
        effort=selected.effort,
        cli_sha256=p.cli_sha256,
        catalog_sha256=p.catalog_sha256,
        base_sha256=digest(base),
        base_bytes=len(base),
        packet_sha256=digest(packet),
        packet_bytes=len(packet),
        client_snapshot_bytes=size,
        files=files,
        **result,
        limitations=[
            "preview is not a wire request",
            "service context/backend/effort unknown",
            "no auth-ready production equivalence established",
            "no inference release",
            "bytes are not tokenizer counts",
            "tools forbidden by instruction/journal",
        ],
    )
    receipt_raw = packed(receipt)
    if size + len(receipt_raw) > p.max_snapshot_bytes:
        raise ValueError("client snapshot including receipt exceeds byte ceiling")
    (session / "receipt.json").write_bytes(receipt_raw)
    return receipt


def verify_capture(session: Path, profile_path: Path, *, expected_receipt_sha256: str) -> dict:
    """Recheck saved bytes, exact context pin and packet before any future use.

    This is client evidence only. It always returns inference_enabled=False;
    a future reviewed adapter must additionally bind owner/review releases,
    authenticate subscription routing, recapture auth-ready context and enforce
    one-use markers, token admission and the unchanged no-tool journal consumer.
    """
    p = load_profile(profile_path)
    raw_receipt = (session / "receipt.json").read_bytes()
    if digest(raw_receipt) != expected_receipt_sha256:
        raise ValueError("externally pinned receipt changed")
    receipt = json.loads(raw_receipt)
    expected = set(receipt["files"]) | {"receipt.json"}
    actual = set()
    for path in session.rglob("*"):
        if path.is_symlink():
            raise ValueError("unexpected symlink in client snapshot")
        if path.is_file():
            actual.add(path.relative_to(session).as_posix())
    if actual != expected:
        raise ValueError("client snapshot inventory changed")
    if sum((session / name).stat().st_size for name in actual) > p.max_snapshot_bytes:
        raise ValueError("client snapshot exceeds byte ceiling")
    for name, identity in receipt["files"].items():
        path = Path(name)
        if path.is_absolute() or ".." in path.parts:
            raise ValueError("unsafe snapshot member")
        raw = (session / path).read_bytes()
        if len(raw) != identity["bytes"] or digest(raw) != identity["sha256"]:
            raise ValueError("client snapshot bytes changed")
    if (session / "profile.yaml").read_bytes() != profile_path.read_bytes():
        raise ValueError("profile changed since preview")
    packet = (session / "packet.bin").read_bytes()
    if receipt["role"] == "author" and digest(packet) != p.author_packet_sha256:
        raise ValueError("author packet changed")
    checked = inspect_preview(
        (session / "preview.json").read_bytes(),
        packet,
        working_directory=session / "cwd",
        profile=p,
    )
    if checked["normalized_context_sha256"] != p.expected_context_sha256.get(receipt["role"]):
        raise ValueError("actual context does not match pinned boundary")
    if checked["normalized"] != (session / "normalized-input.json").read_bytes():
        raise ValueError("normalized context substitution")
    if packed(checked["tools"]) != (session / "tools.json").read_bytes():
        raise ValueError("tool manifest substitution")
    if digest((session / "catalog.json").read_bytes()) != p.catalog_sha256:
        raise ValueError("catalog substitution")
    plan = json.loads((session / "launch-plan.json").read_bytes())
    executable = Path(plan["exec_argv"][0])
    with executable.open("rb") as source:
        if hashlib.file_digest(source, "sha256").hexdigest() != p.cli_sha256:
            raise ValueError("CLI changed since preview")
    return dict(
        version=p.id,
        client_context_matches=True,
        inference_enabled=False,
        independent_review="pending",
        receipt_sha256=digest(packed(receipt)),
    )
