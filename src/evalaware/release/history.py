"""Deterministic main-only export and audit. See docs/methods/public-release.md."""

from __future__ import annotations

import gzip
import hashlib
import lzma
import re
import subprocess as sp
import zlib
from dataclasses import dataclass
from pathlib import Path

import yaml


@dataclass(frozen=True)
class Settings:
    """Paths in the release checkout and public owner identity."""

    author: str
    email: str
    baseline: str
    registry: str
    index: str
    mapping: str
    figure: str
    primary: str
    companion: str
    evidence: dict[str, list[int]]

    @classmethod
    def read(cls, path: Path) -> Settings:
        """Read the release configuration per the public release procedure."""
        cfg = cls(**yaml.safe_load(path.read_text()))
        if not re.fullmatch(
            r"[0-9]+\+" + re.escape(cfg.author) + r"@users\.noreply\.github\.com", cfg.email
        ):
            raise ValueError("Expected the owner's assigned GitHub noreply identity")
        return cfg

    @property
    def identity(self) -> bytes:
        """Return the public Git identity per the public release procedure."""
        return f"{self.author} <{self.email}>".encode()


def git(root: Path, *args: str) -> bytes:
    """Read Git output without replacement objects or optional writes."""
    return sp.check_output(["git", "--no-replace-objects", "--no-optional-locks", *args], cwd=root)


_HOME = re.compile(rb"/User" rb"s/[^/\s\\`\"]+")
_ENCODED = re.compile(rb"-User" rb"s-[^/\s`]+")
_SESSION = re.compile(rb"(?<![\da-f])[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}(?![0-9a-f])")
_KEY = re.compile(
    rb"(?<![\w-])(?:(?:sk-|hf_|gh[pousr]_|github_pat_|AKIA|ASIA)[\w-]{16,}|"
    rb"-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----)"
)
_EMAIL = re.compile(rb"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b")
_SAFE_DOMAINS = (
    b"example.invalid",
    b"example.org",
    b"host.example",
    b"second.example",
    b"realhost.lan",
)
_AGENT = {b"noreply@anthropic.com", b"noreply@openai.com"}
_PROJECT = re.compile(rb"@(?:72ec0fe3-user-files00-05|bd3c8f3a-user)\.txt$")
_PIN = re.compile(rb"(?m)^\s*repo:\s*\S+\s*(?:#.*)?$")
_ACCOUNT = re.compile(
    rb"(?i)\b(?:password|api[_-]?key|access_token|secret_access_key)\s*[:=]\s*[\"']?[A-Za-z0-9_+./-]{20,}"
)


def redact(data: bytes, path: str) -> bytes:
    """Pseudonymize operational metadata only, preserving dataset identifiers."""
    if b"\0" in data:
        return data
    home = b"/nonexistent/researcher" if path.startswith("configs/evals/") else b"~"
    data = _HOME.sub(home, data)
    data = _ENCODED.sub(b"project", data)
    data = data.replace(b"claude-" + b"501/", b"agent/")
    if path.startswith(("docs/log/", "experiments/EXP-047-")) or path in (
        "commit",
        "docs/STATUS.md",
    ):

        def token(m):
            return b"session-" + hashlib.sha256(m[0]).hexdigest()[:16].encode()

        data = _SESSION.sub(token, data)
    return data


def secrets(path: Path | None) -> dict[str, bytes]:
    """Read private comparison values locally. Never return them in diagnostics."""
    if path is None:
        return {}
    values = {}
    for line in path.read_bytes().splitlines():
        key, sep, value = line.strip().partition(b"=")
        value = value.strip().strip(b"\"'")
        if sep and not key.startswith(b"#") and len(value) >= 6:
            values[key.decode()] = value
    return values


def audit(data: bytes, path: str, cfg: Settings, private: dict[str, bytes]) -> None:
    """Reject suspect material, including compressed traces, without printing values."""

    def reject(reason):
        raise ValueError(f"{reason} in {hashlib.sha256(path.encode()).hexdigest()[:12]}")

    if re.search(
        r"(^|/)(\.env(?!\.example$)|id_rsa$|\.ssh/|\.aws/)|\.(pem|key|safetensors|pt|npz|parquet)$",
        path,
    ):
        reject("private file")
    if path.startswith(("artifacts/", "data/")) and path not in {
        "artifacts/README.md",
        "data/README.md",
        "data/samples/.gitkeep",
    }:
        reject("unreviewed data")
    if data.startswith(b"\x1f\x8b"):
        data = gzip.decompress(data)
    elif data.startswith(b"\xfd7zXZ"):
        data = lzma.decompress(data)
    if data.startswith(b"\x89PNG"):
        if any(k in data for k in (b"eXIf", b"iTXt", b"zTXt")) or data.count(b"tEXt") != data.count(
            b"tEXtSoftware\0"
        ):
            reject("unreviewed PNG metadata")
    else:
        try:
            data.decode()
        except UnicodeError:
            reject("unreviewed binary")
        if b"\0" in data:
            reject("binary content")
    if redact(data, path) != data or _HOME.search(path.encode()) or _ENCODED.search(path.encode()):
        reject("operational identifier")
    if _SESSION.search(data) and not re.fullmatch(
        r"experiments/EXP-01[012]-[^/]+/results/[^/]+/item_scores_primary\.csv", path
    ):
        reject("unreviewed session or dataset identifier")
    if _KEY.search(data) or any(
        b"INERT-" not in m[0] or path != "tests/test_role_bridge_v5.py"
        for m in _ACCOUNT.finditer(data)
    ):
        reject("credential pattern")
    for addr in _EMAIL.findall(data) if b"@" in data else ():
        if (
            addr == cfg.email.encode()
            or addr.split(b"@")[1] in _SAFE_DOMAINS
            or _PROJECT.search(addr)
        ):
            continue
        if path in ("commit", "src/evalaware/release/history.py") and addr in _AGENT:
            continue
        reject("unapproved email")
    for key, value in private.items():
        if value not in data:
            continue
        if (
            key == "HELDOUT_JUDGE_MODEL"
            and re.fullmatch(r"configs/compute/[^/]+\.yaml", path)
            and value not in _PIN.sub(b"", data)
        ):
            continue
        reject("private environment value")


