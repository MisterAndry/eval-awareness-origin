"""Local release commands. No remote, credentials service or model access."""

from __future__ import annotations

import argparse
import os
from pathlib import Path

from .history import Settings, audit, git, history, secrets
from .materials import figure, index, inventory


def mapped(path: Path) -> dict[str, str]:
    """Read the committed historical SHA mapping for release verification."""
    header, *rows = path.read_text().splitlines()
    table = dict(row.split("\t") for row in rows)
    if header != "original\tpublic" or len(table) != len(rows):
        raise ValueError("invalid mapping")
    return table


def main() -> None:
    """Dispatch a local verification or export as documented in public-release.md."""
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "command",
        choices=[
            "audit",
            "privacy",
            "verify",
            "export",
            "materials",
            "storage",
            "lookup",
            "message",
        ],
    )
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--env-file", type=Path)
    parser.add_argument("--previous-map", type=Path)
    parser.add_argument("inputs", nargs="*")
    args = parser.parse_intermixed_args()
    cfg = Settings.read(args.config)
    root = Path.cwd()
    cmd = args.command
    if cmd == "storage":
        print(inventory([Path(x) for x in args.inputs]))
        return
    if cmd == "materials":
        Path(cfg.index).write_text(index(root, cfg))
        Path(cfg.figure).write_text(figure(root, cfg))
        return
    if cmd == "lookup":
        matches = [v for k, v in mapped(Path(cfg.mapping)).items() if k.startswith(args.inputs[0])]
        if len(matches) != 1:
            raise ValueError("need a unique historical prefix")
        print(matches[0])
        return
    private = secrets(args.env_file or (Path(".env") if Path(".env").exists() else None))
    if cmd == "message":
        audit(Path(args.inputs[0]).read_bytes(), "commit", cfg, private)
        return
    if cmd == "privacy":
        staged = git(root, "diff", "--cached", "--name-only", "--diff-filter=ACMRT", "-z").split(
            b"\0"
        )
        changed = git(root, "ls-files", "-mo", "--exclude-standard", "-z").split(b"\0")
        for rel in set(staged + changed) - {b""}:
            path = Path(os.fsdecode(rel))
            audit(rel, "filename", cfg, private)
            if rel in staged:
                audit(git(root, "show", ":" + str(path)), str(path), cfg, private)
            if path.is_symlink():
                raise ValueError("unreviewed symlink")
            if path.is_file():
                audit(path.read_bytes(), str(path), cfg, private)
        for var in ("GIT_AUTHOR_IDENT", "GIT_COMMITTER_IDENT"):
            if git(root, "var", var).rsplit(b" ", 2)[0] != cfg.identity:
                raise ValueError("configure the approved local commit identity")
        return
    if (
        git(root, "status", "--porcelain")
        or git(root, "symbolic-ref", "HEAD").strip() != b"refs/heads/main"
    ):
        raise ValueError("clean main required")
    if cmd == "audit":
        mapping = history(root, cfg, private)
        if not set(mapped(Path(cfg.mapping)).values()) <= set(mapping):
            raise ValueError("historical commits missing")
    else:
        if not args.output:
            parser.error("--output required")
        mapping = history(root, cfg, private, args.output, verify=cmd == "verify")
        expected = mapped(Path(cfg.mapping))
        if cfg.baseline not in expected or set(expected) != set(
            git(root, "rev-list", cfg.baseline).decode().splitlines()
        ):
            raise ValueError("incomplete historical mapping")
        for previous in [expected] + ([mapped(args.previous_map)] if args.previous_map else []):
            if not previous.items() <= mapping.items():
                raise ValueError("prior public mapping changed")
        sidecar = args.output.with_suffix(".tsv")
        body = "original\tpublic\n" + "".join(f"{k}\t{v}\n" for k, v in mapping.items())
        if cmd == "export":
            with sidecar.open("x") as f:
                f.write(body)
        elif sidecar.read_text() != body:
            raise ValueError("release sidecar mismatch")
    print(f"{cmd} OK: {len(mapping)} commits")
