"""ADR-0012 R-B. Compare every old field exactly on the same machine and BLAS.

The archived JSON came from an Apple Silicon Mac. Replay its generator from
the reviewed code in a separate interpreter so other systems have a native
reference too. Never generate expected outputs from the code under test.
"""

from __future__ import annotations

import json
import os
import platform
import subprocess
import sys
from functools import cache
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

import numpy as np

SNAPSHOT = Path(__file__).parent / "snapshots" / "probe-fields-f3118c1.json"


# Both immutable commits represent f3118c1 in docs/paper/commit-map.tsv.
_ORIGINAL = "f3118c1964c2adddc476b1b4f29f9280f06aa653"
_PUBLIC = "e769b0f993dd27e24d473a83a47c464fac30b592"


def replay_snapshot() -> dict[str, Any]:
    """Run the historical synthetic inputs and probe code once per pytest process."""
    root = SNAPSHOT.parents[2]
    generator = SNAPSHOT.with_name("make_probe_fields_snapshot.py")
    with TemporaryDirectory() as scratch:
        repo = Path(scratch) / "reference"
        output = Path(scratch) / "snapshot.json"
        subprocess.run(
            ["git", "clone", "-q", "--no-local", "--no-checkout", str(root), str(repo)],
            check=True,
        )
        original = subprocess.run(["git", "cat-file", "-e", _ORIGINAL], cwd=repo)
        revision = _ORIGINAL if original.returncode == 0 else _PUBLIC
        subprocess.run(["git", "checkout", "-q", "--detach", revision], cwd=repo, check=True)
        path = os.pathsep.join([str(repo / "src"), str(repo)])
        subprocess.run(
            [sys.executable, str(generator), str(output)],
            cwd=repo,
            env={**os.environ, "PYTHONPATH": path},
            check=True,
        )
        result = json.loads(output.read_text())
        assert result["commit"] == revision
        return result


@cache
def load_snapshot() -> dict[str, Any]:
    """Use the original frozen outputs on their platform and a pinned replay elsewhere."""
    native = replay_snapshot()
    if sys.platform == "darwin" and platform.machine() == "arm64":
        frozen = json.loads(SNAPSHOT.read_text())
        assert frozen["commit"] == _ORIGINAL
        assert {**native, "commit": _ORIGINAL} == frozen
        return frozen
    return native


def plain(obj: Any) -> Any:
    """JSON-ready copy of nested results (arrays to lists, numpy scalars to Python), round-tripped
    through json so floats compare as the snapshot stored them."""

    def conv(o: Any) -> Any:
        if isinstance(o, dict):
            return {str(k): conv(v) for k, v in o.items()}
        if isinstance(o, list | tuple):
            return [conv(v) for v in o]
        if isinstance(o, np.ndarray):
            return [conv(v) for v in o.tolist()]
        if isinstance(o, np.floating):
            return float(o)
        if isinstance(o, np.integer):
            return int(o)
        return o

    return json.loads(json.dumps(conv(obj)))


def old_fields_differences(old: Any, new: Any, path: str = "") -> list[str]:
    """Paths at which new differs from old, looking only at fields old has (new fields are
    allowed next to them). Returns [] when every old field is unchanged."""
    if isinstance(old, dict):
        if not isinstance(new, dict):
            return [f"{path}: not a dict"]
        out = []
        for k, v in old.items():
            if k not in new:
                out.append(f"{path}/{k}: missing")
            else:
                out += old_fields_differences(v, new[k], f"{path}/{k}")
        return out
    if isinstance(old, list):
        if not isinstance(new, list) or len(new) != len(old):
            return [f"{path}: list differs in length"]
        out = []
        for i, (a, b) in enumerate(zip(old, new, strict=True)):
            out += old_fields_differences(a, b, f"{path}[{i}]")
        return out
    return [] if old == new else [f"{path}: {old!r} != {new!r}"]
