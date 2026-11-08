"""EXP-047 measured or model-free dry path, with separate release admission."""

import argparse
import os
import stat
import sys
from pathlib import Path

# The bootstrap runs before any repository or third-party import. The
# administrator installs the reviewed checkout and isolated runtime here.
_RUNTIME = Path("/private/etc/evalaware/exp047-runtime")


def _protected(path: Path) -> None:
    info = path.lstat()
    if (
        not (stat.S_ISDIR(info.st_mode) or stat.S_ISREG(info.st_mode))
        or info.st_uid != 0
        or info.st_mode & 0o022
        or os.access(path, os.W_OK)
    ):
        raise ValueError("EXP-047 requires an administrator-protected execution tree")


def _bootstrap() -> None:
    script = Path(__file__).resolve()
    python = Path(sys.executable).resolve()
    if (
        script != _RUNTIME / "checkout/scripts/run_context_judgment.py"
        or not python.is_relative_to(_RUNTIME)
        or not (sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode)
    ):
        raise ValueError("EXP-047 measured mode requires the protected -I -S -B launcher")
    for path in (script, python, *script.parents, *python.parents):
        _protected(path)
    source = _RUNTIME / "checkout/src"
    site = _RUNTIME / "site-packages"
    # With -S, no .pth, sitecustomize or user-site code is executed. Inspect
    # the actual import roots before the first third-party import.
    roots = [source, site]
    for entry in sys.path:
        path = Path(entry)
        if not entry or not path.is_absolute() or not path.resolve().is_relative_to(_RUNTIME):
            raise ValueError("unexpected interpreter import root")
        if path.exists():
            roots.append(path)
    for root in roots:
        _protected(root)
        for path in root.rglob("*"):
            _protected(path)
    sys.path.extend((str(source), str(site)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument("mode", choices=["dry", "smoke", "development", "final"])
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--scratch", type=Path)
    args = parser.parse_args()
    if args.mode == "dry":
        if args.scratch is None:
            parser.error("dry requires an exclusive scratch path outside the repository")

        from evalaware.blackbox.context_judgment_measured import run_dry

        run_dry(args.config, args.scratch)
    else:
        if args.scratch is not None:
            parser.error("measured attempts use the pinned attempt location")
        _bootstrap()

        from evalaware.blackbox.context_judgment_measured import run

        print(run(args.config, args.mode))
