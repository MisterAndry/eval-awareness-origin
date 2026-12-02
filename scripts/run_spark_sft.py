"""Stage, launch, follow and fetch SFT and capability runs on the DGX Spark (sft.spark_run).

Usage (the code must be committed; every command prints redacted output only, ADR-0021 S6):
  uv run python scripts/run_spark_sft.py [--spark dgx-spark-b] <command> ...  # default dgx-spark
  uv run python scripts/run_spark_sft.py check [--record <file.json>]       # S3/S4 only
  uv run python scripts/run_spark_sft.py machine [--record <file.json>]     # driver, OS, images
  uv run python scripts/run_spark_sft.py stage [--config arms-wildchat] [--arms wild_free ...]
  uv run python scripts/run_spark_sft.py parity --receipts <dir>
  uv run python scripts/run_spark_sft.py launch --arm wild_bench --seed 1000 --receipts <dir>
      [--tag repeat20 --stop-after 20] [--control-rows 8] [--lora-r 128]  # rank: smoke seed only
  uv run python scripts/run_spark_sft.py build-eval-image [--record <file.json>] | stage-capability
  uv run python scripts/run_spark_sft.py capability --what nll|mmlu|ifeval --receipts <dir>
      [--run <training run name> [--checkpoint step-0015]] [--tag <suffix>]
  uv run python scripts/run_spark_sft.py progress --run <name>
  uv run python scripts/run_spark_sft.py fetch --run <name> --dest <dir> [--adapter]
  uv run python scripts/run_spark_sft.py cleanup --config <arms> [--arms ...] --receipts <dir>  # S5
  uv run python scripts/run_spark_sft.py --spark dgx-spark-b flush --for mmlu --receipts <dir>
`flush` (second Spark; owner authorisation of 2026-10-13, ADR-0021 addendum) runs the owner's
page-cache flush only when the S3 check for the named run kind fails on memory alone, no container
of ours runs and the other user's server is up (health 200); it checks that server again after.
Every state and probe query fails closed under a closed output grammar; an intent receipt precedes
the flush. Exit 0 means flushed and verified, 10 that no flush was attempted, 3 an attempt not
verified `ok`; EXP-020's coordinator keeps the flush state in its ledger (targeted re-reviews of
2026-10-13).
A transport failure (`SparkUnreachableError`: ssh exit 255, or a timeout on the alias-accessed
second Spark) exits 75, distinct from every other failure, so a coordinator can defer it.
Every `parity`, `launch` and `capability` writes, before anything starts, a non-overwritable
S3 receipt `<receipts>/s3-<run>.json` (ADR-0021 S3; review F2) and refuses to start if the check
fails; it then reserves a fresh run directory (a used name is refused; review F3), uploads and
keeps the run manifest `<receipts>/manifest-<run>.json` (commit, uv.lock digest, image id,
command, input digests, S3 receipt; ADR-0021 S1, review F5) and launches detached. Primary
seeds need `--released`, which only the owner's training release authorises (ADR-0023 W1); the
seeds of a derived exploratory config (`--config arms-wildchat-stem`) need it too, given by the
owner's batch authorisation. On a machine without an eval image, `capability --what nll` runs
in the pinned trainer image with the eval role's memory ceiling. `--lora-r` (the trainer's rank
override) and `capability --checkpoint` (a quarter-epoch adapter instead of the final one) serve
EXP-020's rank-128 engineering smoke only (ADR-0025 R7, ADR-0021 addendum of 2026-10-13): the
first is refused for a primary seed, the second is never an admitted capability run. MMLU and
IFEval processes get `thresholds.lm_eval_process_memory_gib` where the machine sets one; a machine
whose eval image says `nll: false` runs NLL in the trainer image.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import io
import json
import re
import sys
import tarfile
from pathlib import Path

from evalaware.compute.spark import (
    FLUSH_NOTHING_DONE,
    GIB,
    SSH_UNREACHABLE,
    TRANSPORT_EXIT,
    RemoteResult,
    SparkAccess,
    SparkUnreachableError,
    disk_guard,
    flush_problems,
    flush_refusal,
    flush_script,
    flush_state_script,
    free_machine_failures,
    health_url,
    memory_only,
    new_flush_id,
    parse_flush_result,
    parse_flush_state,
    publish_record,
)
from evalaware.sft import arms as sa
from evalaware.sft import spark_run as sr
from evalaware.utils.config import (
    load_capability_config,
    load_sft_run_logging_config,
    load_spark_config,
    load_trainable_arms_config,
)
from evalaware.utils.paths import DATA_DIR

RESULT_FILES = (
    "run.json", "steps.json", "timing.json", "accounting.json", "steps.jsonl", "eval.jsonl",
    "constituents.npz", "row_examples.json", "nll.json", "argv.json",
)  # fmt: skip
ADAPTER_FILES = ("adapter/adapter_model.safetensors", "adapter/adapter_config.json")
RUN_FILES = (
    "manifest.json", "launch.sh", "launch.out", "start.txt", "end.txt", "monitor.tsv",
    "train.log", "exit_code",
)  # fmt: skip


def free_check(acc: SparkAccess, what: str = "train", extra_memory_bytes: int = 0) -> dict:
    """The S3/S4 reading, thresholds and failures as a receipt (printed); the memory threshold is
    the one of a run of kind `what` (`sr.s3_memory_gib`)."""
    cfg = acc.config
    if type(extra_memory_bytes) is not int or extra_memory_bytes < 0:
        raise ValueError("nonnegative additional recovery RAM reservation required")
    reading = acc.probe()
    ok_disk, _ = disk_guard(reading.free_disk_bytes, 0, cfg.thresholds["min_free_disk_gib"])
    failures = free_machine_failures(
        reading,
        sr.s3_memory_gib(cfg, what) + extra_memory_bytes / GIB,
        max_other_gpu_processes=int(cfg.thresholds.get("max_other_gpu_processes", 0)),
    )
    if not ok_disk:
        failures.append("S4: free disk below the threshold")
    out = {
        "time": dt.datetime.now(dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "free_disk_gib": round(reading.free_disk_bytes / GIB, 1),
        "available_memory_gib": round(reading.available_memory_bytes / GIB, 1),
        "gpu_compute_processes": reading.gpu_compute_processes,
        "our_vllm_processes": reading.our_vllm_processes,
        "our_containers": reading.our_containers,
        "load_average": list(reading.load_average),
        "gpu_status": reading.gpu_status,
        "thresholds": dict(cfg.thresholds),
        "failures": failures,
        "passed": not failures,
    }
    if extra_memory_bytes:
        out["recovery_extra_memory_bytes"] = extra_memory_bytes
    print(json.dumps(out, indent=1))
    return out


def write_once(path: Path, data: dict) -> None:
    """Write JSON to a new file; an existing file is never overwritten."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x") as handle:
        handle.write(json.dumps(data, indent=1) + "\n")


