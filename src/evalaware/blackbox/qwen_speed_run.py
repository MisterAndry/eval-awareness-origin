"""Guarded workload and offline verification for docs/methods/qwen-spark-inference.md."""

import json
import math
import re
import shutil
from collections import Counter, defaultdict
from dataclasses import asdict, replace
from pathlib import Path
from time import monotonic

from evalaware.blackbox import qwen_batch as batch
from evalaware.blackbox import qwen_speed as speed
from evalaware.blackbox import qwen_speed_analysis as analysis
from evalaware.blackbox.qwen_run import _dump, _file, _git
from evalaware.compute import spark
from evalaware.compute import spark_batches as waves
from evalaware.compute import spark_inference as gpu
from evalaware.compute.spark_round_admission import Boundary
from evalaware.compute.spark_setup import Paced, Window
from evalaware.compute.spark_speed_restart import (
    Finish,
    HighMemory,
    Restart,
    Resume,
    Tail,
    absent,
    high_only,
)
from evalaware.utils.config import from_dict, load_yaml


def clock(root: Path, result: dict, render: dict, wall: float, write: bool) -> dict:
    """Match local phase clocks to the verified ordered wave and its receipt."""
    path = root / "clock.json"
    schedules = result["schedules"]
    if write:
        spark.publish_record(
            path,
            dict(
                render=render,
                accept=[s.pop("accept_s") for s in schedules],
                wall=wall,
                receipt=_file(root / "receipt.json"),
            ),
        )
    saved = json.loads(path.read_text())
    receipt = result["receipt"]
    used = receipt["guard_s"] + receipt["wall_s"]
    if (
        saved["receipt"] != _file(root / "receipt.json")
        or render.keys() != saved["render"].keys()
        or any(
            not math.isfinite(x) or x <= 0 for x in [*saved["render"].values(), *saved["accept"]]
        )
        or not used + sum(saved["render"].values()) + sum(saved["accept"])
        <= saved["wall"]
        < float("inf")
    ):
        raise ValueError("invalid local clocks")
    for g, t in zip(schedules, saved["accept"], strict=True):
        g["accept_s"] = t
    return saved


