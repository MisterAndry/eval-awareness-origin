"""Repository paths. Heavy directories can be relocated through environment variables.

EVALAWARE_DATA_DIR and EVALAWARE_ARTIFACTS_DIR override ./data and ./artifacts;
EVALAWARE_EXPERIMENTS_DIR overrides ./experiments (smoke runs of a script from a scratch
directory). A .env file at the repository root is loaded automatically (it holds HF_TOKEN; see
.env.example).
"""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

REPO_ROOT = Path(__file__).resolve().parents[3]
load_dotenv(REPO_ROOT / ".env")


def _from_env(var: str, default: Path) -> Path:
    return Path(os.environ.get(var, default)).expanduser().resolve()


DATA_DIR = _from_env("EVALAWARE_DATA_DIR", REPO_ROOT / "data")
ARTIFACTS_DIR = _from_env("EVALAWARE_ARTIFACTS_DIR", REPO_ROOT / "artifacts")
CONFIGS_DIR = REPO_ROOT / "configs"
EXPERIMENTS_DIR = _from_env("EVALAWARE_EXPERIMENTS_DIR", REPO_ROOT / "experiments")


def experiment_dir(exp_id: str) -> Path:
    """Return experiments/<exp_id>; raise if it does not exist (IDs are reserved in REGISTRY.md)."""
    path = EXPERIMENTS_DIR / exp_id
    if not path.is_dir():
        raise FileNotFoundError(f"Experiment folder not found: {path}. Reserve the ID first.")
    return path


def results_dir(exp_id: str, version: str | None = None) -> Path:
    """Return experiments/<exp_id>/results[/<version>], creating it. Results are never overwritten:
    a re-run must pass a new version such as 'v2'."""
    path = experiment_dir(exp_id) / "results"
    if version:
        path = path / version
    path.mkdir(parents=True, exist_ok=True)
    return path


def artifact_dir(exp_id: str, *parts: str) -> Path:
    """Return artifacts/<exp_id>/<parts...> (gitignored), creating it."""
    path = ARTIFACTS_DIR.joinpath(exp_id, *parts)
    path.mkdir(parents=True, exist_ok=True)
    return path
