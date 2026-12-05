#!/usr/bin/env python3
"""Codex MCP statusline provider for this workspace.

The provider is intentionally read-only: Codex supplies the current thread
snapshot in ``resources/read`` and this process formats it for the footer.
"""

from __future__ import annotations

import json
import sys
import time
from typing import Any

URI = "ui://evalaware-statusline/footer"
TOOL = {
    "name": "evalaware_statusline",
    "title": "EvalAware workspace",
    "description": "Show model, repository, run state, permissions, and context use.",
    "inputSchema": {"type": "object", "properties": {}},
    "_meta": {"openai/ui": {"entrypoints": [{"type": "statusline", "resourceUri": URI}]}},
}

_thread_id: str | None = None
_last_signature: str | None = None
_request_started: float | None = None
_last_event: float | None = None
_last_output_tokens: int | None = None
_last_output_at: float | None = None
_last_tps: float | None = None


def _text(value: str, color: str | None = None) -> dict[str, Any]:
    props: dict[str, Any] = {}
    if color:
        props["color"] = color
    return {"type": "text", "props": props, "children": [value]}


def _duration(seconds: float | None) -> str:
    """Format a monotonic duration as ``MM:SS`` or ``HH:MM:SS``."""
    if seconds is None:
        return "--:--"
    total = max(0, int(seconds))
    minutes, secs = divmod(total, 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours}:{minutes:02d}:{secs:02d}" if hours else f"{minutes:02d}:{secs:02d}"


def render(state: dict[str, Any]) -> dict[str, Any] | str:
    """Return the footer UI tree for one Codex statusline snapshot."""
    global _last_event, _last_output_at, _last_output_tokens, _last_signature
    global _last_tps, _request_started, _thread_id

    now = time.monotonic()
    thread = state.get("thread", {})
    current_thread_id = thread.get("id")
    if current_thread_id != _thread_id:
        _thread_id = current_thread_id
        _last_signature = None
        _request_started = None
        _last_event = now
        _last_output_tokens = None
        _last_output_at = None
        _last_tps = None

    model_info = thread.get("model", {})
    model = model_info.get("display_name") or model_info.get("id") or "Codex"
    reasoning = model_info.get("reasoning_level")
    model_label = f"{model}/{reasoning}" if reasoning else model

    workspace = thread.get("workspace", {})
    cwd = workspace.get("cwd") or "workspace"
    project = cwd.rsplit("/", 1)[-1] or cwd
    run_state = thread.get("agent", {}).get("state")
    approval = thread.get("approval", {}).get("policy")
    context = thread.get("usage", {}).get("context", {})
    usage = thread.get("usage", {}).get("total", {})
    output_tokens = usage.get("output_tokens")
    signature = json.dumps(
        {
            "state": run_state,
            "context": context,
            "total": usage,
            "approval": approval,
        },
        sort_keys=True,
    )
    if signature != _last_signature:
        _last_signature = signature
        _last_event = now
    active = run_state in {"starting", "thinking", "working", "waiting"}
    if active and _request_started is None:
        _request_started = now
    elif not active:
        _request_started = None
    if isinstance(output_tokens, int):
        if _last_output_tokens is not None and _last_output_at is not None:
            elapsed = now - _last_output_at
            if elapsed > 0 and output_tokens >= _last_output_tokens:
                _last_tps = (output_tokens - _last_output_tokens) / elapsed
        _last_output_tokens = output_tokens
        _last_output_at = now
    used_pct = context.get("used_percentage")
    if isinstance(used_pct, (int, float)):
        context_label = f"ctx {used_pct:.0f}%"
    else:
        context_label = "ctx ?"

    cache_read = usage.get("cache_read_input_tokens")
    total_input = usage.get("total_input_tokens")
    if isinstance(cache_read, int) and isinstance(total_input, int) and total_input > 0:
        cache_label = f"Cache: {cache_read / total_input * 100:.1f}%"
    else:
        cache_label = "Cache: --"
    tps_label = f"Last TPS: {_last_tps:.1f}" if _last_tps is not None else "Last TPS: --"
    request_time = _duration(now - _request_started if _request_started else None)
    event_time = _duration(now - _last_event if _last_event else None)
    diagnostics = [
        _text(
            f"{run_state or 'Ready'} | Request: {request_time} | Last event: {event_time}",
            "status-state",
        ),
        _text("Retry: -- | Retry overhead: --", "status-metadata"),
        _text(f"{tps_label} | TTFT: -- | {cache_label}", "status-usage"),
    ]
    existing = [
        _text(model_label, "status-model"),
        _text(project, "status-path"),
    ]
    if run_state:
        existing.append(_text(str(run_state), "status-state"))
    if approval:
        existing.append(_text(str(approval), "status-mode"))
    existing.append(_text(context_label, "status-usage"))
    return {
        "type": "col",
        "props": {"gap": 0},
        "children": [
            {"type": "row", "props": {"gap": 1, "wrap": "wrap"}, "children": existing},
            *diagnostics,
        ],
    }


def respond(method: str, params: dict[str, Any]) -> dict[str, Any]:
    """Handle one newline-delimited JSON-RPC request."""
    if method == "initialize":
        return {
            "protocolVersion": "2025-06-18",
            "capabilities": {"tools": {}, "resources": {}},
            "serverInfo": {"name": "evalaware-statusline", "version": "1.0"},
        }
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools": [TOOL]}
    if method == "tools/call":
        if params.get("name") != TOOL["name"]:
            raise ValueError("Unknown tool name")
        return {"content": [{"type": "text", "text": f"The statusline resource is {URI}."}]}
    if method == "resources/list":
        return {"resources": [{"name": "footer", "uri": URI, "mimeType": "application/json"}]}
    if method == "resources/templates/list":
        return {"resourceTemplates": []}
    if method == "resources/read":
        if params.get("uri") != URI:
            raise ValueError("Unknown resource URI")
        state = params.get("_meta", {}).get("com.openai/codex-statusline-state", {})
        return {
            "contents": [
                {
                    "uri": URI,
                    "mimeType": "application/json",
                    "text": json.dumps(render(state), ensure_ascii=False),
                }
            ]
        }
    raise KeyError(method)


def main() -> None:
    """Serve JSON-RPC requests until Codex closes stdin."""
    for line in sys.stdin.buffer:
        reply: dict[str, Any] = {"jsonrpc": "2.0", "id": None}
        try:
            request = json.loads(line)
            if not isinstance(request, dict) or not isinstance(request.get("method"), str):
                reply["error"] = {"code": -32600, "message": "Invalid request"}
            elif "id" not in request:
                continue
            else:
                reply["id"] = request["id"]
                reply["result"] = respond(request["method"], request.get("params", {}))
        except json.JSONDecodeError:
            reply["error"] = {"code": -32700, "message": "Parse error"}
        except KeyError:
            reply["error"] = {"code": -32601, "message": "Method not found"}
        except (TypeError, ValueError, AttributeError):
            reply["error"] = {"code": -32602, "message": "Invalid parameters"}
        print(json.dumps(reply, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
