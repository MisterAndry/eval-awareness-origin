"""External release trust and exact local loader inputs for the EXP-047 measured caller."""

from __future__ import annotations

import hashlib
import importlib.metadata
import importlib.util
import json
import os
import stat
import subprocess
import sys
import sysconfig
import tempfile
from collections import Counter
from collections.abc import Callable
from pathlib import Path
from typing import BinaryIO

# This path is deliberately outside the checkout and cannot come from a release,
# configuration file, or the environment. Provisioning is an operator action.
ALLOWED_SIGNERS = Path("/private/etc/evalaware/exp047.allowed_signers")
EXECUTION_ROOT = Path("/private/etc/evalaware/exp047-runtime")
NAMESPACE = "evalaware-exp047-v1"


def verify_signature(payload: bytes, signature: bytes, principal: str) -> None:
    """Require an SSH signature from the named externally provisioned principal."""
    anchor = ALLOWED_SIGNERS
    for path in (anchor, *anchor.parents):
        info = path.lstat()
        kind = stat.S_ISREG if path == anchor else stat.S_ISDIR
        if (
            not kind(info.st_mode)
            or info.st_uid != 0
            or info.st_mode & 0o022
            or os.access(path, os.W_OK)
        ):
            raise ValueError("release trust anchor is not administrator-controlled")
    _verify_ssh(anchor, payload, signature, principal)


def _verify_ssh(anchor: Path, payload: bytes, signature: bytes, principal: str) -> None:
    with tempfile.TemporaryFile() as stream:
        stream.write(signature)
        stream.flush()
        stream.seek(0)
        fd = stream.fileno()
        subprocess.run(
            [
                "/usr/bin/ssh-keygen",
                "-Y",
                "verify",
                "-f",
                str(anchor),
                "-I",
                principal,
                "-n",
                NAMESPACE,
                "-s",
                f"/dev/fd/{fd}",
            ],
            input=payload,
            pass_fds=(fd,),
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=True,
            timeout=10,
        )


def stamp(info: os.stat_result) -> tuple[int, int, int, int, int]:
    """Return a filesystem object's identity and mutation counters."""
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns


def hash_stream(stream: BinaryIO, guard: Callable[[], None]) -> str:
    """Hash from byte zero on the supplied descriptor, with bounded read chunks."""
    stream.seek(0)
    digest = hashlib.sha256()
    for block in iter(lambda: stream.read(1024 * 1024), b""):
        guard()
        digest.update(block)
    return digest.hexdigest()


def open_regular(path: Path) -> BinaryIO:
    """Open an exact regular-file object and reject a symlink at the leaf."""
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise ValueError("regular pinned input required")
        return os.fdopen(fd, "rb")
    except BaseException:
        os.close(fd)
        raise


class Snapshot:
    """A local flat loader directory with exact signed names and historical hashes."""

    def __init__(self, path: Path, files: dict[str, str], guard: Callable[[], None]) -> None:
        if not path.is_absolute() or path.resolve(strict=True) != path or not path.is_dir():
            raise ValueError("canonical local snapshot directory required")
        self.path = path
        self.directory_stamp = stamp(path.stat())
        if {p.name for p in path.iterdir()} != set(files):
            raise ValueError("loader directory includes missing or unpinned files")
        self.files: dict[str, tuple[Path, tuple[int, int, int, int, int]]] = {}
        self.ancestors: dict[Path, tuple[int, int, int]] = {}
        for name, digest in files.items():
            target = (path / name).resolve(strict=True)
            for parent in (*target.parents, *path.parents):
                info = parent.stat()
                self.ancestors.setdefault(parent, (info.st_dev, info.st_ino, info.st_ctime_ns))
            with open_regular(target) as stream:
                identity = stamp(os.fstat(stream.fileno()))
                if (
                    hash_stream(stream, guard) != digest
                    or stamp(os.fstat(stream.fileno())) != identity
                ):
                    raise ValueError("snapshot file differs from historical identity")
            self.files[name] = target, identity
        self.check()

    def check(self) -> None:
        """Reject file replacement, in-place changes and resolution drift."""
        if (
            self.path.resolve(strict=True) != self.path
            or stamp(self.path.stat()) != self.directory_stamp
        ):
            raise ValueError("loader directory changed")
        for path, identity in self.ancestors.items():
            info = path.stat()
            if (info.st_dev, info.st_ino, info.st_ctime_ns) != identity:
                raise ValueError("loader path ancestry changed")
        for name, (target, identity) in self.files.items():
            if (self.path / name).resolve(strict=True) != target or stamp(
                target.stat()
            ) != identity:
                raise ValueError("pinned loader input changed")


class PinnedBank:
    """Hold one verified descriptor across every measured read of the bank."""

    def __init__(self, stream: BinaryIO, size: int, digest: str, guard: Callable[[], None]) -> None:
        self.stream = stream
        self.identity = stamp(os.fstat(stream.fileno()))
        if self.identity[2] != size or hash_stream(stream, guard) != digest:
            raise ValueError("bank digest or size differs from signed admission")
        self.check()

    def check(self) -> None:
        """Refuse any in-place mutation of the admitted file object."""
        if stamp(os.fstat(self.stream.fileno())) != self.identity:
            raise ValueError("admitted bank object changed")

    def rewind(self) -> BinaryIO:
        """Return the original verified descriptor at offset zero."""
        self.check()
        self.stream.seek(0)
        return self.stream


