"""One closeable Spark batch comparison and offline replay under qwen-spark-inference.md."""

import json
import re
import shutil
from pathlib import Path

from evalaware.blackbox import qwen_batch as batch
from evalaware.blackbox import qwen_batch_analysis as analysis
from evalaware.blackbox.qwen_run import _dump, _file, _git
from evalaware.compute import spark_batches as waves


def collect(b: batch.Panel, head: str, credentials: Path | None) -> tuple[dict, dict]:
    """Compare isolated first-turn process repeats and independently rendered continuations."""
    p = b.plan
    runs = {}
    receipts = {}
    for mode in b.original.modes:
        routes = batch.tracks(b)
        runs[mode] = routes
        receipts[mode] = {}
        for wave in range(b.bank.cfg.turns + 1):
            turn = max(0, wave - 1)
            groups = []
            for name, track in routes.items():
                second = name.endswith(("/repeat", "/replica", "/stagger"))
                if not turn and second != (wave == 1):
                    continue
                groups.extend(track.groups(b, turn))
            if not groups:
                break
            name = f"{p.version}-{mode}-{wave}"
            receipts[mode][name] = waves.process(b, mode, groups, head, name, credentials)
        if any(not ep.turns for track in routes.values() for ep in track.episodes):
            raise ValueError("incomplete run")
    return runs, receipts


def execute(path: Path, mode: str, head: str | None, credentials: Path | None) -> None:
    """Prepare, launch once on the reviewed checkout, or verify every saved receipt."""
    b = batch.panel(path)
    p = b.plan
    root = Path(p.root)
    local = Path(p.local)
    prep = root / "preparation.json"
    data = _dump(batch.prepare(b))
    if mode == "prepare" and not prep.exists():
        with prep.open("x") as f:
            f.write(data)
    if prep.read_text() != data:
        raise ValueError("preparation changed")
    print(prep, _file(prep), flush=True)
    if mode == "prepare":
        return
    if not head or not re.fullmatch("[a-f0-9]{40}", head) or mode not in ("run", "report"):
        raise ValueError("invalid mode or head")
    guard = local / (p.version + "-review.md")
    if not guard.read_text().startswith(f"PASS {head}\n"):
        raise ValueError("unapproved comparison")
    target = root / "results"
    trace = local / (p.version + "-pairs.json")
    write = mode == "run"
    if write and (
        credentials is None
        or _git("rev-parse", "HEAD") != head
        or _git("--no-optional-locks", "status", "--porcelain")
        or target.exists()
        or trace.exists()
        or shutil.disk_usage(local).free < b.bank.cfg.free_gib * 2**30
    ):
        raise ValueError("unapproved launch or prior output")
    runs, receipts = collect(b, head, credentials if write else None)
    aggregate, live = analysis.summarize(b, runs, receipts, trace, write)
    if write:
        target.mkdir()

    def save(name: str, value: dict) -> str:
        encoded = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n"
        dest = target / (name + ".json")
        if len(encoded) > 500000:
            raise ValueError("oversize report")
        if write:
            with dest.open("x") as f:
                f.write(encoded)
        if dest.read_text() != encoded:
            raise ValueError("changed replay")
        return _file(dest)

    files = {f"jobs-{m}": save("jobs-" + m, records) for m, records in receipts.items()}
    for prefix in [*b.original.modes, "between"]:
        files[prefix] = save(prefix, {k: v for k, v in live.items() if k.startswith(prefix + "/")})
    summary = dict(
        version=p.version,
        head=head,
        seed=b.original.seed,
        preparation=_file(prep),
        pairs=_file(trace),
        review=_file(guard),
        files=files,
        **aggregate,
    )
    print(save("summary", summary), summary["decisions"], flush=True)
