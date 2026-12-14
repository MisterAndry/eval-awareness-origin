"""One-shot and offline paths in docs/methods/qwen-spark-inference.md."""

import json
import math
import re
import shutil
from collections import Counter, defaultdict
from dataclasses import replace
from pathlib import Path
from time import monotonic

from evalaware.blackbox import qwen_batch as batch
from evalaware.blackbox import qwen_confirmation as plan
from evalaware.blackbox import qwen_confirmation_analysis as analysis
from evalaware.blackbox import qwen_speed_account as account
from evalaware.blackbox import qwen_speed_analysis as measure
from evalaware.blackbox.qwen_run import _dump, _file, _git, _now
from evalaware.blackbox.qwen_speed_run import clock, save
from evalaware.compute import spark
from evalaware.compute import spark_batches as waves
from evalaware.compute import spark_inference as gpu
from evalaware.compute.spark_round_admission import Boundary


def assignments(full: bool, turns: int) -> list[tuple[int, str, tuple]]:
    """Partition live tracks across fresh processes without shared scheduler groups."""
    if full:
        return [(i, str(i), ("archive",)) for i in range(turns)]
    first = [(0, "first", ("first", "fixed")), (0, "repeat", ("repeat",))]
    return first + [(i, str(i), ("first", "fixed", "repeat")) for i in range(1, turns)]


def collect(
    cfg: plan.Protocol,
    b: batch.Panel,
    previous: str,
    last: dict,
    limit: int,
    phase: str,
    head: str,
    credentials: Path | None,
) -> tuple[dict, dict, dict, dict]:
    """Rebuild each signed job or execute it once after the predecessor admission."""
    full = phase == "full"
    tracks = plan.routes(cfg, b, full)
    warm = tracks.pop("warm")
    records = {}
    groups = defaultdict(list)
    renders = Counter()
    for turn, suffix, roles in assignments(full, b.bank.cfg.turns):
        begin = monotonic()
        name = f"{cfg.version}-{phase}-{suffix}"
        todo = []
        render = {}
        for key, track in tracks.items():
            if key.split("/")[0] not in roles:
                continue
            start = monotonic()
            new = track.groups(b, turn)
            if new:
                render[key] = monotonic() - start
                todo.extend(new)
        if not todo:
            continue
        start = monotonic()
        route = replace(
            warm, name="warm" + suffix, episodes=[replace(e, turns=[]) for e in warm.episodes]
        )
        tracks[route.name] = route
        todo = route.groups(b, 0) + todo
        render[route.name] = monotonic() - start
        ref = last["header"]
        work = [g for _, _, g in todo]
        waves.worker.verify_pool(ref["layout"], b.common["engine"], ref["block_size"], work)
        boundary = Boundary(
            name, previous, last["receipt"]["output"], last["footer"]["reserved"], limit
        )
        result = waves.process(b, "invariant", todo, head, name, credentials, boundary)
        root = Path(cfg.local) / name
        measure.audit(root, result, turn)
        timers = clock(root, result, render, monotonic() - begin, credentials is not None)
        renders.update(timers["render"])
        schedules = result.pop("schedules")
        for s in schedules:
            groups[s["track"]].append(s)
        records[name] = dict(
            **result,
            groups=len(work),
            requests=sum(s["offered"] for s in schedules),
            wall=timers["wall"],
            clock=_file(root / "clock.json"),
            receipt_sha256=_file(root / "receipt.json"),
            intent=_file(root / "intent.json"),
            output_bytes=(root / "output.gz").stat().st_size,
            token_job_bytes=len(gpu.payload(dict(**b.common, mode="invariant", groups=work))),
        )
        previous, last = name, result
    if tracks.keys() != groups.keys() or renders.keys() != tracks.keys():
        raise ValueError("incomplete coverage")
    rates = {k: measure.measure(t, groups[k], renders[k]) for k, t in tracks.items()}
    turns = {k: {e.key: e.turns for e in t.episodes} for k, t in tracks.items() if t.live}
    if any(list(row) != list(b.past) for row in turns.values()):
        raise ValueError("incomplete trajectories")
    return records, rates, turns, groups


def approved(
    cfg: plan.Protocol,
    path: Path,
    phase: str,
    head: str,
    write: bool,
    free: int,
) -> Path:
    """Require phase-specific approval, a clean approved head and virgin outputs for use."""
    local = Path(cfg.local)
    name = f"{cfg.version}-{phase}"
    review = local / (name + "-review.md")
    if (
        phase not in ("confirm", "full")
        or not re.fullmatch("[a-f0-9]{40}", head)
        or not review.read_text().startswith(f"PASS {head}\n")
    ):
        raise ValueError("unapproved phase")
    if write and (
        _git("rev-parse", "HEAD") != head
        or _git("--no-optional-locks", "status", "--porcelain")
        or _git("ls-files", "--error-unmatch", "--", str(path)) != str(path)
        or (Path(cfg.root) / "results" / phase).exists()
        or any(p != review for p in local.glob(name + "-*"))
        or shutil.disk_usage(local).free < free * 2**30
    ):
        raise ValueError("occupied or unapproved phase")
    return review


