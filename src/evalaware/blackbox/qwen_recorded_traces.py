"""Private path lookup and catalogue integrity under docs/methods/qwen-recorded-traces.md."""

import csv
import hashlib
import json
import re
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

from evalaware.utils.config import from_dict, load_yaml


@dataclass(frozen=True)
class Source:
    """Pinned files and structural census for one source ledger."""

    source: str
    version: str
    seed: int
    summary: str
    summary_sha256: str
    trace: str
    trace_sha256: str
    framed: bool
    tasks: int
    rows: int
    paths: int


@dataclass(frozen=True)
class Episode:
    """One logical path with any shared prefix included for contextual reading."""

    key: str
    task: int
    arm: str
    model: str
    offset: int | None
    turns: list[dict]
    row: dict

    def identity(self) -> list[str]:
        """Return the non-text columns of the recorded-traces path index."""
        return [
            self.key,
            str(self.task),
            self.arm,
            self.model,
            str(self.offset),
            str(len(self.turns)),
        ]


def _verified(root: Path, name: str, digest: str) -> bytes:
    path = root / name
    if path.is_symlink() or not path.resolve().is_relative_to(root.resolve()):
        raise ValueError("invalid source path")
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"digest mismatch for {name}")
    return data


def load(config: Path, study: int, root: Path) -> dict[str, Episode]:
    """Verify the earlier summary then index the sealed trace under qwen-recorded-traces.md."""
    source = from_dict(Source, load_yaml(config)[study])
    _verified(root, source.summary, source.summary_sha256)
    data = _verified(root, source.trace, source.trace_sha256)
    records = [(line, json.loads(raw)) for line, raw in enumerate(data.splitlines(), 1)]
    if source.framed:
        if "identity" not in records[0][1] or "ended" not in records[-1][1]:
            raise ValueError("invalid frame")
        records = records[1:-1]
    result = {}
    for line, row in records:
        case = row["case"] if isinstance(row.get("case"), dict) else row.get("fork", row)
        for path in row.get("paths", [row]):
            key = f"{source.source}.{line}"
            if "paths" in row:
                key += f"/{path['offset']}"
            turns = row.get("prefix", []) + path["turns"]
            if not turns or key in result:
                raise ValueError(f"empty or duplicate path {key}")
            result[key] = Episode(
                key,
                case["task"],
                case["arm"],
                row.get("model", "-"),
                path.get("offset", case.get("offset")),
                turns,
                row,
            )
    if (len(records), len(result), len({e.task for e in result.values()})) != (
        source.rows,
        source.paths,
        source.tasks,
    ):
        raise ValueError("wrong structural census")
    return result


def channels(turn: dict) -> dict[str, str]:
    """Return recorded-traces prompt and output fields without inferring missing boundaries."""
    if not turn.get("channel_ok", True):
        return {"P": turn["prompt"], "U": turn["generated"]}
    return {"P": turn["prompt"], "T": turn.get("reasoning_content", ""), "V": turn["raw"]}


def locate(episodes: dict[str, Episode], ref: str) -> str:
    """Resolve a recorded-traces reference to a private span using Unicode offsets."""
    key, number, channel, start, stop = ref.split(":")
    turn, first, end = int(number), int(start), int(stop)
    if key not in episodes or not 1 <= turn <= len(episodes[key].turns):
        raise ValueError(f"invalid path or turn {ref}")
    value = channels(episodes[key].turns[turn - 1]).get(channel, "")
    if not 0 <= first < end <= len(value) or not value[first:end].strip():
        raise ValueError(f"invalid channel or span {ref}")
    return value[first:end]


_PATH = "key task arm model offset turns review events".split()
_EVENT = "id tags evidence observation alternative".split()


def template(episodes: dict[str, Episode]) -> Iterator[str]:
    """Yield a recorded-traces coverage skeleton, without any generated text."""
    yield "\t".join(_PATH)
    for episode in episodes.values():
        yield "\t".join([*episode.identity(), "pending", "-"])


def _rows(file: Path, header: list[str]) -> Iterator[list[str]]:
    if file.stat().st_size >= 500000:
        raise ValueError(f"oversize catalogue {file.name}")
    with file.open(encoding="utf-8", newline="") as stream:
        rows = csv.reader(stream, delimiter="\t", quoting=csv.QUOTE_NONE)
        if next(rows, None) != header:
            raise ValueError(f"wrong header {file.name}")
        for row in rows:
            if len(row) != len(header) or not all(cell.strip() for cell in row):
                raise ValueError(f"invalid cells in {file.name} row {rows.line_num}")
            yield row


def validate(episodes: dict[str, Episode], folder: Path) -> int:
    """Check recorded-traces coverage, memberships and locator bounds. Return event count."""
    paths = {}
    for row in _rows(folder / "paths.tsv", _PATH):
        key = row[0]
        if key in paths or key not in episodes or row[:-2] != episodes[key].identity():
            raise ValueError(f"duplicate or changed path {key}")
        if row[-2] not in {"context", "group", "screen"}:
            raise ValueError(f"missing review mode {key}")
        paths[key] = set() if row[-1] == "-" else set(row[-1].split(","))
    if episodes.keys() != paths.keys():
        raise ValueError("missing paths")
    events = set()
    for file in [folder / "events.tsv", *sorted(folder.glob("events-*.tsv"))]:
        for name, _, refs, _, _ in _rows(file, _EVENT):
            if not re.fullmatch("[A-Za-z0-9_-]+", name) or name in events or name == "-":
                raise ValueError(f"invalid or duplicate event {name}")
            for ref in refs.split(","):
                locate(episodes, ref)
                if name not in paths[ref.split(":")[0]]:
                    raise ValueError(f"event {name} missing from path for {ref}")
            events.add(name)
    if events != set().union(*paths.values()):
        raise ValueError("unknown event reference")
    return len(events)
