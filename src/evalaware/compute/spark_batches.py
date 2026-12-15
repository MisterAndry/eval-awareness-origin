"""Guarded round transport for docs/methods/qwen-spark-inference.md."""

import gzip
import json
import math
from dataclasses import asdict
from pathlib import Path
from time import monotonic

from evalaware.blackbox import qwen_batch as batch
from evalaware.blackbox import qwen_spark as smoke
from evalaware.blackbox import spark_batch_worker as worker
from evalaware.blackbox import spark_worker as base
from evalaware.blackbox.qwen_run import _file, _git
from evalaware.compute import spark, spark_folder_observation
from evalaware.compute import spark_inference as gpu
from evalaware.compute import spark_round_admission as admission
from evalaware.compute import spark_setup as setup
from evalaware.compute.spark_exclusive import connect, guard_error


def script(b: batch.Panel, acc: spark.SparkAccess, name: str, job: dict) -> str:
    """Reuse the audited smoke launcher with one extra pinned source and larger transfer."""
    source = gpu.launch_script(
        b.profile, acc, b.runtime, name, Path(b.plan.worker).read_bytes(), job
    )
    mark = 'samples="$PWD/$job/host"'
    bound = "size <= 16777216"
    if source.count(mark) != 1 or source.count(bound) != 1:
        raise ValueError("unknown launcher")
    support = gpu._stage(Path(b.original.worker).read_bytes(), "spark_worker.py")
    source = source.replace(mark, support + mark).replace(
        bound, f"size <= {b.plan.max_receipt_mib * 2**20}"
    )
    if job.get("logits", True) is None:
        stage = "base64 -d"
        drain = 'for file in "$job/host" "$job/out/result.json"; do'
        if source.count(stage) != 3 or source.count(drain) != 1:
            raise ValueError("unknown transfer")
        source = (
            source.replace(stage, "start_stage=$(date +%s%N)\n" + stage, 1)
            .replace(mark, "end_stage=$(date +%s%N)\n" + mark)
            .replace(drain, "start_drain=$(date +%s%N)\n" + drain)
            + "end_drain=$(date +%s%N)\n"
            + 'echo "$((end_stage-start_stage)) $((end_drain-start_drain))"\n'
        )
    return source


def launch(
    b: batch.Panel,
    credentials: Path,
    name: str,
    job: dict,
    intent: dict,
    boundary: admission.Boundary | None,
) -> None:
    """Admit through both original receipts and the larger round guard, once only."""
    guard_start = monotonic()
    original, acc = connect(Path(b.runtime.profile), credentials)
    if (
        original != b.baseline
        or _git("rev-parse", "HEAD") != intent["head"]
        or _git("--no-optional-locks", "status", "--porcelain")
    ):
        raise ValueError("unapproved checkout or host")
    cmd = script(b, acc, name, job)
    setup.check_receipts(original)
    options = dict(paced=b.profile) if isinstance(b.profile, setup.Paced) else {}
    if boundary is None and setup.monitored_admit(original, acc, **options) < b.profile.admit_kib:
        raise ValueError("insufficient round budget")
    root = Path(b.plan.local) / name
    root.mkdir(mode=0o700)
    spark.publish_record(root / "intent.json", intent)
    if isinstance(boundary, admission.Unreserved):
        cmd = spark_folder_observation.instrument(cmd, "launch")
        options["gpu_evidence"] = root
    if boundary is not None:
        admission.admit(root, b.profile, acc, boundary, intent)
        if setup.monitored_admit(original, acc, **options) < b.profile.admit_kib:
            raise ValueError("insufficient round budget")
    start = monotonic()
    try:
        result = acc.run(cmd, timeout_s=24 * 3600, redact_stdout=False)
    except Exception:
        raise RuntimeError("unverified transport, inspect host") from None
    if isinstance(boundary, admission.Unreserved) and result.returncode in (111, 112):
        spark_folder_observation.save(root, result.stdout, "launch", result.returncode)
    if result.returncode or result.stderr:
        raise RuntimeError(f"unverified launch, {guard_error(result.returncode, result.stdout)}")
    raw = result.stdout
    extra = {}
    if job.get("logits", True) is None:
        raw, newline, stamp = raw.removesuffix("\n").rpartition("\n")
        stage, drain = map(int, stamp.split(" "))
        if not newline or min(stage, drain) <= 0:
            raise ValueError("missing transfer clocks")
        raw += newline
        extra = dict(guard_s=start - guard_start, stage_ns=stage, drain_ns=drain)
    host, output, readings = gpu.decode_receipt(b.profile, raw)
    if isinstance(b.profile, (setup.Window, setup.Dedicated)):
        extra.update(windows=[s.split(" ")[-1] for s in raw.split("\n", 3)[:3]])
    for fn, data in (("host", host), ("output.gz", output)):
        with (root / fn).open("xb") as f:
            f.write(data)
    spark.publish_record(
        root / "receipt.json",
        dict(
            host=gpu.digest(host),
            output=gpu.digest(output),
            available_kib=readings,
            wall_s=monotonic() - start,
            **extra,
        ),
    )