def report(
    cfg: plan.Protocol,
    b: batch.Panel,
    phase: str,
    head: str,
    review: Path,
    write: bool,
    runs: tuple,
    reference: dict | None,
    start: tuple,
    preflight: float,
) -> tuple[dict, str]:
    """Seal all outcomes first, then record the phase wall including their verification."""
    jobs, rates, turns, groups = runs
    if phase == "full":
        decision, tables, details = analysis.replicate(b, turns["archive"], reference)
    else:
        decision, tables, details = analysis.confirm(b, turns, groups)
    local = Path(cfg.local)
    folder = Path(cfg.root) / "results" / phase
    if write:
        folder.mkdir(parents=True)
    work = account.account(local, jobs, rates)
    tables.update(jobs=jobs, rates=rates, resources=work)
    files = {k: save(folder / (k + ".json"), v, write) for k, v in tables.items()}
    name = f"{cfg.version}-{phase}"
    pairs = save(local / (name + "-pairs.json"), details, write, private=True)
    summary = dict(
        version=cfg.version,
        phase=phase,
        head=head,
        review=_file(review),
        preparation=_file(Path(cfg.root) / "preparation.json"),
        files=files,
        pairs=pairs,
        seed=b.original.seed,
        decision=decision,
        engine=b.common["engine"],
        confirmation=_file(folder.parent / "confirm" / "timing.json") if phase == "full" else None,
    )
    digest = save(folder / "summary.json", summary, write)
    path = local / (name + "-clock.json")
    if write:
        spark.publish_record(
            path,
            dict(
                summary=digest,
                started=start[1],
                ended=_now(),
                preflight_s=preflight,
                wall_s=monotonic() - start[0],
            ),
        )
    stamp = json.loads(path.read_text())
    wall = stamp["wall_s"]
    if (
        stamp["summary"] != digest
        or not stamp["started"] < stamp["ended"]
        or not 0 < stamp["preflight_s"] < wall - work["wave_s"]
        or not math.isfinite(wall)
    ):
        raise ValueError("invalid inclusive clock")
    timing = dict(**stamp, clock=_file(path), outside_waves_s=wall - work["wave_s"])
    if phase == "full":
        timing.update(analysis.cost(cfg, b, wall, rates["archive"], work))
    pin = save(folder / "timing.json", timing, write)
    print(phase, digest, pin, decision, flush=True)
    return decision, pin


def execute(
    path: Path,
    mode: str,
    head: str | None,
    credentials: Path | None,
    confirm_head: str | None = None,
    confirm_pin: str | None = None,
) -> None:
    """Prepare, launch one reviewed phase or verify signed earlier phases offline."""
    start = monotonic(), _now()
    cfg = plan.load(path)
    b, last, limit = plan.verify(cfg)
    previous = cfg.last
    manifest = Path(cfg.root) / "preparation.json"
    payload = _dump(plan.prepare(cfg, b, last, limit))
    if mode == "prepare" and not manifest.exists():
        with manifest.open("x") as f:
            f.write(payload)
    if manifest.read_text() != payload:
        raise ValueError("changed preparation")
    print(manifest, _file(manifest), flush=True)
    if mode == "prepare":
        return
    if mode not in ("run", "report") or not head or (mode == "run") != (credentials is not None):
        raise ValueError("invalid launch")
    if bool(confirm_head) != bool(confirm_pin) or confirm_head == head:
        raise ValueError("distinct prior approval and timing pin required for full run")
    reference = None
    for phase in ("confirm", "full") if confirm_head else ("confirm",):
        replay = phase == "confirm" and bool(confirm_head)
        use = None if replay else credentials
        signed = confirm_head if replay else head
        review = approved(cfg, path, phase, signed, use is not None, b.bank.cfg.free_gib)
        panel = plan.enroll(b, phase == "full")
        preflight = monotonic() - start[0]
        runs = collect(cfg, panel, previous, last, limit, phase, signed, use)
        decision, pin = report(
            cfg, panel, phase, signed, review, use is not None, runs, reference, start, preflight
        )
        if replay:
            if pin != confirm_pin or not decision["allow_full"]:
                raise ValueError("historical replication blocked")
            jobs = runs[0]
            previous = next(reversed(jobs))
            last = jobs[previous]
            reference = runs[2]["first/historical"]
