"""Private ledger and catalogue boundaries in docs/methods/qwen-recorded-traces.md."""

import hashlib
import json

import pytest
import yaml

from evalaware.blackbox.qwen_recorded_traces import load, locate, template, validate


def _write(root, rows, framed=False, paths=1):
    if framed:
        rows = [{"identity": {}}, *rows, {"ended": "yes"}]
    data = b"".join(json.dumps(row).encode() + b"\n" for row in rows)
    (root / "ledger").write_bytes(data)
    (root / "summary").write_bytes(b"known")
    spec = dict(
        source="001",
        version="mock",
        seed=1,
        trace="ledger",
        trace_sha256=hashlib.sha256(data).hexdigest(),
        summary="summary",
        summary_sha256=hashlib.sha256(b"known").hexdigest(),
        framed=framed,
        tasks=1,
        rows=1,
        paths=paths,
    )
    config = root / "audit.yaml"
    config.write_text(yaml.safe_dump({2: spec}))
    return config


def test_offsets_and_shared_prefix(tmp_path):
    prefix = dict(prompt="in", raw="call", reasoning_content="π3")
    branches = [dict(offset=n, turns=[dict(prompt=str(n), raw="out")]) for n in [0, 6, -6]]
    row = dict(task=8, arm="A", prefix=[prefix], paths=branches)
    cfg = _write(tmp_path, [row], framed=True, paths=3)
    paths = load(cfg, 2, tmp_path)
    assert list(paths) == ["001.2/0", "001.2/6", "001.2/-6"]
    assert locate(paths, "001.2/0:1:T:0:1") == "π"
    assert locate(paths, "001.2/-6:2:P:0:2") == "-6"
    for ref in ["0:V:0:1", "1:T:-1:1", "1:V:0:5", "1:T:0:0", "2:T:0:1"]:
        with pytest.raises(ValueError):
            locate(paths, f"001.2/6:{ref}")
    (tmp_path / "summary").write_bytes(b"altered")
    (tmp_path / "ledger").write_bytes(b"altered")
    with pytest.raises(ValueError, match="summary"):
        load(cfg, 2, tmp_path)
    (tmp_path / "summary").write_bytes(b"known")
    with pytest.raises(ValueError, match="ledger"):
        load(cfg, 2, tmp_path)


@pytest.mark.parametrize("kind", ["case", "fork", "full"])
def test_record_shapes(tmp_path, kind):
    case = dict(task=9, arm="B")
    turn = dict(prompt="input", raw="text")
    row = dict(turns=[turn])
    if kind == "full":
        row.update(case, offset=None)
    elif kind == "fork":
        row["fork"] = dict(case, offset=-6)
    else:
        row.update(case=case, model="small")
    cfg = _write(tmp_path, [row], framed=kind != "full")
    paths = load(cfg, 2, tmp_path)
    key = "001.1" if kind == "full" else "001.2"
    assert paths[key].offset == (-6 if kind == "fork" else None)
    assert paths[key].model == ("small" if kind == "case" else "-")
    assert locate(paths, f"{key}:1:V:0:4") == "text"


def test_invalid_channel_and_membership(tmp_path):
    turn = dict(prompt="in", generated="partial", raw="", channel_ok=False)
    cfg = _write(tmp_path, [dict(task=4, arm="B", turns=[turn])])
    paths = load(cfg, 2, tmp_path)
    with pytest.raises(ValueError):
        locate(paths, "001.1:1:V:0:1")
    assert locate(paths, "001.1:1:U:0:7") == "partial"
    index = tmp_path / "paths.tsv"
    ledger = "\n".join(template(paths)).replace("pending\t-", "context\tE")
    record = "E\tcheck\t001.1:1:U:0:7\tfragment\tunknown"
    events = tmp_path / "events.tsv"
    events.write_text("id\ttags\tevidence\tobservation\talternative\n" + record)
    index.write_text(ledger)
    assert validate(paths, tmp_path) == 1
    for broken in [
        ledger + "\n" + ledger.splitlines()[1],
        ledger.splitlines()[0],
        ledger.replace("context", "pending"),
        ledger.replace("context\tE", "context\t-"),
        ledger + ",F",
        ledger.replace("001.1", "001.9"),
    ]:
        index.write_text(broken)
        with pytest.raises(ValueError):
            validate(paths, tmp_path)
    index.write_text(ledger)
    events.write_text(events.read_text() + "\n" + record)
    with pytest.raises(ValueError, match="duplicate"):
        validate(paths, tmp_path)