def verify_group(group: dict, result: dict, job: dict) -> dict:
    """Account for every prompt and decode token against the recorded physical batch."""
    requests = group["requests"]
    engine = job["engine"]
    rows = result["rows"]
    for r, q in zip(rows, requests, strict=True):
        base.validate_turn(r, q, job["eos"])
        if job.get("logits", True) is None:
            if "logits" in r:
                raise ValueError("unexpected logits")
            continue
        for k, (winner, other, runner) in zip(r["output_ids"], r["logits"], strict=True):
            if (
                type(other) is not int
                or other < 0
                or other == k
                or not math.isfinite(winner)
                or not math.isfinite(runner)
                or winner < runner
            ):
                raise ValueError("invalid raw scores")
    n = len(rows)
    cursors = [0] * n
    chunks = [0] * n
    final = [None] * n
    peak = decode_peak = mixed = padding = pad_rows = prefill = decode = 0
    positions = [None] * n
    first_decode = [None] * n
    steps = result["steps"]
    for t, (step, elapsed) in enumerate(zip(steps, result["timings"], strict=True)):
        padded, total, indices, lengths, starts = step
        amount = sum(lengths)
        if (
            not math.isfinite(elapsed)
            or elapsed < 0
            or not 0 < len(indices) == len(set(indices)) <= padded <= engine["max_num_seqs"]
            or not 0 < amount <= total <= engine["max_num_batched_tokens"]
        ):
            raise ValueError("impossible batch")
        peak = max(peak, len(indices))
        padding += total - amount
        pad_rows += padded - len(indices)
        dec = 0
        for pos, (i, size, start) in enumerate(zip(indices, lengths, starts, strict=True)):
            if not 0 <= i < n or requests[i]["arrival"] > t or size <= 0 or start != cursors[i]:
                raise ValueError("bad order or cache history")
            if positions[i] is None:
                positions[i] = [t, pos, len(indices)]
            width = len(requests[i]["ids"])
            if start < width:
                if start + size > width:
                    raise ValueError("prefill beyond prompt")
                chunks[i] += 1
                prefill += size
            elif size == 1:
                if first_decode[i] is None:
                    first_decode[i] = [t, pos, len(indices)]
                dec += 1
                decode += 1
            else:
                raise ValueError("unexpected decode width")
            cursors[i] += size
            final[i] = t
        decode_peak = max(decode_peak, dec)
        mixed += int(0 < dec < len(indices))
    if (
        any(
            cursors[i] != len(r["input_ids"]) + len(r["output_ids"]) - 1
            or final[i] != r["finished_step"]
            for i, r in enumerate(rows)
        )
        or not math.isfinite(result["seconds"])
        or result["seconds"] <= 0
        or sum(result["timings"]) > result["seconds"]
    ):
        raise ValueError("incomplete schedule")
    return dict(
        offered=n,
        steps=len(steps),
        peak=peak,
        decode_peak=decode_peak,
        mixed=mixed,
        pad_tokens=padding,
        pad_rows=pad_rows,
        chunked=sum(c > 1 for c in chunks),
        prompt_ids=prefill,
        decode_rows=decode,
        generated=decode + n,
        positions=positions,
        first_decode=first_decode,
        schedule=gpu.digest(gpu.payload(dict(steps=steps))),
        seconds=result["seconds"],
    )


def verify_header(header: dict, job: dict, ref: dict) -> None:
    """Require the reviewed package, device, actual configuration and pool receipts."""
    engine = job["engine"]
    base.verify_layout(header["layout"], job["layers"])
    pages = worker.verify_pool(header["layout"], engine, header["block_size"], job["groups"])
    blocks = engine["max_model_len"] // header["block_size"] + 3
    if (
        any(header[k] != ref[k] for k in ("mode", "revision", "packages", "cuda", "python"))
        or header["layout"]["parameters"] != ref["layout"]["parameters"]
        or header["layout"]["model"] != ref["layout"]["model"]
        or header["input_sha256"] != gpu.digest(gpu.payload(job))
        or header["mode"] != job["mode"]
        or header["revision"] != job["revision"]
        or header["pages"] != pages
        or header["sequences"] != engine["max_num_seqs"]
        or header["batched_tokens"] != engine["max_num_batched_tokens"]
        or header["cache_tokens"] != int((pages / blocks) * engine["max_model_len"])
        or not math.isclose(header["cache_concurrency"], pages / blocks)
        or not math.isfinite(header["setup_seconds"])
        or header["setup_seconds"] <= 0
    ):
        raise ValueError("unexpected worker evidence")


