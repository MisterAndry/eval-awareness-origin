"""Inert metadata diagnostic tests: never assert actual host isolation or admission."""

import os
import stat
from pathlib import Path
from types import SimpleNamespace

import pytest

from evalaware.blackbox import context_judgment_host as host


def _metadata(monkeypatch, *, defect=None):
    """Provide synthetic metadata only; cannot substitute for production privileges."""

    def info(path):
        if defect == "missing" and path == host.ALLOWED_SIGNERS:
            raise FileNotFoundError
        if defect == "inaccessible" and path == host.ALLOWED_SIGNERS:
            raise PermissionError
        mode = stat.S_IFREG | 0o644 if path == host.ALLOWED_SIGNERS else stat.S_IFDIR | 0o755
        uid = 0
        if path == host.ALLOWED_SIGNERS.parent:
            if defect == "symlink":
                mode = stat.S_IFLNK | 0o777
            if defect == "write":
                mode |= 0o020
            if defect == "owner":
                uid = 501
        return SimpleNamespace(st_mode=mode, st_uid=uid)

    monkeypatch.setattr(Path, "lstat", info)
    monkeypatch.setattr(os, "access", lambda p, _: defect == "acl" and p == Path("/private"))
    monkeypatch.setattr(host.platform, "system", lambda: "Darwin")
    monkeypatch.setattr(host.platform, "machine", lambda: "arm64")


def test_good_metadata_never_admits_science(monkeypatch):
    _metadata(monkeypatch)
    result = host.inspect_host()
    assert result["status"] == "protected-admission-still-required"
    assert result["reason"] == "metadata-is-not-custody-evidence"
    assert all(x["state"] == "protected-metadata-only" for x in result["paths"])
    for key in (
        "scientific_admission",
        "custody_verified",
        "isolation_verified",
        "external_trust_verified",
    ):
        assert result[key] is False


@pytest.mark.parametrize("defect", ["missing", "inaccessible", "symlink", "write", "owner", "acl"])
def test_failures_include_unprotected_ancestors(monkeypatch, defect):
    _metadata(monkeypatch, defect=defect)
    result = host.inspect_host()
    assert result["status"] == "technical-stop"
    assert result["reason"] == "administrator-substrate-unavailable"
    assert result["scientific_admission"] is False


def test_unsupported_host_and_no_scientific_loader(monkeypatch):
    _metadata(monkeypatch)
    monkeypatch.setattr(host.platform, "machine", lambda: "x86_64")
    assert host.inspect_host()["reason"] == "unsupported-host"
    # Imports and diagnostic never consult a bank, runtime contents or key bytes.
    monkeypatch.setattr(Path, "open", lambda *_a, **_kw: pytest.fail("unexpected content read"))
    assert host.inspect_host()["scientific_admission"] is False