def _store(out: Path, kind: bytes, body: bytes, write: bool) -> str:
    raw = kind + b" " + str(len(body)).encode() + b"\0" + body
    oid = hashlib.sha1(raw).hexdigest()
    if write:
        path = out / ".git" / "objects" / oid[:2] / oid[2:]
        path.parent.mkdir(exist_ok=True)
        if not path.exists():
            with path.open("xb") as f:
                f.write(zlib.compress(raw))
    return oid


def history(
    root: Path,
    cfg: Settings,
    private: dict[str, bytes],
    out: Path | None = None,
    verify=False,
    ref="main",
) -> dict[str, str]:
    """Build or independently recalculate the expected objects, dates and parent graph."""
    if git(root, "rev-parse", "--is-shallow-repository").strip() != b"false":
        raise ValueError("full clone required")
    write = out is not None and not verify
    if write:
        if out.resolve().is_relative_to(root.resolve()):
            raise ValueError("export outside the source")
        out.mkdir(mode=0o700)
        git(out, "init", "--quiet", "--initial-branch=main", "--object-format=sha1")
    source = git(root, "rev-list", "--reverse", "--topo-order", ref).decode().splitlines()
    owner = git(root, "show", "-s", "--format=%an <%ae>", source[0]).strip()
    if out is None and owner != cfg.identity:
        raise ValueError("private author in candidate")
    table = {}
    cache = {}
    names = set()
    with sp.Popen(
        ["git", "--no-replace-objects", "cat-file", "--batch"],
        cwd=root,
        stdin=sp.PIPE,
        stdout=sp.PIPE,
    ) as proc:

        def read(oid, kind):
            proc.stdin.write(oid.encode() + b"\n")
            proc.stdin.flush()
            original, actual, size = proc.stdout.readline().split()
            if original.decode() != oid or actual != kind:
                raise ValueError("unexpected object")
            body = proc.stdout.read(int(size))
            if proc.stdout.read(1) != b"\n":
                raise ValueError("truncated object")
            return body

        def convert(oid, path, kind):
            key = (oid, path)
            if key in cache:
                return cache[key]
            body = read(oid, kind)
            if kind == b"tree":
                chunks = []
                while body:
                    entry, body = body.split(b"\0", 1)
                    mode, name = entry.split(b" ", 1)
                    if mode not in (b"40000", b"100644", b"100755"):
                        raise ValueError("unreviewed symlink or submodule")
                    child = path + name.decode()
                    if name not in names:
                        audit(name, "filename", cfg, private)
                        names.add(name)
                    isdir = mode == b"40000"
                    target = convert(
                        body[:20].hex(),
                        child + ("/" if isdir else ""),
                        b"tree" if isdir else b"blob",
                    )
                    chunks.append(entry + b"\0" + bytes.fromhex(target))
                    body = body[20:]
                new = b"".join(chunks)
            else:
                new = redact(body, path) if out else body
                try:
                    audit(new, path, cfg, private)
                except ValueError as exc:
                    raise ValueError(f"Blob {oid}: {exc}") from None
            cache[key] = _store(out, kind, new, write)
            return cache[key]

        for oid in source:
            header, sep, message = read(oid, b"commit").partition(b"\n\n")
            new = []
            for line in header.splitlines():
                key, value = line.split(b" ", 1)
                if key == b"tree":
                    value = convert(value.decode(), "", b"tree").encode()
                elif key == b"parent":
                    value = table[value.decode()].encode()
                elif key in (b"author", b"committer"):
                    identity, stamp, zone = value.rsplit(b" ", 2)
                    if identity not in (owner, cfg.identity):
                        raise ValueError(f"unreviewed identity in {oid}")
                    value = b" ".join((cfg.identity, stamp, zone))
                else:
                    raise ValueError(f"unreviewed commit header in {oid}")
                new.append(key + b" " + value)
            if out:
                message = redact(message, "commit")
            audit(message, "commit", cfg, private)
            table[oid] = _store(out, b"commit", b"\n".join(new) + sep + message, write)
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError("git cat-file failed")
    if len(set(table.values())) != len(source):
        raise ValueError("commit collision")
    head = table[source[-1]]
    if write:
        git(out, "config", "user.name", cfg.author)
        git(out, "config", "user.email", cfg.email)
        git(out, "update-ref", "refs/heads/main", head)
        git(out, "read-tree", "--reset", "-u", "HEAD")
    if out:
        if git(out, "for-each-ref", "--format=%(refname)").splitlines() != [b"refs/heads/main"]:
            raise ValueError("unexpected refs")
        git(out, "fsck", "--full", "--strict")
        if git(out, "rev-parse", "main").decode().strip() != head or git(
            out, "status", "--porcelain"
        ):
            raise ValueError("candidate mismatch or dirty checkout")
    return table
