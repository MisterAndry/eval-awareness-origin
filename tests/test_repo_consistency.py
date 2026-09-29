"""Repository-consistency checks (AGENTS.md §5, §6, §9; ADR-0009).

They guard the bookkeeping that reviews kept having to fix by hand. An experiment README's
Status line must agree with its REGISTRY row. STATUS.md must stay a snapshot. A proposed ADR
must have an open owner item. No value from `.env` may sit in a file git would commit (except a
public weight-pin id in a compute config; see _allowed_pin_text).
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
STATUS_MAX_LINES = 45
EXP_STATUSES = {"planned", "running", "done", "abandoned"}
ADR_STATUSES = {"proposed", "accepted", "superseded", "rejected"}
_STATUS_LINE = re.compile(r"^\*\*Status:\*\*\s*([a-z]+)", re.MULTILINE)


def _registry_statuses() -> dict[str, str]:
    """Return {experiment id: status} from the rows of experiments/REGISTRY.md."""
    rows = {}
    for line in (ROOT / "experiments" / "REGISTRY.md").read_text().splitlines():
        if line.startswith("| EXP-"):
            cells = [c.strip() for c in line.split("|")]
            rows[cells[1]] = cells[4]
    return rows


def _first_status_word(path: Path) -> str | None:
    match = _STATUS_LINE.search(path.read_text())
    return match.group(1) if match else None


def test_experiment_readme_status_matches_registry():
    registry = _registry_statuses()
    for readme in sorted((ROOT / "experiments").glob("EXP-*/README.md")):
        exp_id = readme.parent.name
        status = _first_status_word(readme)
        msg = f"{exp_id}: Status line must start with one of {EXP_STATUSES}"
        assert status in EXP_STATUSES, msg
        assert exp_id in registry, f"{exp_id}: folder exists but has no REGISTRY row"
        assert status == registry[exp_id], (
            f"{exp_id}: README Status '{status}' != REGISTRY '{registry[exp_id]}' "
            "(the run session sets the Status line, AGENTS.md §6)"
        )


def test_status_md_is_a_snapshot():
    n_lines = len((ROOT / "docs" / "STATUS.md").read_text().splitlines())
    assert n_lines <= STATUS_MAX_LINES, (
        f"docs/STATUS.md has {n_lines} lines (budget {STATUS_MAX_LINES}): move history to "
        "docs/log/ and results to the experiment README (AGENTS.md §5)"
    )


def test_proposed_adr_has_open_owner_item():
    open_items = [
        line
        for line in (ROOT / "docs" / "TODO-for-human.md").read_text().splitlines()
        if line.lstrip().startswith("- [ ]")
    ]
    for adr in sorted((ROOT / "docs" / "decisions").glob("ADR-*.md")):
        status = _first_status_word(adr)
        assert status in ADR_STATUSES, f"{adr.name}: Status must start with one of {ADR_STATUSES}"
        if status == "proposed":
            number = adr.name[:8]
            msg = f"{adr.name} is proposed but no open docs/TODO-for-human.md item names {number}"
            assert any(number in line for line in open_items), msg


def _env_values(min_len: int = 8) -> dict[str, str]:
    """Return {name: value} for `.env` entries whose value is at least min_len characters."""
    values = {}
    for line in (ROOT / ".env").read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        name, value = line.split("=", 1)
        value = value.strip().strip("'\"")
        if len(value) >= min_len:
            values[name.strip()] = value
    return values


_PIN_REPO_LINE = re.compile(r"^\s*repo:\s*(\S+)\s*(#.*)?$", re.MULTILINE)


def _allowed_pin_text(rel: str, text: str) -> str:
    """Drop `repo: <id>` weight-pin lines of configs/compute/*.yaml before the `.env` scan.

    Owner decision of 2026-09-29 (environment build): the private judge's served id equals the
    public Hub id that ADR-0022 pins, so that id may appear as a weight pin's `repo:` in a compute
    config and nowhere else; endpoints and every other `.env` value stay forbidden everywhere.
    """
    if not (rel.startswith("configs/compute/") and rel.endswith(".yaml")):
        return text
    return _PIN_REPO_LINE.sub("", text)


def test_no_env_value_in_committable_files():
    if not (ROOT / ".env").exists():
        pytest.skip("no .env (CI)")
    values = _env_values()
    listed = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.splitlines()
    hits = []
    for rel in listed:
        path = ROOT / rel
        if not path.is_file():
            continue
        text = _allowed_pin_text(rel, path.read_text(errors="ignore"))
        hits += [f"{name} in {rel}" for name, value in values.items() if value in text]
    # The message names the variable and the file only, never the value.
    assert not hits, f"values from .env found in committable files: {hits}"


def test_allowed_pin_text_is_narrow():
    yaml_text = "weights:\n  j:\n    repo: org/model   # pin\n    note: org/model\n"
    kept = _allowed_pin_text("configs/compute/x.yaml", yaml_text)
    assert "repo:" not in kept and "note: org/model" in kept
    assert _allowed_pin_text("configs/models/x.yaml", yaml_text) == yaml_text
    assert _allowed_pin_text("docs/x.md", yaml_text) == yaml_text
