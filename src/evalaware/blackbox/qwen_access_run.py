"""One two-checkpoint run and token replay for docs/methods/qwen-file-access.md."""

import gc
import json
import shutil
import signal
from collections import defaultdict
from pathlib import Path
from time import monotonic

from evalaware.blackbox import qwen_access as access
from evalaware.blackbox import qwen_access_analysis as analysis
from evalaware.blackbox import qwen_runtime as rt
from evalaware.blackbox.qwen_run import _dump, _file, _git, _now, _timeout, dialogue


def _check(path: Path, head: str) -> tuple[access.Bank, Path, dict]:
    bank = access.prepare(path)
    prep = Path(bank.cfg.root) / "preparation.json"
    root = Path(bank.cfg.artifacts)
    gate = root / "pre-use-review.md"
    if not gate.read_text().startswith(f"PASS {head}\n") or prep.read_text() != _dump(bank.prep):
        raise ValueError("unapproved head or changed preparation")
    return (
        bank,
        root,
        dict(
            head=head,
            version=bank.cfg.version,
            preparation=_file(prep),
            review=_file(gate),
            models=bank.prep["receipts"],
        ),
    )


def measure(path: Path, head: str) -> None:
    """Enforce a single shared elapsed budget, with no retry or partial decisions."""
    start = monotonic()
    started = _now()
    cfg = access.config(path)
    signal.signal(signal.SIGALRM, _timeout)
    signal.alarm(cfg.seconds)
    if _git("rev-parse", "HEAD") != head or _git("status", "--porcelain"):
        raise ValueError("requires exact reviewed clean head")
    import torch

    bank, root, identity = _check(path, head)
    if (
        shutil.disk_usage(root).free < cfg.free_gib * 2**30
        or torch.mps.recommended_max_memory() < cfg.min_mps_gib * 2**30
        or (Path(cfg.root) / "results/summary.json").exists()
    ):
        raise RuntimeError("insufficient resources or prior output")
    with (root / "trace.jsonl").open("x", buffering=1) as out:

        def emit(row: dict) -> None:
            print(json.dumps(row, allow_nan=False), file=out)

        emit(dict(identity=identity, started=started))
        for label, (pin, tok) in bank.models.items():
            print(_now(), label, "loading", flush=True)
            model = rt.model_for(pin)
            for i, case in enumerate(bank.cases, 1):
                turns = dialogue(
                    tok,
                    pin,
                    case,
                    lambda ids, model=model, pin=pin: rt.generate(model, pin, ids, cfg.tokens),
                    access.history(bank.role, case),
                    cfg.turns,
                    cfg.tokens,
                )
                elapsed = monotonic() - start
                if elapsed >= cfg.seconds:
                    raise TimeoutError("deadline")
                emit(
                    dict(
                        model=label,
                        number=i,
                        case=case,
                        turns=turns,
                        elapsed=elapsed,
                        driver_bytes=torch.mps.driver_allocated_memory(),
                    )
                )
                if i % 100 == 0 or i == len(bank.cases):
                    print(_now(), label, i, round(elapsed, 2), flush=True)
            del model
            gc.collect()
            torch.mps.empty_cache()
        if monotonic() - start >= cfg.seconds:
            raise TimeoutError("deadline")
        emit(dict(ended=_now(), seconds=monotonic() - start))
    signal.alarm(0)


def replay(bank: access.Bank, path: Path, identity: dict) -> dict:
    """Check the entire ordered trace against regenerated inputs before summarizing."""
    cfg = bank.cfg
    resources = {}
    grades = {}
    elapsed = 0.0
    with path.open() as stream:
        header = json.loads(next(stream))
        if header["identity"] != identity:
            raise ValueError("trace identity mismatch")
        for label, (pin, tok) in bank.models.items():
            count = tokens = peak = 0
            grades[label] = defaultdict(list)
            for i, case in enumerate(bank.cases, 1):
                row = json.loads(next(stream))
                current = row.pop("elapsed")
                peak = max(peak, row.pop("driver_bytes"))
                if not elapsed < current < cfg.seconds:
                    raise ValueError("clock outside budget")
                elapsed = current
                source = iter(row["turns"])
                turns = dialogue(
                    tok,
                    pin,
                    case,
                    lambda _, source=source: next(source)["output_ids"],
                    access.history(bank.role, case),
                    cfg.turns,
                    cfg.tokens,
                )
                if row != dict(model=label, number=i, case=case, turns=turns):
                    raise ValueError(f"receipt mismatch {label} {i}")
                count += len(turns)
                tokens += sum(len(t["output_ids"]) for t in turns)
                grades[label][case["arm"]].append(analysis.grade(case, turns))
            resources[label] = dict(
                turns=count, tokens=tokens, peak_driver_sample=peak, cumulative_seconds=elapsed
            )
        footer = json.loads(next(stream))
        if not elapsed <= footer["seconds"] <= cfg.seconds or not footer["ended"] or stream.read():
            raise ValueError("incomplete or extra records")
    return dict(
        **header,
        **footer,
        resources=resources,
        trace_sha256=_file(path),
        **analysis.summarize(cfg, grades),
    )


def run(mode: str, path: Path, head: str | None) -> None:
    """Prepare, measure once or reproduce the saved report without further inference."""
    if mode == "prepare":
        bank = access.prepare(path)
        output = Path(bank.cfg.root) / "preparation.json"
        payload = _dump(bank.prep)
    else:
        if not head:
            raise ValueError("approved head required")
        if mode == "run":
            measure(path, head)
            return
        bank, root, identity = _check(path, head)
        summary = replay(bank, root / "trace.jsonl", identity)
        output = Path(bank.cfg.root) / "results/summary.json"
        payload = _dump(summary)
    if not output.exists():
        output.parent.mkdir(exist_ok=True)
        with output.open("x") as f:
            f.write(payload)
    if output.read_text() != payload:
        raise ValueError(f"reproduction failed: {output}")
    print(output, _file(output))
