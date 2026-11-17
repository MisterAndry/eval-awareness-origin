"""Inert startup-boundary refusals; no model, bank, authentication or network."""

from __future__ import annotations

import copy
from dataclasses import replace
from pathlib import Path

import pytest

from evalaware.blackbox import role_launch_v1 as launch
from evalaware.blackbox.context_transport_v4 import validate_journal

ROOT = Path(__file__).resolve().parents[1]
PROFILE = ROOT / "configs/evals/ai-role-launch-v1.yaml"


def fixture_preview(profile, packet=b"inert packet", cwd="/neutral/cwd"):
    def message(role, text):
        return dict(
            type="message",
            role=role,
            id="random",
            content=[dict(type="input_text", text=text)],
            internal_chat_message_metadata_passthrough=dict(create_time=1.0, source="inert"),
        )

    return [
        dict(
            type="additional_tools",
            role="developer",
            id="random",
            tools=[dict(type="function", name="forbidden", description="inert tool")],
        ),
        message("developer", profile.developer_instructions),
        message("user", "<environment_context>" + cwd + "</environment_context>"),
        message("user", packet.decode()),
    ]


def inspect(items, profile, packet=b"inert packet", cwd=Path("/neutral/cwd")):
    return launch.inspect_preview(
        launch.packed(items), packet, working_directory=cwd, profile=profile
    )


def test_exact_abstract_packet_and_no_inherited_environment(monkeypatch):
    p = launch.load_profile(PROFILE)
    packet = launch.abstract_packet(ROOT, p)
    assert len(packet) == 4335 and launch.digest(packet) == p.author_packet_sha256
    monkeypatch.setenv("OPENAI_API_KEY", "inert-secret-sentinel")
    monkeypatch.setenv("CODEX_HOME", "/inert-global-home")
    monkeypatch.setenv("CODEX_THREAD_ID", "inert-parent-thread")
    env = launch.environment(Path("/neutral/session"))
    assert not any("inert-" in value for value in env.values())
    assert env["CODEX_HOME"] == "/neutral/session/client"
    assert env["HOME"] == "/neutral/session/home"
    assert "OPENAI_API_KEY" not in env and "CODEX_THREAD_ID" not in env


@pytest.mark.parametrize(
    "key", ["features.hooks", "memories.use_memories", "skills.include_instructions"]
)
def test_enabled_sources_refuse(tmp_path, key):
    import yaml

    data = launch.load_yaml(PROFILE)
    data["settings"][key] = True
    path = tmp_path / "bad.yaml"
    path.write_text(yaml.safe_dump(data))
    with pytest.raises(ValueError, match="forbidden enabled"):
        launch.load_profile(path)


@pytest.mark.parametrize(
    "injection", ["history", "assistant", "skill", "hook", "missing-boundary", "packet"]
)
def test_actual_preview_refuses_foreign_context(injection):
    p = launch.load_profile(PROFILE)
    items = fixture_preview(p)
    if injection == "history":
        items.insert(
            -1,
            dict(type="message", role="user", content=[dict(type="input_text", text="prior turn")]),
        )
    elif injection == "assistant":
        items[-1]["role"] = "assistant"
    elif injection in {"skill", "hook"}:
        text = "eval-awareness hidden skill" if injection == "skill" else "SessionStart injected"
        items[1]["content"].append(dict(type="input_text", text=text))
    elif injection == "missing-boundary":
        items[1]["content"][0]["text"] = "no restriction"
    else:
        items[-1]["content"][0]["text"] += "changed"
    with pytest.raises(ValueError):
        inspect(items, p)


def test_pin_ignores_only_declared_volatility_and_detects_tool_or_instruction_change():
    p = launch.load_profile(PROFILE)
    original = fixture_preview(p)
    baseline = inspect(original, p)["normalized_context_sha256"]
    changed = fixture_preview(p, b"different assigned packet", "/different/cwd")
    for item in changed:
        item["id"] = "another random id"
        if "internal_chat_message_metadata_passthrough" in item:
            item["internal_chat_message_metadata_passthrough"]["create_time"] = 2.0
    assert (
        inspect(changed, p, b"different assigned packet", Path("/different/cwd"))[
            "normalized_context_sha256"
        ]
        == baseline
    )
    for mutation in ("tool", "instruction", "metadata"):
        changed = copy.deepcopy(original)
        if mutation == "tool":
            changed[0]["tools"][0]["description"] = "changed tool capabilities"
        elif mutation == "instruction":
            changed[1]["content"].append(dict(type="input_text", text="additional directive"))
        else:
            changed[1]["internal_chat_message_metadata_passthrough"]["source"] = "changed"
        assert inspect(changed, p)["normalized_context_sha256"] != baseline


def test_neutral_path_refuses_repository_and_ancestor_guidance(tmp_path):
    with pytest.raises(ValueError, match="external"):
        launch._neutral(ROOT / "session", ROOT)
    (tmp_path / "AGENTS.md").write_text("inert injected guidance")
    with pytest.raises(ValueError, match="ancestor"):
        launch._neutral(tmp_path / "child", ROOT)


