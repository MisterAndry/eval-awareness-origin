"""Stdlib-only retirement of newly managed recovery payloads after successful admission.

Never deletes canonical LoRA weights, headers, generations, logs, historical checkpoints or
activation caches. Every counterpart/complete full-state digest is verified before mutation.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import time
from pathlib import Path
from typing import Any


def sha(path: Path, deadline: float | None = None) -> str:
    """Return a streaming content digest."""
    value = hashlib.sha256()
    with path.open("rb") as stream:
        while chunk := stream.read(1024 * 1024):
            if deadline is not None and time.monotonic() >= deadline:
                raise TimeoutError("managed retirement finite IO deadline")
            value.update(chunk)
    return value.hexdigest()


def sync(path: Path) -> None:
    """Fsync a directory to make unlink/rename durable."""
    fd = os.open(path, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def no_alias(path: Path, root: Path) -> bool:
    """Require a real descendant and reject every symlink in the managed path chain."""
    return path.resolve().is_relative_to(root.resolve()) and not any(
        item.is_symlink() for item in (path, *path.parents) if item.is_relative_to(root)
    )


def retire_payloads(
    root: Path,
    *,
    final_step: int,
    adapter_sha256: str,
    identity_sha256: str,
    deadline: float | None = None,
) -> dict[str, Any]:
    """Retire latest-two full states iff BOTH have verified canonical LoRA counterparts.

    A valid exclusive retirement receipt makes interruption/retry idempotent. Files already
    absent without that exact receipt fail closed. Caller supplies an admitted final adapter
    hash; this function never infers scientific/model success from checkpoint existence.
    """
    root = root.absolute()
    output = root.parent
    if (
        root.name != "recovery"
        or root.is_symlink()
        or not no_alias(root, output)
        or type(final_step) is not int
        or final_step < 1
        or any(
            not re.fullmatch("[0-9a-f]{64}", value) for value in (adapter_sha256, identity_sha256)
        )
    ):
        raise ValueError("exact new managed recovery namespace/admitted final identity required")
    latest = json.loads((root / "latest.json").read_text())
    if (
        latest.get("step") != final_step
        or latest.get("identity_sha256") != identity_sha256
        or (latest.get("canonical") or {}).get("sha256") != adapter_sha256
    ):
        raise ValueError("final canonical counterpart differs from admitted adapter")
    generations = sorted(
        p for p in root.glob("generation-*") if re.fullmatch("generation-[0-9]{8}", p.name)
    )
    if len(generations) != 2:
        raise ValueError("exact latest-two managed generations required before retirement")
    headers = []
    payloads = []
    for folder in generations:
        if not no_alias(folder, output):
            raise ValueError("aliased managed recovery generation")
        header = json.loads((folder / "header.json").read_text())
        canonical = header.get("canonical")
        if (
            not canonical
            or header.get("identity_sha256") != identity_sha256
            or header.get("generation") != folder.name
        ):
            raise ValueError("unverified or foreign recovery weight counterpart")
        weights = output / canonical["path"] / "adapter_model.safetensors"
        if not no_alias(weights, output) or sha(weights, deadline) != canonical["sha256"]:
            raise ValueError("missing/changed canonical adapter; preserve full recovery state")
        headers.append(header)
        payloads.append(folder / "state.pt")
    receipt = {
        "final_step": final_step,
        "adapter_sha256": adapter_sha256,
        "identity_sha256": identity_sha256,
        "generation_headers": headers,
    }
    path = root / "retirement.json"
    if path.exists():
        if json.loads(path.read_text()) != receipt:
            raise ValueError("retirement receipt differs; no further deletion")
    else:
        for payload, header in zip(payloads, headers, strict=True):
            if (
                not no_alias(payload, output)
                or not payload.is_file()
                or payload.stat().st_size != header["state_bytes"]
                or sha(payload, deadline) != header["state_sha256"]
            ):
                raise ValueError("full state corrupt/incomplete; no retirement")
        with path.open("x") as stream:
            json.dump(receipt, stream, sort_keys=True)
            stream.flush()
            os.fsync(stream.fileno())
        sync(root)
    for payload in payloads:
        if deadline is not None and time.monotonic() >= deadline:
            raise TimeoutError("managed retirement finite unlink deadline")
        if payload.exists():
            if not no_alias(payload, output):
                raise ValueError("aliased payload cannot be retired")
            payload.unlink()
            sync(payload.parent)
    sync(root)
    return receipt
