"""Release checks use local synthetic material. No research artifacts required."""

import gzip
import json
import lzma
import os
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from evalaware.release.cli import mapped
from evalaware.release.history import Settings, audit, git, history, redact, secrets
from evalaware.release.materials import figure, index, inventory

ROOT = Path(__file__).resolve().parents[1]
CFG = Settings.read(ROOT / "configs/release/public.yaml")


def test_materials():
    assert (ROOT / CFG.index).read_text() == index(ROOT, CFG)
    rows = json.loads(index(ROOT, CFG))
    assert len(rows) >= 80
    for row in rows:
        for key in ("registration", "files", "results"):
            if row[key]:
                assert (ROOT / row[key].split("#")[0]).exists()
    svg = figure(ROOT, CFG)
    ET.fromstring(svg)
    assert "-7.36 [-9.11, -5.61]" in svg and "-1.17 [-6.21, +3.86]" in svg
    assert svg == (ROOT / CFG.figure).read_text()
    assert CFG.baseline in mapped(ROOT / CFG.mapping)


def test_private_patterns(tmp_path):
    secret = b"example-synthetic-value"
    env = tmp_path / "env"
    env.write_bytes(b"FOO=" + secret)
    values = secrets(env)
    fake_home = b"/User" + b"s/fixture"
    for item in (fake_home, b"test" + b"@unknown.example", b"sk-" + b"x" * 32, secret):
        for packed in (gzip.compress(item), lzma.compress(item), item):
            with pytest.raises(ValueError) as exc:
                audit(packed, "example", CFG, values)
            assert item.decode() not in str(exc.value)
    with pytest.raises(ValueError):
        audit(b"ok", "data/raw/file.txt", CFG, {})
    assert redact(fake_home + b"/test", "sample") == b"~/test"
    assert (
        redact(fake_home + b"/key", "configs/evals/fixture.yaml") == b"/nonexistent/researcher/key"
    )
    uid = b"0" * 8 + (b"-" + b"0" * 4) * 3 + b"-" + b"0" * 12
    assert redact(uid, "docs/log/example") != uid
    assert redact(uid, "docs/STATUS.md") == redact(uid, "docs/log/example")
    with pytest.raises(ValueError):
        audit(uid, "docs/other.md", CFG, {})
    audit(uid, "experiments/EXP-010-study/results/primary/item_scores_primary.csv", CFG, {})
    assert redact(uid, "experiments/EXP-010-example/result") == uid
    assert str(tmp_path.resolve()) in inventory([tmp_path])


def test_export_verify_and_refuse_overwrite(tmp_path):
    source = tmp_path / "source"
    source.mkdir()
    git(source, "init", "--initial-branch=main", "--quiet")
    git(source, "config", "user.name", "Fixture")
    git(source, "config", "user.email", "fixture@example.invalid")
    out = tmp_path / "public"
    for i in range(2):
        (source / "example").write_bytes(b"/User" + b"s/private/test" + str(i).encode())
        git(source, "add", "example")
        subprocess.run(
            ["git", "-c", "commit.gpgsign=false", "commit", "-qm", f"test: item {i}"],
            cwd=source,
            check=True,
            env={
                **os.environ,
                "GIT_AUTHOR_DATE": "2025-01-01T22:22:22+0300",
                "GIT_COMMITTER_DATE": "2025-01-03T01:00:10+0400",
            },
        )
    old = git(source, "rev-parse", "main")
    result = history(source, CFG, {}, out)
    assert len(result) == 2
    assert git(source, "rev-parse", "main") == old
    assert git(source, "log", "--format=%ai %ci") == git(out, "log", "--format=%ai %ci")
    assert (out / "example").read_bytes() == b"~/test1"
    assert history(source, CFG, {}, out, verify=True) == result
    assert len(history(out, CFG, {})) == 2
    with pytest.raises(FileExistsError):
        history(source, CFG, {}, out)
    (out / "example").write_text("changed")
    with pytest.raises(ValueError):
        history(source, CFG, {}, out, verify=True)