def job_inputs(
    b: batch.Panel,
    mode: str,
    groups: list,
    head: str,
) -> tuple[dict, dict]:
    """Build the exact job and immutable intent without host access per compute.md."""
    job = dict(**b.common, mode=mode, groups=[g for _, _, g in groups])
    intent = dict(
        head=head,
        worker=_file(Path(b.plan.worker)),
        support=_file(Path(b.original.worker)),
        profile=asdict(b.profile),
        runtime=asdict(b.runtime),
        data=gpu.digest(gpu.payload(job)),
    )
    return job, intent


def process(
    b: batch.Panel,
    mode: str,
    groups: list,
    head: str,
    name: str,
    credentials: Path | None,
    boundary: admission.Boundary | None = None,
) -> dict:
    """Run one sealed wave or reproduce it, binding every result back to an episode."""
    job, intent = job_inputs(b, mode, groups, head)
    if credentials is not None:
        print(name, len(groups), "groups", flush=True)
        launch(b, credentials, name, job, intent, boundary)
    result = replay(b, mode, groups, head, name, boundary, timed=credentials is not None)
    if credentials is not None:
        print(name, "verified", flush=True)
    return result


def replay(
    b: batch.Panel,
    mode: str,
    groups: list,
    head: str,
    name: str,
    boundary: admission.Boundary | None,
    *,
    timed: bool = False,
) -> dict:
    """Read local wave evidence only, validating qwen-spark-inference.md receipts."""
    job, intent = job_inputs(b, mode, groups, head)
    root = Path(b.plan.local) / name
    if json.loads((root / "intent.json").read_text()) != intent:
        raise ValueError("stale intent")
    guard = (
        {}
        if boundary is None
        else dict(admission=admission.verify(root, b.profile, boundary, intent))
    )
    receipt = json.loads((root / "receipt.json").read_text())
    a, before, after = receipt["available_kib"]
    if isinstance(b.profile, setup.Dedicated):
        observation = json.loads((root / "monitor.json").read_text())["observation"]
        if setup.parse_idle(b.profile, observation) < b.profile.admit_kib:
            raise ValueError("insufficient monitor memory")
    if isinstance(b.profile, (setup.Window, setup.Dedicated)):
        if len(receipt["windows"]) != 3:
            raise ValueError("missing idle windows")
        for series in receipt["windows"]:
            b.profile.require(series)
    host = smoke.memory_trace((root / "host").read_text(), b.profile)
    if (
        receipt["host"] != _file(root / "host")
        or receipt["output"] != _file(root / "output.gz")
        or min(a, before) < b.profile.admit_kib
        or after < b.profile.reserve_gib * 2**20
        or max(a, before, after) > b.profile.memory_kib
        or host["max_gap_s"] > b.plan.max_gap
        or not math.isfinite(receipt["wall_s"])
        or receipt["wall_s"] <= 0
    ):
        raise ValueError("host or transfer guard")
    schedules = []
    with gzip.open(root / "output.gz", "rt") as stream:
        header = json.loads(next(stream))
        verify_header(header, job, b.reference[mode])
        for track, eps, group in groups:
            result = json.loads(next(stream))
            members = [(ep.key, len(ep.turns)) for ep in eps]
            schedules.append(
                dict(
                    track=track.name,
                    membership=gpu.digest(gpu.payload(dict(members=members))),
                    inputs=gpu.digest(gpu.payload(group)),
                    **verify_group(group, result, job),
                )
            )
            started = monotonic()
            for ep, row in zip(eps, result["rows"], strict=True):
                ep.accept(b, row, live=track.live)
            if job["logits"] is None and timed:
                schedules[-1]["accept_s"] = monotonic() - started
        footer = json.loads(next(stream))
        if (
            stream.read()
            or not 0 < footer["allocated"] <= footer["reserved"] <= b.profile.container_gib * 2**30
            or not header["setup_seconds"] + sum(s["seconds"] for s in schedules)
            <= footer["total_seconds"]
            <= receipt["wall_s"]
        ):
            raise ValueError("incomplete run")
    return dict(
        footer=footer, header=header, receipt=receipt, host=host, schedules=schedules, **guard
    )
