"""Repository-consistency checks (AGENTS.md §5, §6, §9; ADR-0009).

They guard the bookkeeping that reviews kept having to fix by hand. An experiment README's
Status line must agree with its REGISTRY row. STATUS.md must stay a snapshot. A proposed ADR
must have an open owner item. No value from `.env` may sit in a file git would commit (except a
public weight-pin id in a compute config; see _allowed_pin_text).
"""

from __future__ import annotations

import csv
import hashlib
import re
import subprocess
from pathlib import Path

import pytest
import yaml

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


def _qwen_metric_line(row: dict[str, str]) -> str:
    """Render one linked row under the conventions in docs/methods/qwen-metrics.md."""
    key, unit, n = row["id"], row["unit"], row["n"]
    if n != "1":
        unit = unit[:-1] + "ies" if unit.endswith("y") else unit + "s"
    value = f"{row['k']}/{n} {unit}"
    if row["measure"] != "count":
        suffix = " pp" if row["measure"] == "pp" else ""
        value = f"{row['delta']}{suffix} (n={n} {unit})"
    if row["bounds"] != "panel":
        value += f" [{row['lower']},{row['upper']}]"
        if row["bounds"] == "exact95" or (row["bounds"] == "joint95" and row["k"]):
            value += "%"
    citation = (
        f'<a name="{key}"></a>[{key}](../../{row["audit_ref"]})'
        f" · [{row['source'][-3:]}](../../{row['source_ref']})"
    )
    return f"| {citation} | {row['finding']} | {value} | {row['limit']} |"


def test_qwen_metric_reference():
    """Check the linked view, coverage and reviewed snapshot without reading private traces."""
    index = ROOT / "docs/methods/qwen-metrics.tsv"
    page = index.with_suffix(".md").read_text().splitlines()
    manifest = yaml.safe_load((ROOT / "configs/evals/qwen-recorded-traces.yaml").read_text())
    with index.open() as stream:
        rows = list(csv.DictReader(stream, delimiter="\t", quoting=csv.QUOTE_NONE))
    assert len({r["id"] for r in rows}) == len(rows)
    assert {r["audit"] for r in rows} == {f"EXP-{i}" for i in manifest}
    reports = {}
    for row in rows:
        assert None not in row and all(v for k, v in row.items() if k not in {"k", "delta"})
        audit = int(row["audit"].removeprefix("EXP-"))
        pin = manifest[audit]
        assert re.fullmatch(rf"q{audit}-[a-z0-9]+", row["id"])
        assert row["source"] == f"EXP-{pin['source']}"
        assert (row["version"], row["ledger"]) == (pin["version"], Path(pin["trace"]).parent.name)
        assert int(row["seed"]) == pin["seed"]
        assert row["unit"] in {"task", "history", "path", "reply", "pair", "reader"}
        assert row["measure"] in {"count", "pp", "tasks"}
        assert row["bounds"] in {
            "panel",
            "ambiguity",
            "completion",
            "sensitivity",
            "joint95",
            "protected99",
            "paired95",
            "exact95",
        }
        n = int(row["n"])
        low, high = float(row["lower"]), float(row["upper"])
        assert n > 0 and low <= high
        if row["measure"] == "count":
            count = int(row["k"])
            assert not row["delta"] and 0 <= count <= n
            if row["bounds"] in {"exact95", "joint95"}:
                assert 0 <= low <= 100 * count / n <= high <= 100
            else:
                assert 0 <= low <= count <= high <= n
                assert low.is_integer() and high.is_integer()
                if row["bounds"] == "panel":
                    assert low == high
        else:
            assert not row["k"] and low <= float(row["delta"]) <= high
        for role in ("source", "audit"):
            path, fragment = row[f"{role}_ref"].split("#")
            assert path.startswith(f"experiments/{row[role]}-")
            if path not in reports:
                reports[path] = (ROOT / path).read_text()
            headings = re.findall(r"^##+ (.+)$", reports[path], re.MULTILINE)
            slugs = {re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in headings}
            assert fragment in slugs, row[f"{role}_ref"]
        expected = _qwen_metric_line(row)
        assert expected in page, expected
    assert sum(line.startswith('| <a name="q') for line in page) == len(rows)

    # Pin the transcription with its sources. Syntax alone cannot detect a
    # plausible value copied from the wrong arm or denominator.
    snapshot = hashlib.sha256(index.read_bytes())
    for path in sorted(reports):
        snapshot.update(reports[path].encode())
    reviewed = "6539a71c52df03e28d376aa2b9ce06cc2c6117f7dd72d68ffee7d44924587fae"
    assert snapshot.hexdigest() == reviewed