@pytest.mark.parametrize("substitute", ["binary", "catalog", "packet"])
def test_substitution_stops_before_preview(tmp_path, monkeypatch, substitute):
    p = launch.load_profile(PROFILE)
    executable, catalog = tmp_path / "cli", tmp_path / "catalog.json"
    executable.write_bytes(b"inert cli")
    roles = launch.load(ROOT / p.roles_config)
    catalog.write_bytes(
        launch.packed(
            dict(
                models=[
                    dict(
                        slug=roles.author.model,
                        model_messages=dict(instructions_template="inert generic instructions"),
                    )
                ]
            )
        )
    )
    p = replace(
        p,
        scratch_root=str(tmp_path),
        cli_sha256=launch.digest(executable.read_bytes()),
        catalog_sha256=launch.digest(catalog.read_bytes()),
    )
    monkeypatch.setattr(launch, "load_profile", lambda _: p)
    calls = []
    monkeypatch.setattr(launch.subprocess, "run", lambda *a, **k: calls.append(a))
    packet = launch.abstract_packet(ROOT, p)
    if substitute == "binary":
        executable.write_bytes(b"substituted cli")
    elif substitute == "catalog":
        catalog.write_bytes(b"substituted catalog")
    else:
        packet += b"substituted packet"
    with pytest.raises(ValueError):
        launch.capture(
            root=ROOT,
            profile_path=PROFILE,
            executable=executable,
            catalog=catalog,
            session=tmp_path / "session",
            packet=packet,
        )
    assert not calls and not (tmp_path / "session").exists()


def test_tool_event_is_still_forbidden_and_usage_is_not_discounted():
    events = [
        dict(type="thread.started", thread_id="inert"),
        dict(type="turn.started"),
        dict(type="item.completed", item=dict(type="agent_message", text="{}")),
        dict(type="turn.completed", usage=dict(input_tokens=12001, output_tokens=1)),
    ]

    def raw():
        return b"\n".join(launch.packed(e) for e in events)

    with pytest.raises(ValueError, match="token cap"):
        validate_journal(raw(), input_cap=12000, output_cap=16000)
    events[-1]["usage"]["input_tokens"] = 1
    events.insert(2, dict(type="item.started", item=dict(type="function_call", name="forbidden")))
    with pytest.raises(ValueError, match="forbidden tool"):
        validate_journal(raw(), input_cap=12000, output_cap=16000)


@pytest.mark.parametrize("mutation", [None, "base", "tools", "plan", "extra", "receipt", "cli"])
def test_full_inert_capture_and_replay_refuses_tampering(tmp_path, monkeypatch, mutation):
    from types import SimpleNamespace

    p = launch.load_profile(PROFILE)
    executable, catalog = tmp_path / "cli", tmp_path / "catalog-source.json"
    executable.write_bytes(b"inert executable never run")
    roles = launch.load(ROOT / p.roles_config)
    catalog.write_bytes(
        launch.packed(
            dict(
                models=[
                    dict(
                        slug=roles.author.model,
                        model_messages=dict(instructions_template="inert generic policy"),
                    )
                ]
            )
        )
    )
    session = tmp_path / "session"
    packet = launch.abstract_packet(ROOT, p)
    preview = fixture_preview(p, packet, str(session / "cwd"))
    context = inspect(preview, p, packet, session / "cwd")["normalized_context_sha256"]
    p = replace(
        p,
        scratch_root=str(tmp_path),
        cli_sha256=launch.digest(executable.read_bytes()),
        catalog_sha256=launch.digest(catalog.read_bytes()),
        expected_context_sha256={"author": context},
    )
    monkeypatch.setattr(launch, "load_profile", lambda _: p)

    def inert_preview(argv, **kwargs):
        assert argv[1:3] == ["debug", "prompt-input"]
        assert kwargs["cwd"] == session / "cwd"
        assert kwargs["env"]["CODEX_HOME"] == str(session / "client")
        kwargs["stdout"].write(launch.packed(preview))
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr(launch.subprocess, "run", inert_preview)
    result = launch.capture(
        root=ROOT, profile_path=PROFILE, executable=executable, catalog=catalog, session=session
    )
    pin = launch.digest((session / "receipt.json").read_bytes())
    assert result["disposition"] == "model-free-captured" and not result["inference_enabled"]
    if mutation is None:
        assert launch.verify_capture(session, PROFILE, expected_receipt_sha256=pin)[
            "client_context_matches"
        ]
        with pytest.raises(FileExistsError):
            launch.capture(
                root=ROOT,
                profile_path=PROFILE,
                executable=executable,
                catalog=catalog,
                session=session,
            )
        return
    member = {
        "base": "base-instructions.txt",
        "tools": "tools.json",
        "plan": "launch-plan.json",
        "extra": "foreign-history.json",
        "receipt": "receipt.json",
    }.get(mutation)
    target = executable if mutation == "cli" else session / member
    target.write_bytes(b"substituted bytes")
    with pytest.raises(ValueError, match="changed"):
        launch.verify_capture(session, PROFILE, expected_receipt_sha256=pin)
