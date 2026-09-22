"""Frozen outputs of the probe code at the reviewed commit f3118c1 (ADR-0012 R-B invariant 1: old
fields keep their old values). tests/snapshots/probe-fields-f3118c1.json was written by
tests/snapshots/make_probe_fields_snapshot.py with that commit's src/ and tests/ on the path, on
the synthetic inputs of the tests; old_fields_equal compares every field it holds with the
current output, exactly (same machine and BLAS; regenerate at f3118c1 on a different one)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np

SNAPSHOT = Path(__file__).parent / "snapshots" / "probe-fields-f3118c1.json"


def load_snapshot() -> dict[str, Any]:
    return json.loads(SNAPSHOT.read_text())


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
