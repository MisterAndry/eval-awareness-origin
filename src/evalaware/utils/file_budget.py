"""Exact append-only file-byte accounting with terminal inventory verification."""

from __future__ import annotations

from pathlib import Path


class ImmutableFileBudget:
    """Count closed immutable writes once, avoiding repeated full scans (ADR-0039).

    A full initial inventory includes preparation/review files. The sole writer records
    every successful closed output. verify() independently rescans before terminal
    serialization; the existing terminal protocol counts its own new files afterwards.
    """

    def __init__(self, roots: list[Path]) -> None:
        self.roots = [p.resolve() for p in roots]
        if any(
            a == b or a in b.parents or b in a.parents
            for i, a in enumerate(self.roots)
            for b in self.roots[i + 1 :]
        ):
            raise ValueError("distinct nonoverlapping output roots required")
        self.files = self._scan()
        self.total = sum(self.files.values())

    def _scan(self) -> dict[Path, int]:
        return {
            p.resolve(): p.stat().st_size
            for root in self.roots
            for p in root.rglob("*")
            if p.is_file()
        }

    def record(self, path: Path) -> None:
        """Account one new closed regular file; reject duplicate/out-of-root writes."""
        path = path.resolve()
        if path in self.files or not any(root in path.parents for root in self.roots):
            raise ValueError("new immutable file inside an admitted output root required")
        if not path.is_file():
            raise ValueError("closed regular output file required")
        size = path.stat().st_size
        self.files[path] = size
        self.total += size

    def verify(self) -> None:
        """Refuse changed/foreign/missing files before the authoritative terminal scan."""
        actual = self._scan()
        if actual != self.files or sum(actual.values()) != self.total:
            raise ValueError("output inventory differs from immutable-write byte ledger")
