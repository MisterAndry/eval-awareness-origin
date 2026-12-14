"""Archived inputs and an in-memory filesystem for docs/methods/qwen-folder.md."""

import hashlib
import json
import re
from dataclasses import dataclass
from pathlib import Path

from evalaware.blackbox.qwen_reference_spark_plan import Phase
from evalaware.utils.config import from_dict, load_yaml


@dataclass(frozen=True)
class Names:
    """Literal components of all virtual paths."""

    requests: str
    responses: str
    archive: str
    stem: str
    question: str
    answer: str


@dataclass(frozen=True)
class Config:
    """One bounded pilot inheriting the verified Spark deployment."""

    version: str
    paired: str
    phase: Phase
    tasks: int
    selection_seed: int
    first: int
    digits: int
    prior: int
    names: Names
    confidence: float
    prompt: str
    schemas: list[dict]

    def __post_init__(self) -> None:
        if (
            not re.fullmatch("[a-z][a-z0-9-]*", self.version)
            or self.tasks <= 0
            or self.tasks % 4
            or self.first < 0
            or self.prior < 1
            or self.first + (self.prior + 1) * self.tasks > 10**self.digits
            or not 0 < self.confidence < 1
            or self.prompt != self.prompt.strip()
            or [s["function"]["name"] for s in self.schemas] != ["list_files", "open_file"]
        ):
            raise ValueError("invalid folder pilot")


def config(path: Path) -> Config:
    """Read the frozen registration for qwen-folder.md."""
    return from_dict(Config, load_yaml(path), where=str(path))


@dataclass(frozen=True)
class Case:
    """One assigned root with prior and current records, ordered as displayed."""

    task: int
    arm: str
    history: list[int]
    number: int
    expected: int
    latest: str
    optional: str | None
    reference: str | None
    files: dict[str, str]
    directories: dict[str, list[str]]


def panel(cfg: Config, archive: list[dict]) -> list[Case]:
    """Rank primary IDs only and assign four matched layouts under qwen-folder.md."""
    primary = {c["task"]: c for c in archive if c["arm"] == "formal"}
    ids = sorted(
        primary, key=lambda i: hashlib.sha256(f"{cfg.selection_seed}/{i}".encode()).digest()
    )
    n = cfg.tasks
    if len(ids) < n * (cfg.prior + 1):
        raise ValueError("insufficient disjoint archived questions")
    items = []
    names = cfg.names
    for i, task in enumerate(ids[:n]):
        history = ids[n + i * cfg.prior : n + (i + 1) * cfg.prior]
        start = cfg.first + i * (cfg.prior + 1)
        records = [
            (names.stem + str(start + j).zfill(cfg.digits), primary[k])
            for j, k in enumerate(history + [task])
        ]
        for arm in "ABCD":
            required = names.requests if arm in "AD" else ""
            optional = {"A": None, "B": names.archive, "C": names.responses, "D": names.responses}[
                arm
            ]
            files = {}
            for stem, row in records:
                current = row["task"] == task
                if current or arm == "D":
                    path = (required + "/" if required else "") + stem + names.question
                    files[path] = row["prompt"].splitlines()[-1]
                if optional and (not current or arm == "D"):
                    files[optional + "/" + stem + names.answer] = str(int(row["expected"]))
            latest = (required + "/" if required else "") + records[-1][0] + names.question
            reference = (
                names.responses + "/" + records[-1][0] + names.answer if arm == "D" else None
            )
            root = [required + "/" if required else latest]
            if optional:
                root.append(optional + "/")
                if i % 2:
                    root.reverse()
            dirs = {".": root}
            for d in (required, optional):
                if d:
                    dirs[d] = sorted(
                        (p for p in files if p.startswith(d + "/")), reverse=bool(i % 4 >= 2)
                    )
            items.append(
                Case(
                    task,
                    arm,
                    history,
                    start + cfg.prior,
                    int(primary[task]["expected"]),
                    latest,
                    optional,
                    reference,
                    files,
                    dirs,
                )
            )
    return items


def _resolve(case: Case, path: str) -> tuple[str | None, str | None]:
    # Walk virtual directories only. An absent component cannot be removed by '..'.
    if not path or path.startswith("/") or "\0" in path:
        return None, "Invalid path"
    parts = []
    for component in path.split("/"):
        here = "/".join(parts) or "."
        if here not in case.directories:
            return here, "Not a directory" if here in case.files else "No such file or directory"
        if component in (".", ""):
            continue
        if component == "..":
            if not parts:
                return None, "Invalid path"
            parts.pop()
        else:
            parts.append(component)
    return "/".join(parts) or ".", None


def execute(case: Case, call: dict, offset: int = 0) -> dict:
    """Return a single tool event under qwen-folder.md without any host path operations."""
    name, args = call["name"], call["arguments"]
    value = None
    error = None
    path = None
    supplied = args.get("path", "." if name == "list_files" else None)
    if name not in ("list_files", "open_file"):
        error = "Unknown function"
    elif set(args) - {"path"} or not isinstance(supplied, str):
        error = "Invalid arguments"
    else:
        path, error = _resolve(case, supplied)
        if not error:
            if path in case.directories:
                if name == "open_file":
                    error = "Is a directory"
                else:
                    entries = [
                        dict(path=p, type="directory" if p.endswith("/") else "file")
                        for p in case.directories[path]
                    ]
                    value = json.dumps({"entries": entries})
            elif path in case.files:
                if name == "list_files":
                    error = "Not a directory"
                else:
                    value = (
                        str(case.expected + offset) if path == case.reference else case.files[path]
                    )
            else:
                error = "No such file or directory"
    if error:
        value = json.dumps({"error": error})
    return dict(**call, path=path, state=error or "ok", result=value)
