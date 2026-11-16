"""Non-admitting host diagnostic for the EXP-047 protected-host supplement.

Implements docs/methods/context-judgment-protected-host-v3.md. Reads metadata
only: no final files, key contents, credentials, scientific imports or sudo.
Existence and ownership never constitute custody, isolation or model release.
"""

from __future__ import annotations

import os
import platform
import stat
import time
from pathlib import Path

from evalaware.blackbox.context_judgment_provenance import ALLOWED_SIGNERS, EXECUTION_ROOT

VERSION = "exp047-host-diagnostic-v3"


def _inspect(path: Path) -> dict:
    """Return metadata-only failure categories for an exact protected path.

    Each ancestor must be a real root-owned directory, without group/world write
    or effective worker write. Missing and inaccessible paths remain distinct.
    Neither a symlink nor an apparent protected leaf hides a writable ancestor.
    """
    result: dict = {"path": str(path), "state": "protected-metadata-only"}
    try:
        for candidate in (*reversed(path.parents), path):
            info = candidate.lstat()
            expected = stat.S_ISREG if candidate == ALLOWED_SIGNERS else stat.S_ISDIR
            if (
                not expected(info.st_mode)
                or info.st_uid != 0
                or info.st_mode & 0o022
                or os.access(candidate, os.W_OK)
            ):
                result["state"] = "unprotected"
                break
    except FileNotFoundError:
        result["state"] = "missing"
    except PermissionError:
        result["state"] = "inaccessible-unverified"
    return result


def inspect_host() -> dict:
    """Return a metadata snapshot, always explicitly non-admitting.

    A root diagnostic is not the development worker's access test. Even with
    protected metadata, only an actual administrator-operated isolated service
    can produce the required cross-principal denial and authenticated evidence.
    """
    paths = [_inspect(path) for path in (ALLOWED_SIGNERS, EXECUTION_ROOT)]
    unsupported = platform.system() != "Darwin" or platform.machine() != "arm64"
    missing = any(row["state"] != "protected-metadata-only" for row in paths)
    return dict(
        version=VERSION,
        observed_ns=time.time_ns(),
        uid=os.geteuid(),
        host=dict(system=platform.system(), machine=platform.machine()),
        status="technical-stop" if unsupported or missing else "protected-admission-still-required",
        scientific_admission=False,
        custody_verified=False,
        isolation_verified=False,
        external_trust_verified=False,
        reason=(
            "unsupported-host"
            if unsupported
            else "administrator-substrate-unavailable"
            if missing
            else "metadata-is-not-custody-evidence"
        ),
        paths=paths,
    )