def validate_inventory(identity: dict, files: list[dict[str, str]]) -> None:
    """Check exact file names and hashes against the previously reviewed inventory."""
    actual = Counter((name, digest) for group in files for name, digest in group.items())
    historical = Counter((Path(path).name, digest) for path, digest in identity["files"].items())
    if actual != historical:
        raise ValueError("actual loader inventory differs from the historical receipt")
    for package, version in identity["versions"].items():
        if importlib.metadata.version(package) != version:
            raise ValueError("runtime differs from the historical receipt")


def _protected(path: Path) -> os.stat_result:
    info = path.lstat()
    if (
        not (stat.S_ISREG(info.st_mode) or stat.S_ISDIR(info.st_mode))
        or info.st_uid != 0
        or info.st_mode & 0o022
        or os.access(path, os.W_OK)
    ):
        raise ValueError("working execution tree is writable or not administrator-protected")
    return info


def check_execution_root(root: Path) -> Path:
    """Require actual measured imports to come from the protected isolated launcher."""
    python = Path(sys.executable).resolve(strict=True)
    stdlib = Path(sysconfig.get_path("stdlib")).resolve(strict=True)
    site = EXECUTION_ROOT / "site-packages"
    expected = [stdlib, stdlib / "lib-dynload", root / "src", site]
    if (
        root != EXECUTION_ROOT / "checkout"
        or not python.is_relative_to(EXECUTION_ROOT)
        or not (sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode)
        or sys.path != [str(path) for path in expected]
        or any(
            path.resolve(strict=True) != path or not path.is_relative_to(EXECUTION_ROOT)
            for path in expected
        )
    ):
        raise ValueError("protected isolated EXP-047 launcher and runtime required")
    for path in (python, root, *python.parents, *root.parents):
        _protected(path)
    return site


def verify_working_tree(root: Path, tree: bytes, roots: tuple[str, ...]) -> None:
    """Compare real bytes to reviewed Git blobs independent of index hints and filters."""
    expected = {}
    for entry in tree.split(b"\0"):
        if not entry:
            continue
        info, raw_path = entry.split(b"\t", 1)
        mode, kind, git_digest = info.split(b" ")
        path = root / os.fsdecode(raw_path)
        if kind != b"blob" or mode not in {b"100644", b"100755"}:
            raise ValueError("non-regular reviewed execution entry")
        expected[path] = git_digest
    actual = set()
    for name in roots:
        path = root / name
        for candidate in (path, *path.rglob("*")):
            if candidate.is_dir() and not candidate.is_symlink():
                continue
            actual.add(candidate)
    if not expected or actual != set(expected):
        raise ValueError("working execution inventory differs from reviewed tree")
    for path, expected_hash in expected.items():
        with open_regular(path) as stream:
            identity = stamp(os.fstat(stream.fileno()))
            digest = hashlib.sha1(f"blob {identity[2]}\0".encode(), usedforsecurity=False)
            for block in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(block)
            if (
                digest.hexdigest().encode() != expected_hash
                or stamp(os.fstat(stream.fileno())) != identity
            ):
                raise ValueError("working execution bytes differ from reviewed tree")


def check_module_origins(site: Path, modules: dict[str, str], versions: dict[str, str]) -> None:
    """Compare effective module origins to the authenticated installed distributions."""
    if set(modules) != set(versions):
        raise ValueError("missing authenticated package module origins")
    for package, origin in modules.items():
        dist = importlib.metadata.distribution(package)
        expected = site / origin
        spec = importlib.util.find_spec(package)
        if (
            not expected.resolve(strict=True).is_relative_to(site)
            or dist.version != versions[package]
            or dist.locate_file(f"{package}/__init__.py").resolve() != expected
            or spec is None
            or spec.origin is None
            or Path(spec.origin).resolve() != expected
            or list(spec.submodule_search_locations or ()) != [str(expected.parent)]
        ):
            raise ValueError(f"effective module origin differs for {package}")


def verify_runtime(site: Path, runtime: dict, versions: dict[str, str]) -> None:
    """Authenticate the isolated Python binary and protected package bytes before release."""
    if set(runtime) != {"python_sha256", "stdlib_sha256", "site_sha256", "modules"}:
        raise ValueError("missing authenticated Python/runtime inventory")
    python = Path(sys.executable).resolve(strict=True)
    with open_regular(python) as stream:
        if hash_stream(stream, lambda: None) != runtime["python_sha256"]:
            raise ValueError("actual Python executable differs")
    stdlib = Path(sysconfig.get_path("stdlib")).resolve(strict=True)
    for root, expected in [(site, runtime["site_sha256"]), (stdlib, runtime["stdlib_sha256"])]:
        if not root.is_relative_to(EXECUTION_ROOT):
            raise ValueError("unprotected installed runtime root")
        _protected(root)
        inventory = {}
        for path in root.rglob("*"):
            if stat.S_ISREG(_protected(path).st_mode):
                with open_regular(path) as stream:
                    inventory[path.relative_to(root).as_posix()] = hash_stream(stream, lambda: None)
        canonical = json.dumps(inventory, sort_keys=True, separators=(",", ":")).encode()
        if hashlib.sha256(canonical).hexdigest() != expected:
            raise ValueError("actual installed runtime files differ")
    check_module_origins(site, runtime["modules"], versions)