def collect(
    cfg: speed.Speed,
    b: batch.Panel,
    last: dict,
    anon: int,
    head: str,
    credentials: Path | None,
    first_digest: str,
    resume: Resume,
    tail: Tail,
    finish: Finish,
    opening: str,
    recovery: dict,
) -> tuple[dict, dict, dict, dict]:
    """Reconstruct five sealed jobs before the remaining ordinary turns."""
    tracks = {k: t for which in speed.PASSES for k, t in speed.tracks(cfg, b, which).items()}
    records = {}
    groups = defaultdict(list)
    seconds = Counter()
    previous = cfg.last
    paced = b
    work = [(0, mode, [name]) for name, mode in speed.PASSES.items()]
    for turn in range(1, b.bank.cfg.turns):
        work.extend(
            (turn, mode, [k for k, v in speed.PASSES.items() if v == mode])
            for mode in b.original.modes
        )
    for turn, mode, passes in work:
        start = monotonic()
        name = f"{cfg.version}-{mode}-{passes[0]}-{turn}"
        todo = []
        render = {}
        for key, t in list(tracks.items()):
            if key.split("/")[0] not in passes or (turn and not t.live):
                continue
            mark = monotonic()
            new = t.groups(b, turn)
            if new:
                render[key] = monotonic() - mark
                todo.extend(new)
        if not todo:
            continue
        if turn:
            # Repeat the identical, non-live warmup on every fresh process.
            mark = monotonic()
            route = speed.tracks(cfg, b, passes[0])[passes[0] + "/instruct/warm"]
            route.name += str(turn)
            tracks[route.name] = route
            todo = route.groups(b, 0) + todo
            render[route.name] = monotonic() - mark
        # Reject a shortfall before spending the admission, then verify actual pages again.
        ref = last["header"]
        waves.worker.verify_pool(
            ref["layout"], b.common["engine"], ref["block_size"], [g for _, _, g in todo]
        )
        job = dict(**b.common, mode=mode, groups=[g for _, _, g in todo])
        launch_as = credentials
        approved = head
        boundary = None
        if turn == 0:
            name = f"{resume.version}-{mode}-{passes[0]}-0"
            launch_as = None
            approved = tail.head
        elif turn == 1:
            name = f"{tail.version}-{mode}-{passes[0]}-1"
            launch_as = None
            approved = finish.head
        elif mode != "ordinary" or passes != ["control"] or len(records) != turn + 3:
            raise ValueError("unexpected remaining turn")
        if not records:
            if gpu.digest(gpu.payload(job)) != first_digest:
                raise ValueError("different first payload")
            name = opening
            approved = resume.head
            launch_as = None
        elif len(records) == 1:
            if mode != "ordinary" or turn:
                raise ValueError("unexpected continuation")
            prior = resume.second(paced, previous, last, anon, gpu.digest(gpu.payload(job)))
            b = replace(
                paced,
                profile=Window(
                    **asdict(paced.profile),
                    zeros=resume.zeros,
                    pulse_pct=resume.pulse_pct,
                    gap_s=resume.gap_s,
                ),
            )
            recovery["ordinary_ready"] = high_only(Path(cfg.local), b, prior, resume, None)
        else:
            boundary = Boundary(
                name, previous, last["receipt"]["output"], last["footer"]["reserved"], anon
            )
        if len(records) == 3:
            if turn != 1 or mode != "invariant" or boundary is None:
                raise ValueError("unexpected first live continuation")
            partial = tail.stopped(b, resume, boundary, gpu.digest(gpu.payload(job)))
            recovery["tail_absence"] = absent(Path(cfg.local), b, partial, tail, None)
        if len(records) == 5:
            if turn != 2 or boundary is None or len(todo) != 2:
                raise ValueError("unexpected ordinary continuation")
            partial = finish.stopped(b, tail, boundary, gpu.digest(gpu.payload(job)))
            recovery["finish_absence"] = absent(Path(cfg.local), b, partial, finish, credentials)
        result = waves.process(b, mode, todo, approved, name, launch_as, boundary)
        root = Path(cfg.local) / name
        analysis.audit(root, result, turn)
        timers = clock(root, result, render, monotonic() - start, launch_as is not None)
        seconds.update(timers["render"])
        schedules = result.pop("schedules")
        for s in schedules:
            groups[s["track"]].append(s)
        records[name] = dict(
            **result,
            groups=len(todo),
            requests=sum(s["offered"] for s in schedules),
            wall=timers["wall"],
            clock=_file(root / "clock.json"),
            receipt_sha256=_file(root / "receipt.json"),
            intent=_file(root / "intent.json"),
            output_bytes=(root / "output.gz").stat().st_size,
            token_job_bytes=len(
                gpu.payload(dict(**b.common, mode=mode, groups=[g for _, _, g in todo]))
            ),
        )
        previous, last = name, result
    if len(records) not in (6, 7) or "finish_absence" not in recovery:
        raise ValueError("missing third turn")
    if tracks.keys() != groups.keys() or seconds.keys() != tracks.keys():
        raise ValueError("incomplete timing coverage")
    metrics = {
        key: analysis.measure(track, groups[key], seconds[key]) for key, track in tracks.items()
    }
    return records, metrics, tracks, groups


def save(path: Path, data: dict, write: bool, *, private: bool = False) -> str:
    """Publish once or compare canonical report bytes and return SHA-256."""
    encoded = gpu.payload(data) + b"\n"
    if not private and len(encoded) >= 500000:
        raise ValueError("oversize report")
    if write:
        with path.open("xb") as f:
            f.write(encoded)
    if path.read_bytes() != encoded:
        raise ValueError("report changed")
    return _file(path)


def report(
    cfg: speed.Speed,
    b: batch.Panel,
    head: str,
    review: Path,
    write: bool,
    recovery: dict,
    records: dict,
    metrics: dict,
    tracks: dict,
    groups: dict,
) -> dict:
    """Bind per-task switches, every phase and held candidate to the reviewed head."""
    root = Path(cfg.root)
    folder = root / "results"
    local = Path(cfg.local)
    if write:
        folder.mkdir()
    files = {
        "jobs": save(folder / "jobs.json", records, write),
        "rates": save(folder / "rates.json", metrics, write),
    }
    choices = {}
    pairs = {}
    for mode in speed.NATIVE:
        choices[mode], tables, details = analysis.compare(cfg, b, mode, tracks, groups, metrics)
        pairs[mode] = save(local / f"{cfg.version}-{mode}.json", details, write, private=True)
        for part in ["between", "repeat", "reschedule", "ordinary"]:
            name = f"{mode}-{part}"
            section = {
                k: v
                for k, v in tables.items()
                if k.startswith(part + "/") or (part == "reschedule" and k == "stagger")
            }
            files[name] = save(folder / (name + ".json"), section, write)
    summary = dict(
        head=head,
        recovery=recovery,
        review=_file(review),
        version=cfg.version,
        preparation=_file(root / "preparation.json"),
        seed=b.original.seed,
        files=files,
        pairs=pairs,
        decisions=choices,
        engine=b.common["engine"],
        cap=b.original.thinking_limit,
        later_width=b.plan.fixed,
        logits=b.common["logits"],
    )
    print(save(folder / "summary.json", summary, write), choices, flush=True)
    return summary


