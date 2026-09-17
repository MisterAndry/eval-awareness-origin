"""Seeding. Every experiment passes an explicit seed and logs it."""

from __future__ import annotations

import random

import numpy as np


def set_seed(seed: int) -> None:
    """Seed Python, NumPy and (if installed) torch, including MPS/CUDA."""
    random.seed(seed)
    np.random.seed(seed)
    try:
        import torch

        torch.manual_seed(seed)
        if torch.cuda.is_available():
            torch.cuda.manual_seed_all(seed)
        if getattr(torch.backends, "mps", None) is not None and torch.backends.mps.is_available():
            torch.mps.manual_seed(seed)
    except ImportError:  # torch is optional for the pure-numpy parts of the package
        pass
