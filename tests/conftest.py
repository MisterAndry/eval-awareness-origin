from __future__ import annotations

import numpy as np
import pytest

# EXP-047's dedicated continuation tests are retained for historical reproduction.
# ADR-0095 ended these routes and their active regression obligations.
collect_ignore = [
    "test_exp047_assembly_recovery.py",
    "test_exp047_audit_continuation.py",
    "test_exp047_budgeted_author.py",
    "test_exp047_material_checkpoints.py",
    "test_exp047_sol_continuation.py",
    "test_exp047_storage_recovery.py",
    "test_exp047_terra_continuation.py",
]


@pytest.fixture
def separable():
    """Two Gaussian clusters in 16-d, well separated along one axis; returns (x, y, direction)."""
    rng = np.random.default_rng(0)
    n, d = 200, 16
    y = np.array([1] * n + [0] * n)
    x = rng.standard_normal((2 * n, d)).astype(np.float32)
    x[:n, 0] += 4.0
    direction = np.zeros(d, dtype=np.float32)
    direction[0] = 1.0
    return x, y, direction


@pytest.fixture
def noise():
    rng = np.random.default_rng(1)
    n, d = 150, 8
    y = np.array([1] * n + [0] * n)
    x = rng.standard_normal((2 * n, d)).astype(np.float32)
    return x, y