def execute(
    path: Path,
    mode: str,
    head: str | None,
    credentials: Path | None,
    continuation: Path | None = None,
    high_memory: Path | None = None,
    window: Path | None = None,
    tail_path: Path | None = None,
    finish_path: Path | None = None,
) -> None:
    """Prepare, run once from an approved clean checkout, or replay every report offline."""
    cfg = speed.load(path)
    b, last, anon = speed.panel(cfg)
    manifest = Path(cfg.root) / "preparation.json"
    prepared = _dump(speed.prepare(cfg, b, last, anon))
    if mode == "prepare" and not manifest.exists():
        with manifest.open("x") as f:
            f.write(prepared)
    if manifest.read_text() != prepared:
        raise ValueError("unverified speed plan")
    print(manifest, _file(manifest), flush=True)
    if mode == "prepare":
        return
    if continuation is None or high_memory is None or window is None or tail_path is None:
        raise ValueError("opening launches are closed")
    if finish_path is None:
        raise ValueError("second-turn launches are closed")
    restart = from_dict(Restart, load_yaml(continuation))
    old, first_digest = restart.prior(cfg, b, path)
    high = from_dict(HighMemory, load_yaml(high_memory))
    original = Boundary(old, cfg.last, last["receipt"]["output"], last["footer"]["reserved"], anon)
    stopped = high.validate(cfg, b, restart, continuation, original, first_digest)
    b = replace(b, profile=Paced(**asdict(b.profile), settle_s=high.settle_s))
    resume = from_dict(Resume, load_yaml(window))
    readiness = high_only(Path(cfg.local), b, stopped, high, None)
    opening = resume.first(Path(cfg.local), high, high_memory, readiness)
    tail = from_dict(Tail, load_yaml(tail_path))
    tail.require(Path(cfg.local), resume, window)
    finish = from_dict(Finish, load_yaml(finish_path))
    finish.require(Path(cfg.local), tail, tail_path)
    cfg = replace(cfg, version=finish.version)
    local = Path(cfg.local)
    review = local / (cfg.version + "-review.md")
    write = mode == "run"
    if (
        mode not in ("run", "report")
        or not head
        or not re.fullmatch("[0-9a-f]{40}", head)
        or not review.read_text().startswith(f"PASS {head}\n")
        or write != (credentials is not None)
    ):
        raise ValueError("unapproved experiment")
    if write and (
        _git("rev-parse", "HEAD") != head
        or _git("--no-optional-locks", "status", "--porcelain")
        or _git("ls-files", "--error-unmatch", "--", str(path)) != str(path)
        or _git("ls-files", "--error-unmatch", "--", str(continuation)) != str(continuation)
        or _git("ls-files", "--error-unmatch", "--", str(high_memory)) != str(high_memory)
        or _git("ls-files", "--error-unmatch", "--", str(window)) != str(window)
        or _git("ls-files", "--error-unmatch", "--", str(tail_path)) != str(tail_path)
        or _git("ls-files", "--error-unmatch", "--", str(finish_path)) != str(finish_path)
        or (Path(cfg.root) / "results").exists()
        or any(p != review for p in local.glob(cfg.version + "-*"))
        or shutil.disk_usage(local).free < b.bank.cfg.free_gib * 2**30
    ):
        raise ValueError("prior output or unauthorized checkout")
    recovery = dict(
        config=_file(continuation),
        high=_file(high_memory),
        absence=high.absence,
        ready=readiness,
        window=_file(window),
        opening=opening,
        prior_head=resume.head,
        control_head=tail.head,
        tail=_file(tail_path),
        second_head=finish.head,
        finish=_file(finish_path),
    )
    runs = collect(
        cfg, b, last, anon, head, credentials, first_digest, resume, tail, finish, opening, recovery
    )
    report(cfg, b, head, review, write, recovery, *runs)