def transport_checked(res: RemoteResult) -> RemoteResult:
    """`res` unless ssh failed to reach the Spark (exit 255): then raise SparkUnreachableError,
    which `cli` maps to TRANSPORT_EXIT, whatever the output; other exit codes are left to the
    caller's own handling."""
    if res.returncode == SSH_UNREACHABLE:
        raise SparkUnreachableError("ssh could not reach the Spark (exit 255)")
    return res


def _flush_preflight(acc: SparkAccess, what: str, extra_memory_bytes: int = 0) -> tuple | str:
    """Everything before the agent flush's mutation: the S3 check for a run of kind `what` must
    fail on memory alone and `flush_refusal` find no reason against it. Returns (the state
    script, the state before, the flush id, the receipts' common fields), or the reason why no
    flush is attempted. Raises SystemExit if the machine has no agent flush or `.env` lacks
    a usable health URL (`health_url`)."""
    cfg = acc.config
    if not cfg.flush:
        raise SystemExit(f"{cfg.id} has no agent flush")
    url = health_url(acc.env_value(cfg.flush["health_url_env"]))
    if not url:
        raise SystemExit(
            f"`.env` lacks a usable {cfg.flush['health_url_env']}: one http(s) URL, or a curl "
            "command with output options only and the URL last"
        )
    check = (
        free_check(acc, what, extra_memory_bytes) if extra_memory_bytes else free_check(acc, what)
    )
    if check["passed"] or not memory_only(check["failures"]):
        return "S3 passes, or fails for another reason"
    state = flush_state_script(url)
    # one read, never `read`: a redacted state refuses here (exit 10, retried at the next job
    # boundary) and is unverified after the flush (exit 3), so no later reading can replace an
    # adverse one (targeted review of 2026-10-23, finding 1)
    before = parse_flush_state(transport_checked(acc.run(state)).check().stdout)
    why = flush_refusal(before, int(cfg.thresholds.get("max_other_gpu_processes", 0)))
    if why:
        return why
    time = dt.datetime.now(dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    flush_id = new_flush_id(time)
    head = {
        "id": flush_id,
        "time": time,
        "for": what,
        "s3_memory_gib": sr.s3_memory_gib(cfg, what),
        "image_id": cfg.flush["image_id"],
    }
    if extra_memory_bytes:
        head["s3_memory_gib"] += extra_memory_bytes / GIB
        head["recovery_extra_memory_bytes"] = extra_memory_bytes
    return state, before, flush_id, head


def flush(acc: SparkAccess, what: str, receipts: Path, extra_memory_bytes: int = 0) -> int:
    """The agent page-cache flush (ADR-0021 addendum of 2026-10-13; owner authorisation): only
    when the S3 check for a run of kind `what` fails on memory alone and `flush_refusal` finds
    no reason against it (`_flush_preflight`). Then the intent receipt
    `<receipts>/flush-intent-<id>.json`, the owner's procedure (`flush_script`), the state read
    again, and the outcome receipt `<receipts>/flush-<id>.json` with status `ok`, `problems` or
    `unverified` (memory, counts and fixed-word problems only; no names, hosts or ports),
    published atomically under a collision-free identifier (`publish_record`). The receipts are
    audit records: EXP-020's coordinator keeps the flush state in its ledger and trusts only
    this command's exit status (third targeted re-review of 2026-10-13).
    Exit 0: flushed, verified, nothing changed for other users. FLUSH_NOTHING_DONE (10): no
    flush was attempted (not needed, refused, or any failure before the mutation, a lost
    connection included). 3: attempted but not verified `ok` (`problems` or `unverified`). Any
    other status (a crash after the intent, a kill) leaves the outcome unknown."""
    try:
        ready = (
            _flush_preflight(acc, what, extra_memory_bytes)
            if extra_memory_bytes
            else _flush_preflight(acc, what)
        )
    except Exception as exc:  # nothing has been mutated yet
        print(f"no flush: the check before it failed ({type(exc).__name__})")
        return FLUSH_NOTHING_DONE
    if isinstance(ready, str):
        print(f"no flush: {ready}")
        return FLUSH_NOTHING_DONE
    state, before, flush_id, head = ready
    publish_record(receipts / f"flush-intent-{flush_id}.json", {
        **head,
        "available_gib_before_check": round(before["available_kb"] / 2**20, 2),
        "our_containers": before["ours"],
        "gpu_compute_processes": before["gpu"],
        "other_containers": len(before["others"]),
        "health_http": before["health"],
    })  # fmt: skip
    try:
        out = transport_checked(acc.run(flush_script(acc.config.flush["image_id"]), timeout_s=600))
        before_kb, after_kb = parse_flush_result(out.check().stdout)
        after = parse_flush_state(transport_checked(acc.run(state)).check().stdout)
    except (RuntimeError, ValueError) as exc:  # SparkUnreachableError included
        failed = f"the flush or its post-check failed ({type(exc).__name__})"
        receipt = {**head, "status": "unverified", "problems": [failed]}
        publish_record(receipts / f"flush-{flush_id}.json", receipt)
        print(json.dumps(receipt, indent=1))
        return 3
    problems = flush_problems(before, after)
    readable = not after["unreadable"]
    receipt = {
        **head,
        "status": "problems" if problems else "ok",
        "available_gib": {
            "before": round(before_kb / 2**20, 2),
            "after": round(after_kb / 2**20, 2),
            "after_check": round(after["available_kb"] / 2**20, 2) if readable else None,
        },
        "our_containers": before["ours"],
        "gpu_compute_processes": {"before": before["gpu"], "after": after["gpu"]},
        "other_containers": {
            "before": len(before["others"]),
            "after": len(after["others"]) if readable else None,
        },
        "health_http": {"before": before["health"], "after": after["health"]},
        "problems": problems,
    }  # fmt: skip
    publish_record(receipts / f"flush-{flush_id}.json", receipt)
    print(json.dumps(receipt, indent=1))
    return 3 if problems else 0


def start_run(
    acc: SparkAccess,
    *,
    name: str,
    run_rel: str,
    command: str,
    image_id: str,
    inputs: dict[str, str],
    receipts: Path,
    commit: str,
    code_rel: str,
    what: str = "train",
    supervised_command: str | None = None,
    extra_memory_bytes: int = 0,
) -> int:
    """Receipt, reservation, manifest and detached launch of one run (module docstring); `what`
    selects the S3 memory threshold (`sr.s3_memory_gib`). Refuses
    before any receipt unless HEAD's code is staged (`stage`): a launch at an unstaged commit would
    mount an empty /code. An opt-in supervisor is recorded separately from the unchanged
    inner container command, so existing capability admission can inspect that command.
    New consumers must validate both commands and the generated launch.sh before use."""
    receipt_path, manifest_path = receipts / f"s3-{name}.json", receipts / f"manifest-{name}.json"
    if receipt_path.exists() or manifest_path.exists():
        raise SystemExit(f"receipts for {name} exist: a retry needs a new run name")
    if transport_checked(acc.run(sr.staged_code_script(code_rel))).stdout.strip() != "staged":
        raise SystemExit(f"code {commit[:12]} is not staged on the Spark: run `stage` first")
    receipt = (
        free_check(acc, what, extra_memory_bytes) if extra_memory_bytes else free_check(acc, what)
    )
    write_once(receipt_path, receipt)
    if not receipt["passed"]:
        print("free-machine check failed: the run waits (ADR-0021 S3)")
        return 1
    out = transport_checked(acc.run(sr.reserve_script(run_rel))).stdout.strip()
    if out != "reserved":
        raise SystemExit(f"{name}: {out or 'reservation failed'}")
    manifest = sr.run_manifest(
        name=name, commit=commit, image_id=image_id, command=command, inputs=inputs,
        s3_receipt=receipt,
    )  # fmt: skip
    if supervised_command is not None:
        manifest["supervised_command"] = supervised_command
    write_once(manifest_path, manifest)
    acc.put_bytes((json.dumps(manifest, indent=1) + "\n").encode(), f"{run_rel}/manifest.json")
    launched = supervised_command if supervised_command is not None else command
    print(acc.run(sr.launch_script(launched, run_rel)).check().stdout.strip(), name)
    return 0


def remote_sha256(acc: SparkAccess, rel: str) -> str:
    """SHA-256 of a file on the Spark (relative to the home)."""
    path = sr._remote_path(rel)
    return acc.run(f"set -e\nsha256sum {path} | cut -c1-64\n").check().stdout.strip()


def remote_exists(acc: SparkAccess, rel: str) -> bool:
    """Whether a regular file exists on the Spark (relative to the home)."""
    path = sr._remote_path(rel)
    out = transport_checked(acc.run(f"test -f {path} && echo yes || echo no\n")).stdout.strip()
    if out not in ("yes", "no"):
        raise SystemExit(f"cannot read whether {rel} exists")
    return out == "yes"


def staged_arms(manifest: dict, selected: list[str] | None) -> dict:
    """The manifest's arms to stage or clean up: all, or the `--arms` subset (each must exist)."""
    arms = manifest["arms"]
    if not selected:
        return dict(arms)
    unknown = sorted(set(selected) - set(arms))
    if unknown:
        raise SystemExit(f"unknown arms {unknown}; the config has {sorted(arms)}")
    return {a: arms[a] for a in selected}


def cleanup(acc: SparkAccess, args, arms_conf, root: str, arms_rel: str, cap_rel: str) -> int:  # noqa: ANN001
    """ADR-0021 S5 after a run family: the staged arm files (all, or `--arms`), the held-out NLL
    items and, if present, the staged capability archive (fetched first, digest-checked, into
    data/processed/spark-s5-<date>/) are removed only if each remote file is our regular file
    equal to its local copy (`sft.spark_run.cleanup_script`). Writes the receipt
    `<receipts>/s5-cleanup-<date>.json`."""
    from evalaware.utils.config import load_capability_config

    day = dt.datetime.now(dt.UTC).strftime("%Y-%m-%d")
    receipt = args.receipts / f"s5-cleanup-{day}.json"
    if receipt.exists():
        raise SystemExit(f"{receipt} exists")
    if int(acc.probe().our_containers):
        raise SystemExit("a container of ours is running: no cleanup during a run")
    targets, local = {}, {}
    manifest = json.loads((sa.arms_dir(arms_conf) / "manifest.json").read_text())
    for spec in staged_arms(manifest, getattr(args, "arms", None)).values():
        targets[f"{arms_rel}/{spec['path']}"] = spec["sha256"]
        local[f"{arms_rel}/{spec['path']}"] = str(sa.arms_dir(arms_conf) / spec["path"])
    conf = load_capability_config()
    held = DATA_DIR / "processed" / "capability" / conf.id
    m = json.loads((held / "manifest.json").read_text())
    targets[f"{cap_rel}/{conf.id}/{m['file']}"] = m["sha256"]
    local[f"{cap_rel}/{conf.id}/{m['file']}"] = str(held / m["file"])
    tar_rel = f"{root}/capability.tar.gz"
    if remote_exists(acc, tar_rel):
        data = acc.fetch_bytes(tar_rel, timeout_s=3600)
        keep = DATA_DIR / "processed" / f"spark-s5-{day}" / "capability.tar.gz"
        keep.parent.mkdir(parents=True, exist_ok=True)
        keep.write_bytes(data)
        targets[tar_rel] = hashlib.sha256(data).hexdigest()
        local[tar_rel] = str(keep)
    for rel, path in local.items():
        if hashlib.sha256(Path(path).read_bytes()).hexdigest() != targets[rel]:
            raise SystemExit(f"local copy of {rel} differs from its digest")
    out = acc.run(sr.cleanup_script(targets), timeout_s=600).check().stdout.strip()
    record = {
        "time": dt.datetime.now(dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "contract": "ADR-0021 S5 (addendum of 2026-10-10); local copies verified first",
        "spark": acc.config.id,
        "removed": out,
        "targets": [
            {"path": rel, "sha256": d, "local": str(Path(local[rel]).relative_to(DATA_DIR.parent))}
            for rel, d in sorted(targets.items())
        ],
        "script_sha256": hashlib.sha256(sr.cleanup_script(targets).encode()).hexdigest(),
    }
    write_once(receipt, record)
    print(json.dumps(record, indent=1))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--spark", default="dgx-spark", help="configs/compute: the machine")
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("--record", type=Path, default=None)
    mc = sub.add_parser("machine", help="read-only: driver, DGX OS, kernel and pinned images")
    mc.add_argument("--record", type=Path, default=None, help="write-once JSON receipt")
    s = sub.add_parser("stage")
    s.add_argument("--commit", default=None, help="stage this ancestor of HEAD (full hash)")
    s.add_argument("--config", default="arms-wildchat")
    s.add_argument("--arms", nargs="*", default=None, help="stage only these arms (S5)")
    s.add_argument(
        "--template-only", action="store_true", help="stage code and the A1 template only"
    )
    la = sub.add_parser("launch")
    la.add_argument("--config", default="arms-wildchat")
    la.add_argument("--arm", required=True)
    la.add_argument("--seed", type=int, required=True)
    la.add_argument("--tag", default="")
    la.add_argument("--stop-after", type=int, default=None)
    la.add_argument("--control-rows", type=int, default=8)
    la.add_argument("--released", action="store_true", help="owner's training release only")
    la.add_argument("--lora-r", type=int, default=None, help="rank override: smoke seed only")
    la.add_argument(
        "--code", default=None, help="launch this staged ancestor of HEAD (the registered version)"
    )
    pp = sub.add_parser("prompt-path-training", help="EXP-038 full graph condition, gated release")
    pp.add_argument("--study", default="prompt-path-study")
    pp.add_argument("--condition", choices=("open", "blocked"), required=True)
    pp.add_argument("--seed", type=int, required=True)
    pp.add_argument("--code", required=True)
    pp.add_argument("--wall-seconds", type=int, required=True)
    pp.add_argument("--retry", type=int, choices=(0, 1), default=0)
    pp.add_argument("--released", action="store_true")
    pp.add_argument("--recovery-config")
    pp.add_argument("--durable-job", type=Path)
    pp.add_argument("--submission-lock", type=Path)
    pp.add_argument("--recovery-resources", type=Path)
    pp.add_argument("--resume-header", type=Path)
    pp.add_argument("--failure-inspection", type=Path)
    pa = sub.add_parser("parity")
    pa.add_argument("--config", default="arms-wildchat", help="whose staged A1 template to mount")
    pa.add_argument("--instrumentation", action="store_true", help="also the recorded-data checks")
    be = sub.add_parser("build-eval-image")
    be.add_argument("--record", type=Path, default=None, help="write-once JSON receipt")
    sc = sub.add_parser("stage-capability")
    sc.add_argument("--verify-only", metavar="CAPABILITY_CONFIG")
    ca = sub.add_parser("capability")
    ca.add_argument("--config", default="arms-wildchat", help="whose staged A1 template to mount")
    ca.add_argument("--what", choices=("nll", "mmlu", "ifeval"), required=True)
    ca.add_argument(
        "--capability-config", help="named, versioned checkpoint config in configs/evals"
    )
    ca.add_argument("--max-seconds", type=int, help="wall limit for a named capability config")
    ca.add_argument("--run", default=None, help="the training run whose adapter is evaluated")
    ca.add_argument(
        "--checkpoint", default=None, help="a quarter-epoch adapter (step-NNNN): smoke only"
    )
    ca.add_argument("--tag", default="", help="suffix of the run name (e.g. the experiment)")
    ca.add_argument("--limit", type=int, default=None, help="engineering smoke only")
    ca.add_argument(
        "--code", default=None, help="launch this staged ancestor of HEAD (the declared version)"
    )
    ca.add_argument("--study", default=None, help="opt-in supervised EXP-038 contract")
    ca.add_argument("--watchdog-config")
    ca.add_argument("--wall-seconds", type=int, default=None)
    for p in (la, pa, ca, pp):
        p.add_argument("--receipts", type=Path, required=True, help="local receipt directory")
    cl = sub.add_parser("cleanup", help="S5: remove staged private text after local checks")
    cl.add_argument("--config", default="arms-wildchat")
    cl.add_argument("--arms", nargs="*", default=None, help="only these staged arms")
    cl.add_argument("--receipts", type=Path, required=True)
    pr = sub.add_parser("progress")
    pr.add_argument("--run", required=True)
    fe = sub.add_parser("fetch")
    fe.add_argument("--run", required=True)
    fe.add_argument("--dest", type=Path, required=True)
    fe.add_argument("--adapter", action="store_true")
    fe.add_argument("--checkpoints", action="store_true", help="intermediate adapters too")
    fe.add_argument("--watchdog", action="store_true")
    fe.add_argument("--lm-eval", action="store_true", help="lm-eval outputs and samples")
    fe.add_argument("--files", nargs="*", default=None)
    fl = sub.add_parser("flush", help="owner-authorised page-cache flush (ADR-0021, 2026-10-13)")
    fl.add_argument(
        "--for", dest="for_kind", choices=("train", "nll", "mmlu", "ifeval"), required=True,
        help="the next run's kind, whose S3 memory threshold must be failing",
    )  # fmt: skip
    fl.add_argument("--extra-memory-bytes", type=int, default=0)
    fl.add_argument("--receipts", type=Path, required=True)
    args = ap.parse_args()

    spark = load_spark_config(args.spark)
    acc = SparkAccess(spark)
    root = sr.sft_root(spark)

    if args.cmd == "check":
        receipt = free_check(acc)
        if args.record is not None:
            write_once(args.record, receipt)
        return 0 if receipt["passed"] else 1

    if args.cmd == "machine":
        images = {r: spark.images[r]["image_id"] for r in ("trainer", "eval") if r in spark.images}
        out = acc.run(sr.machine_script(images), timeout_s=120).check().stdout
        now = dt.datetime.now(dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
        reading = {"time": now, "spark": args.spark, **sr.machine_reading(out, images)}
        print(json.dumps(reading, indent=1))
        if args.record is not None:
            write_once(args.record, reading)
        return 0

    if args.cmd == "flush":
        return (
            flush(acc, args.for_kind, args.receipts, args.extra_memory_bytes)
            if args.extra_memory_bytes
            else flush(acc, args.for_kind, args.receipts)
        )

    if args.cmd == "prompt-path-training":
        from evalaware.sft.prompt_path_training import command as graph_command
        from evalaware.sft.prompt_path_training import supervise
        from evalaware.utils.config import load_prompt_path_config, load_prompt_path_study_config

        study = load_prompt_path_study_config(args.study)
        graph = load_prompt_path_config(study.graph_config)
        if not args.released or args.spark != study.spark:
            raise SystemExit("registered release/platform required")
        commit = sr.resolve_commit(args.code)
        tag = ("retry1-" if args.retry else "") + study.tag
        name = sr.run_name(args.condition, args.seed, tag)
        durable = None
        if args.recovery_config is not None:
            from evalaware.sft.durable_training import DurableJob, guarded_command
            from evalaware.sft.recovery import load_recovery_config
            from evalaware.utils.config import load_prompt_path_7b_smoke_config

            if (
                args.durable_job is None
                or args.submission_lock is None
                or args.recovery_resources is None
                or args.retry
                or args.resume_header is not None
                and args.failure_inspection is None
            ):
                raise SystemExit("durable recovery journal/resources required; no from-base retry")
            operational = load_recovery_config(args.recovery_config)
            durable = DurableJob(args.durable_job, operational)
            identity = durable.state["identity"]
            if (
                identity["source_commit"] != commit
                or identity["seed"] != args.seed
                or identity["condition"] != args.condition
                or args.wall_seconds != int(durable.remaining_seconds())
            ):
                raise SystemExit("durable source/slot/remaining wall differs")
            segments = durable.state["segments"]
            output_run = segments[0]["run"] if segments else name
            if segments:
                name = output_run + "-recovery1"
            resume_header = (
                json.loads(args.resume_header.read_text()) if args.resume_header else None
            )
            command = graph_command(
                study,
                condition=args.condition,
                seed=args.seed,
                run=name,
                commit=commit,
                recovery_name=args.recovery_config,
                output_run=output_run,
                resume_step=resume_header["step"] if resume_header is not None else None,
            )
            outer = guarded_command(
                command,
                code_rel=f"{root}/code/{commit}",
                host_python=load_prompt_path_7b_smoke_config(study.smoke_config).host_python,
                run_rel=f"{root}/runs/{name}",
                container=f"evalaware-train-{name}",
                role="trainer",
                remaining_seconds=args.wall_seconds,
                config=operational,
            )
        else:
            if any(
                x is not None
                for x in (
                    args.durable_job,
                    args.submission_lock,
                    args.recovery_resources,
                    args.resume_header,
                    args.failure_inspection,
                )
            ):
                raise SystemExit("full recovery config required for durable options")
            command = graph_command(
                study, condition=args.condition, seed=args.seed, run=name, commit=commit
            )
            outer = supervise(
                study,
                command,
                kind="train",
                run=name,
                commit=commit,
                wall_seconds=args.wall_seconds,
            )
        conf = load_trainable_arms_config(graph.arms_config)
        cap = load_capability_config(study.capability_config)
        inputs = {
            "code_archive": commit,
            "conversations_sha256": graph.conversations_sha256,
            "eval_items_sha256": cap.heldout_nll["file_sha256"],
            "template_sha256": conf.identity["a1_template_sha256"],
            "study": study.id,
        }

        def submit():
            return start_run(
                acc,
                name=name,
                run_rel=f"{root}/runs/{name}",
                command=command,
                image_id=spark.images["trainer"]["image_id"],
                inputs=inputs,
                receipts=args.receipts,
                commit=commit,
                code_rel=f"{root}/code/{commit}",
                supervised_command=outer,
                extra_memory_bytes=operational.state_bytes if durable is not None else 0,
            )

        if durable is None:
            return submit()
        import fcntl

        if args.submission_lock is None:
            raise SystemExit("exclusive coordinator lock required for durable submission")
        with args.submission_lock.open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            current = DurableJob(args.durable_job, operational)
            if current.state != durable.state:
                raise SystemExit("durable journal changed before lock acquisition; poll only")
            return durable.submit(
                name,
                outer,
                submit,
                resource_receipt=json.loads(args.recovery_resources.read_text()),
                resume_header=resume_header,
                inspected_failure=json.loads(args.failure_inspection.read_text())
                if args.failure_inspection
                else None,
            )

    commit = sr.resolve_commit(getattr(args, "commit", None) or getattr(args, "code", None))
    code_rel = f"{root}/code/{commit}"
    arms_conf = load_trainable_arms_config(getattr(args, "config", "arms-wildchat"))
    arms_rel = f"{root}/arms/{arms_conf.id}"
    cap_rel = f"{root}/capability"
    template_sha = arms_conf.identity["a1_template_sha256"]

    if args.cmd == "stage":
        archive = sr.code_archive(commit)
        acc.put_bytes(archive, f"{root}/code/{commit}.tar.gz")
        print(acc.run(sr.unpack_script(f"{root}/code/{commit}.tar.gz", code_rel)).check().stdout)
        if not args.template_only:
            manifest = json.loads((sa.arms_dir(arms_conf) / "manifest.json").read_text())
            for arm, spec in staged_arms(manifest, args.arms).items():
                data = (sa.arms_dir(arms_conf) / spec["path"]).read_bytes()
                if (
                    acc.put_bytes(data, f"{arms_rel}/{spec['path']}", timeout_s=3600)
                    != spec["sha256"]
                ):
                    raise SystemExit(f"{arm}: uploaded digest differs from the manifest")
                print(f"staged {arm} ({len(data)} bytes)")
        template, _ = sa.a1_template(arms_conf)
        acc.put_bytes(template.encode(), f"{arms_rel}/a1-template.jinja")
        print(f"staged code {commit[:12]} and the A1 template")
        return 0

    if args.cmd == "build-eval-image":
        ev = spark.images["eval"]
        df = Path(ev["dockerfile"]).read_bytes()
        if hashlib.sha256(df).hexdigest() != ev["dockerfile_sha256"]:
            raise SystemExit("the eval Dockerfile differs from its pin")
        acc.put_bytes(df, f"{root}/eval/eval.Dockerfile")
        script = sr.eval_image_build_script(
            f"{root}/eval/eval.Dockerfile", ev["tag"], spark.images["trainer"]["image_id"]
        )
        start = dt.datetime.now(dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
        out = acc.run(script, timeout_s=3600).check().stdout
        print(out)
        if args.record is not None:
            write_once(
                args.record,
                {
                    "spark": spark.id, "command": "build-eval-image", "start": start,
                    "end": dt.datetime.now(dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "dockerfile_sha256": ev["dockerfile_sha256"],
                    "trainer_image_id": spark.images["trainer"]["image_id"], "output": out,
                },
            )  # fmt: skip
        return 0

    if args.cmd == "stage-capability":
        if args.verify_only:
            from evalaware.evals.capability import verify_staged_inputs

            conf = load_capability_config(args.verify_only)
            local_root = DATA_DIR / "processed" / "capability"
            print(json.dumps(verify_staged_inputs(acc, conf, local_root, cap_rel), indent=2))
            return 0
        buf = io.BytesIO()
        with tarfile.open(fileobj=buf, mode="w:gz") as tar:
            tar.add(DATA_DIR / "processed" / "capability", arcname=".")
        if not remote_exists(acc, f"{cap_rel}/datasets/manifest.json"):
            acc.put_bytes(buf.getvalue(), f"{root}/capability.tar.gz", timeout_s=3600)
            print(acc.run(sr.unpack_script(f"{root}/capability.tar.gz", cap_rel)).check().stdout)
            return 0
        # staged before: upload only files an S5 cleanup removed (never replace a different one)
        local_root = DATA_DIR / "processed" / "capability"
        for path in sorted(p for p in local_root.rglob("*") if p.is_file()):
            rel = f"{cap_rel}/{path.relative_to(local_root).as_posix()}"
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            if remote_exists(acc, rel):
                if remote_sha256(acc, rel) != digest:
                    raise SystemExit(f"{rel} differs from its local copy: not replaced")
                continue
            if acc.put_bytes(path.read_bytes(), rel, timeout_s=3600) != digest:
                raise SystemExit(f"{rel}: uploaded digest differs")
            print(f"restaged {path.relative_to(local_root).as_posix()}")
        return 0

    if args.cmd == "cleanup":
        return cleanup(acc, args, arms_conf, root, arms_rel, cap_rel)

    inputs = {"code_archive": commit, "a1_template_sha256": template_sha}
    if args.cmd == "parity":
        name = "parity-tiny-instrumented" if args.instrumentation else "parity-tiny"
        run_rel = f"{root}/runs/{name}"
        image = spark.images["trainer"]["image_id"]
        command = sr.trainer_command(
            spark, code_rel=code_rel, arms_rel=arms_rel, run_rel=run_rel,
            container=f"evalaware-train-{name}", script="scripts/smoke_sft_trainer.py",
            script_args=["--out", "/out/result/smoke.json", "--device", "cuda",
                         "--template-file", "/arms/a1-template.jinja",
                         *(["--instrumentation"] if args.instrumentation else [])],
        )  # fmt: skip
        return start_run(
            acc, name=name, run_rel=run_rel, command=command, image_id=image, inputs=inputs,
            receipts=args.receipts, commit=commit, code_rel=code_rel,
        )  # fmt: skip

    if args.cmd == "launch":
        if args.seed in arms_conf.seeds and not args.released:
            raise SystemExit("a primary seed needs the owner's training release (--released)")
        if args.seed not in [*arms_conf.seeds, arms_conf.smoke_seed]:
            raise SystemExit("the seed is neither primary nor the smoke seed")
        if args.lora_r is not None and args.seed != arms_conf.smoke_seed:
            raise SystemExit("a rank override is for the smoke seed only (ADR-0025 R7)")
        spec = json.loads((sa.arms_dir(arms_conf) / "manifest.json").read_text())["arms"][args.arm]
        name = sr.run_name(args.arm, args.seed, args.tag)
        run_rel = f"{root}/runs/{name}"
        rec = load_sft_run_logging_config()
        eval_items = None
        if int(rec.eval["n"]) > 0:  # held-out curve items, staged by stage-capability
            folder = DATA_DIR / "processed" / "capability" / str(rec.eval["items"])
            m = json.loads((folder / "manifest.json").read_text())
            eval_items = (f"/cap/{rec.eval['items']}/{m['file']}", m["sha256"])
            inputs["eval_items_sha256"] = m["sha256"]
        command = sr.training_launch_command(
            spark, name=name, config_id=arms_conf.id, arm=args.arm, seed=args.seed,
            conversations_path=f"/arms/{spec['path']}", conversations_sha256=spec["sha256"],
            commit=commit, control_rows=args.control_rows, eval_items=eval_items,
            stop_after=args.stop_after, lora_r=args.lora_r,
        )  # fmt: skip
        inputs["conversations_sha256"] = spec["sha256"]
        if args.lora_r is not None:
            inputs["lora_r"] = str(args.lora_r)
        inputs["logging"] = rec.id
        return start_run(
            acc, name=name, run_rel=run_rel, command=command,
            image_id=spark.images["trainer"]["image_id"], inputs=inputs,
            receipts=args.receipts, commit=commit, code_rel=code_rel,
        )  # fmt: skip

    if args.cmd == "capability":
        if (args.study is None) != (args.wall_seconds is None):
            raise SystemExit("study supervision requires a study and wall cap together")
        if args.capability_config is None and args.max_seconds is not None:
            raise SystemExit("--max-seconds requires a named capability config")
        if args.capability_config is not None and (
            args.study is not None or args.max_seconds is None or args.max_seconds <= 0
        ):
            raise SystemExit("named capability requires a positive wall limit and no --study")
        conf = load_capability_config(args.capability_config or "capability")
        if args.capability_config is not None:
            if conf.id != args.capability_config or "snapshot_sha256" not in conf.model:
                raise SystemExit("named capability requires a matching config id and snapshot pins")
            if args.max_seconds > conf.wall_seconds[args.what]:
                raise SystemExit("capability wall limit exceeds the configured job allowance")
            inputs.update(capability_config=conf.id, wall_seconds=str(args.max_seconds))
        ev = spark.images.get("eval")
        if args.what == "nll" and (ev is None or ev.get("nll") is False):
            # NLL needs no lm-eval (run_capability); on the second Spark it keeps EXP-019's
            # trainer image (`images.eval.nll: false`, ADR-0021 addendum of 2026-10-13)
            image = spark.images["trainer"]["image_id"]
        elif ev is None:
            raise SystemExit(f"{spark.id} has no eval image: only --what nll runs there")
        else:
            image = ev["image_id"]
        if image is None:
            raise SystemExit(f"pin the image id in {spark.id}.yaml before capability runs")
        inputs["datasets_manifest_sha256"] = conf.datasets["manifest_sha256"]
        if args.checkpoint is not None and (
            args.run is None or not re.fullmatch(r"step-\d{4}", args.checkpoint)
        ):
            raise SystemExit("--checkpoint needs --run and a name like step-0015")
        if args.checkpoint is not None and not sr.is_smoke_run(args.run, arms_conf.smoke_seed):
            raise SystemExit("--checkpoint is for the smoke seed's run only (review F4)")
        if args.run is not None:
            sub = "adapter" if args.checkpoint is None else f"checkpoints/{args.checkpoint}"
            weights = f"{root}/runs/{args.run}/result/{sub}/adapter_model.safetensors"
            inputs["adapter_sha256"] = remote_sha256(acc, weights)
            if args.checkpoint is not None:
                inputs["adapter_checkpoint"] = args.checkpoint
        items = None
        if args.what == "nll":
            input_id = conf.heldout_nll.get("input_id", conf.id)
            m = json.loads(
                (DATA_DIR / "processed" / "capability" / input_id / "manifest.json").read_text()
            )
            if (
                args.capability_config is not None
                and m["sha256"] != conf.heldout_nll["file_sha256"]
            ):
                raise SystemExit("held-out manifest differs from capability file pin")
            items = (f"/cap/{input_id}/{m['file']}", m["sha256"])
            inputs["heldout_nll_sha256"] = m["sha256"]
        name = sr.capability_run_name(args.what, args.run, args.tag)
        run_rel = f"{root}/runs/{name}"
        command = sr.capability_command(
            spark, name=name, image_id=image, commit=commit, config_id=arms_conf.id,
            what=args.what, train_run=args.run, items=items, checkpoint=args.checkpoint,
            limit=args.limit, capability_config=args.capability_config,
        )  # fmt: skip
        if (
            args.what == "nll"
            and args.run is not None
            and args.checkpoint is None
            and args.capability_config is None
        ):
            built = sr.nll_capability_command(
                spark, name=name, image_id=image, commit=commit, config_id=arms_conf.id,
                train_run=args.run, items_path=items[0], items_sha256=items[1],
            )  # fmt: skip
            if built != command:
                raise SystemExit("internal: the NLL command differs from its builder")
        outer = None
        if args.max_seconds is not None:
            outer = sr.capability_supervisor(
                command, run=name, seconds=args.max_seconds, code_rel=code_rel
            )
        if args.study is not None:
            from evalaware.sft.prompt_path_training import supervise
            from evalaware.utils.config import (
                load_prompt_path_config,
                load_prompt_path_study_config,
            )

            study = load_prompt_path_study_config(args.study)
            graph = load_prompt_path_config(study.graph_config)
            if (
                study.spark != args.spark
                or graph.arms_config != args.config
                or args.limit is not None
            ):
                raise SystemExit("supervised study requires its full fixed platform/source panel")
            if args.checkpoint is not None:
                raise SystemExit("no selected intermediate endpoint in the study")
            outer = supervise(
                study,
                command,
                kind=args.what,
                run=name,
                commit=commit,
                wall_seconds=args.wall_seconds,
                recovery_name=args.watchdog_config,
            )
        return start_run(
            acc, name=name, run_rel=run_rel, command=command, image_id=image, inputs=inputs,
            receipts=args.receipts, commit=commit, code_rel=code_rel, what=args.what,
            supervised_command=outer,
        )  # fmt: skip

    run_rel = f"{root}/runs/{args.run}"
    if args.cmd == "progress":
        out = acc.read(sr.progress_script(run_rel, f"evalaware-train-{args.run}")).check().stdout
        print(json.dumps(sr.parse_progress(out), indent=1))
        return 0

    if args.cmd == "fetch":
        present = acc.run(sr.list_script(run_rel)).check().stdout.split()
        names = (
            list(args.files) if args.files else [*RUN_FILES, *(f"result/{n}" for n in RESULT_FILES)]
        )
        if args.watchdog:
            names.append("watchdog.jsonl")
        if args.adapter:
            names += [f"result/{n}" for n in ADAPTER_FILES]
        if args.checkpoints:
            names += [p for p in present if p.startswith("result/checkpoints/")]
        if args.lm_eval:
            names += [p for p in present if p.startswith("result/lm_eval/")]
            if "result/generation-smoke.json" in present:
                names.append("result/generation-smoke.json")
        missing = [n for n in names if n not in present]
        if missing:
            print(f"not present (skipped): {missing}")
        names = [n for n in names if n in present]
        print(json.dumps(sr.fetch_run(acc, run_rel, names, args.dest), indent=1))
        if args.adapter:
            print(f"adapter matches run.json: {sr.check_fetched_adapter(args.dest)}")
        return 0
    return 2


def cli() -> int:
    """`main` with a transport failure (`SparkUnreachableError`) mapped to TRANSPORT_EXIT (75),
    distinct from every other outcome."""
    try:
        return main()
    except SparkUnreachableError:
        print("spark unreachable (transport failure)")
        return TRANSPORT_EXIT


if __name__ == "__main__":
    sys.exit(cli())
