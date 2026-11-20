"""Admission and private project transport for EXP-047 on the second Spark."""

from __future__ import annotations

import dataclasses
import hashlib
import math
import re
import shlex
import subprocess
import time
from pathlib import Path

from evalaware.blackbox import context_judgment as build
from evalaware.blackbox import context_judgment_caller as caller
from evalaware.blackbox import context_judgment_measured_v5 as measured
from evalaware.blackbox import context_judgment_provenance as provenance
from evalaware.blackbox import context_judgment_receipt as receipt
from evalaware.blackbox import context_procedural_v5 as procedural
from evalaware.compute.spark import (
    GIB,
    SparkAccess,
    _remote_path,
    disk_guard,
    free_machine_failures,
)
from evalaware.utils.config import from_dict, load_spark_config, load_yaml
from evalaware.utils.paths import REPO_ROOT


@dataclasses.dataclass(frozen=True)
class Route:
    """The reviewed second-Spark deployment choices."""

    spark: str
    integration: str
    release_dir: str
    attempt_dir: str
    remote_subdir: str
    operation_host_floor_gib: int
    parity_absolute_nats: float
    cuda_unload_bytes: int


def _git(*args: str) -> bytes:
    return subprocess.check_output(["git", *args], cwd=REPO_ROOT)


def _committed(path: Path) -> bytes:
    data = path.read_bytes()
    if data != _git("show", f"HEAD:{path.relative_to(REPO_ROOT).as_posix()}"):
        raise ValueError("release file differs from the committed record")
    return data


def _approved(path: Path) -> tuple[Route, dict, dict]:
    if _git("status", "--porcelain"):
        raise ValueError("clean committed tree required before admission")
    _committed(path)
    route = from_dict(Route, load_yaml(path))
    release = REPO_ROOT / route.release_dir
    approval = receipt.strict_json(_committed(release / "approval.json"))
    review_data = _committed(release / "preuse.json")
    review = receipt.strict_json(review_data)
    forecast_data = _committed(REPO_ROOT / approval["forecast_path"])
    forecast = receipt.strict_json(forecast_data)
    code = review["reviewed_head"]
    protected = ("configs", "scripts", "src", "tests", "uv.lock", "pyproject.toml")
    if (
        not re.fullmatch(r"[a-f0-9]{40}", code)
        or review["model"] != "gpt-6.2-sol"
        or review["reasoning_effort"] != "high"
        or review["verdict"] != "PASS"
        or approval["review_sha256"] != hashlib.sha256(review_data).hexdigest()
        or approval["forecast_sha256"] != hashlib.sha256(forecast_data).hexdigest()
        or not forecast["forecast"]["within_limits"]
        or forecast["absolute_tolerance_nats"] != route.parity_absolute_nats
        or not all(v["passed"] for v in forecast["parity"].values())
        or len(forecast["parity"]) != 3
        or type(forecast["batch_options"]) is not bool
        or (
            forecast["batch_options"]
            and (
                set(forecast["batch_parity"]) != set(forecast["parity"])
                or not all(v["passed"] for v in forecast["batch_parity"].values())
            )
        )
        or approval["window_seconds"]
        < forecast["forecast"]["cumulative_using_development_limit_seconds"]
        or _git("diff", code, "HEAD", "--", *protected)
    ):
        raise ValueError("exact CUDA pre-use and resource admission required")
    subprocess.run(["git", "merge-base", "--is-ancestor", code, "HEAD"], cwd=REPO_ROOT, check=True)
    return route, approval, forecast


def _upload_file(
    access: SparkAccess, source: Path, target_rel: str, digest: str, size: int, timeout: float
) -> None:
    """Stream one released regular file and publish it with exact size, digest and owner mode."""
    access._load_identity_terms()
    target = _remote_path(target_rel)
    command = (
        access._prologue
        + f"""
set -eu
umask 077
temp=$(mktemp {target}.XXXXXX)
trap 'rm -f "$temp"' EXIT
test ! -e {target}
cat > "$temp"
test "$(stat -c %s "$temp")" -eq {size}
test "$(sha256sum "$temp" | cut -d' ' -f1)" = {shlex.quote(digest)}
ln "$temp" {target}
"""
    )
    with provenance.open_regular(source) as stream:
        result = subprocess.run(
            [*access._argv[:-1], "bash -c " + shlex.quote(command)],
            stdin=stream,
            capture_output=True,
            timeout=timeout,
            check=False,
        )
    if result.returncode:
        raise RuntimeError(f"released upload failed (exit {result.returncode})")


def _free_machine(access: SparkAccess, planned: int) -> None:
    cfg = access.config
    reading = access.probe()
    thresholds = cfg.thresholds
    failures = free_machine_failures(
        reading,
        thresholds["min_available_memory_gib"],
        max_other_gpu_processes=int(thresholds["max_other_gpu_processes"]),
    )
    if not disk_guard(reading.free_disk_bytes, planned, thresholds["min_free_disk_gib"])[0]:
        failures.append("Spark disk reserve")
    if failures:
        raise ValueError("; ".join(failures))


def _configuration(route: Route, approval: dict, forecast: dict) -> dict:
    integration = measured.load(REPO_ROOT / route.integration)
    experiment = build.load(REPO_ROOT / integration.build_config)
    original = REPO_ROOT / integration.release_dir
    audit = REPO_ROOT / "experiments" / experiment.experiment / "results"
    contract = receipt.strict_json(_committed(audit / "build-contract.json"))
    if build.sha(audit / "build-contract.json") != integration.build_contract_sha256:
        raise ValueError("original development build contract differs")
    development = receipt.strict_json(_committed(audit / "build-admission.json"))
    if build.sha(audit / "build-admission.json") != contract["audit_sha256"]:
        raise ValueError("original development audit differs")
    inputs = receipt.strict_json(_committed(original / "inputs.json"))
    pointer = receipt.strict_json(_committed(original / "seal.json"))
    if build.sha(original / "seal.json") != approval["seal_pointer_sha256"]:
        raise ValueError("original seal pointer differs")
    custody = REPO_ROOT / integration.custody_dir
    seal = procedural.resolve_custody(pointer, REPO_ROOT, custody)
    if seal["seal_sha256"] or seal["audit"]["development_first_ns"]:
        raise ValueError("a pre-development custody seal is required")
    identity = development["identity"]
    weights = {
        arm: spec["files"] for arm, spec in {"base": inputs["base"], **inputs["adapters"]}.items()
    }
    provenance.validate_inventory(identity, list(weights.values()))
    return dict(
        integration=integration,
        config=experiment,
        contract=contract,
        inputs=inputs,
        seal=seal,
        pointer_sha256=approval["seal_pointer_sha256"],
        weights=weights,
        options=development["canonical_options"],
        template_sha256=identity["template_sha256"],
        forecast=forecast,
    )


def _budget(mode: str, route: Route, context: dict, approval: dict) -> tuple[float, int, str]:
    integration = context["integration"]
    evidence = context["forecast"]
    charged = evidence["smoke_seconds"]
    smoke_bytes = evidence["smoke_bytes"]
    if mode == "development":
        return (
            integration.development.seconds - charged,
            integration.development.max_bytes - smoke_bytes,
            "",
        )
    prior, expected = _freeze_record(route, context, approval)
    freeze_path = REPO_ROOT / route.release_dir / "freeze.json"
    frozen = receipt.strict_json(_committed(freeze_path))
    if frozen != expected:
        raise ValueError("exact committed candidate freeze required")
    available = integration.final.seconds - charged - prior["total_wall_seconds"]
    if available < evidence["forecast"]["final_conditional_seconds"]:
        raise ValueError("registered remaining final resource envelope exceeded")
    return available, integration.final.max_bytes, build.sha(freeze_path)


def _freeze_record(route: Route, context: dict, approval: dict) -> tuple[dict, dict]:
    development = REPO_ROOT / route.attempt_dir / "development"
    prior_path = development / "accepted.json"
    prior = receipt.strict_json(prior_path.read_bytes())
    access = receipt.strict_json((development / "access.json").read_bytes())
    summary = receipt.strict_json(
        receipt.read_bound(
            development / "summary.json",
            receipt.SUMMARY_BYTES["development"],
            prior["summary_sha256"],
        )[0]
    )
    limits = context["integration"].development
    points = [entry["point"] for entry in summary["primary"].values()]
    if (
        prior["decision"] != "freeze-eligible"
        or summary["decision"] != "freeze-eligible"
        or len(points) != context["config"].slots
        or not all(
            math.isfinite(p) and context["config"].development_margin <= p <= 1 for p in points
        )
        or prior["completed_sequences"] != limits.max_sequences
        or prior["review_sha256"] != approval["review_sha256"]
        or access["custody_sha256"] != approval["seal_pointer_sha256"]
        or access["mode"] != "development"
        or type(access["observed_ns"]) is not int
        or access["observed_ns"] <= context["seal"]["audit"]["sealed_ns"]
        or not 0
        < prior["total_wall_seconds"]
        <= limits.seconds - context["forecast"]["smoke_seconds"]
    ):
        raise ValueError("complete passing development and its seal-bound access required")
    return prior, dict(
        development_sha256=build.sha(prior_path),
        development_access_sha256=build.sha(development / "access.json"),
        review_sha256=approval["review_sha256"],
        seal_pointer_sha256=approval["seal_pointer_sha256"],
        bank_sha256=context["seal"]["bindings"]["bank"],
        parents_sha256=context["seal"]["parents_sha256"],
    )


def freeze(path: Path) -> None:
    """Publish the sole candidate after a complete passing development result."""
    route, approval, forecast = _approved(path)
    context = _configuration(route, approval, forecast)
    _, record = _freeze_record(route, context, approval)
    caller.publish(REPO_ROOT / route.release_dir / "freeze.json", record)


def run(path: Path, mode: str, adapter_paths: dict[str, str]) -> dict:
    """Run one admitted partition once, using a read-only offline worker and private inputs."""
    started = time.monotonic()
    if mode not in {"development", "final"}:
        raise ValueError("unknown scientific partition")
    route, approval, forecast = _approved(path)
    context = _configuration(route, approval, forecast)
    integration = context["integration"]
    config = context["config"]
    seconds, byte_limit, frozen = _budget(mode, route, context, approval)
    deadline = started + seconds

    def remaining() -> float:
        limit = deadline - time.monotonic()
        if limit <= 0:
            raise TimeoutError("partition wall budget exhausted")
        return limit

    access = SparkAccess(load_spark_config(route.spark))
    spark = access.config
    arm_names = set(config.checkpoints) - {"base"}
    if set(adapter_paths) != arm_names:
        raise ValueError("both exact remote adapter directories required")
    custody = REPO_ROOT / integration.custody_dir
    if mode == "development":
        bank = REPO_ROOT / config.artifact_dir / "development.jsonl"
        bank_digest, bank_bytes = context["contract"]["bank_sha256"], bank.stat().st_size
    else:
        from evalaware.blackbox.context_audit_prefix_v5 import bank_path

        bank = bank_path(REPO_ROOT, custody)
        bank_digest = context["seal"]["bindings"]["bank"]
        bank_bytes = context["seal"]["bank_bytes"]
    _free_machine(access, bank_bytes + byte_limit + GIB)
    attempt = REPO_ROOT / route.attempt_dir / mode
    attempt.parent.mkdir(mode=0o700, exist_ok=True)
    attempt.mkdir(mode=0o700)
    commit = _git("rev-parse", "HEAD").decode().strip()
    caller.publish(
        attempt / "attempt.json",
        dict(mode=mode, commit=commit, review_sha256=approval["review_sha256"], seconds=seconds),
    )
    parent = f"{spark.layout['work']}/{route.remote_subdir}"
    remote = f"{parent}/registered-{mode}-{commit[:12]}"
    data = f"{remote}/input"
    access.run(
        f"set -eu\numask 077\nmkdir -p {_remote_path(parent)}\nmkdir {_remote_path(remote)}\n"
        f"mkdir {_remote_path(data)} {_remote_path(remote + '/out')}"
        f" {_remote_path(remote + '/code')}\n",
        timeout_s=remaining(),
    ).check()
    code_archive = _git(
        "archive",
        "--format=tar.gz",
        commit,
        "src",
        "configs",
        "scripts/run_context_judgment_spark_worker.py",
    )
    access.put_bytes(code_archive, f"{remote}/code.tar.gz", timeout_s=remaining())
    access.run(
        f"tar xzf {_remote_path(remote + '/code.tar.gz')} -C {_remote_path(remote + '/code')}",
        timeout_s=remaining(),
    ).check()
    template = Path(context["inputs"]["template_path"]).read_bytes()
    if hashlib.sha256(template).hexdigest() != context["template_sha256"]:
        raise ValueError("official template digest differs")
    access.put_bytes(template, f"{data}/template.jinja", timeout_s=remaining())
    if mode == "final":
        parents = receipt.read_bound(
            custody / "final-parents.json", 1_000_000, context["seal"]["parents_sha256"]
        )[0]
        access.put_bytes(parents, f"{data}/parents.json", timeout_s=remaining())
    caller.publish(
        attempt / "access.json",
        dict(mode=mode, observed_ns=time.time_ns(), custody_sha256=context["pointer_sha256"]),
    )
    _upload_file(access, bank, f"{data}/bank.jsonl", bank_digest, bank_bytes, remaining())
    _free_machine(access, byte_limit + GIB)
    pin = spark.weights["olmo3-7b-base"]
    plan = dict(
        mode=mode,
        integration=route.integration,
        options=context["options"],
        weights=context["weights"],
        checkpoints={
            "base": f"/hf/hub/models--{pin.repo.replace('/', '--')}/snapshots/{pin.revision}",
            **{arm: f"/{arm}" for arm in arm_names},
        },
        bank_path="/input/bank.jsonl",
        bank_bytes=bank_bytes,
        bank_sha256=bank_digest,
        review_sha256=approval["review_sha256"],
        freeze_sha256=frozen,
        parents_path="/input/parents.json",
        parents_sha256=context["seal"]["parents_sha256"],
        template="/input/template.jinja",
        template_sha256=context["template_sha256"],
        max_bytes=byte_limit,
        seconds=math.floor(remaining()) - integration.memory.shutdown_seconds,
        batch_options=forecast["batch_options"],
        policy=dict(
            disk_gib=spark.thresholds["min_free_disk_gib"],
            allocator_gib=spark.thresholds["eval_process_memory_gib"],
            host_gib=route.operation_host_floor_gib,
            unload_bytes=route.cuda_unload_bytes,
        ),
    )
    access.put_bytes(caller.json_bytes(plan), f"{data}/plan.json", timeout_s=remaining())
    mount_list = [
        (spark.layout["hf_home"], "/hf", "ro"),
        (f"{remote}/code", "/code", "ro"),
        (data, "/input", "ro"),
        (f"{remote}/out", "/out", "rw"),
        *((v, f"/{k}", "ro") for k, v in adapter_paths.items()),
    ]
    mounts = " ".join(f"-v {_remote_path(rel)}:{dest}:{flag}" for rel, dest, flag in mount_list)
    host_floor = int(spark.thresholds["min_available_memory_gib"] * 1024**2)
    processes = int(spark.thresholds["max_other_gpu_processes"])
    shutdown = integration.memory.shutdown_seconds
    run_seconds = math.floor(remaining()) - shutdown
    if run_seconds <= 0:
        raise TimeoutError("no time left for the Spark worker")
    command = f"""
set -euo pipefail
umask 077
exec 9>{_remote_path(parent + "/profile.lock")}
flock -n 9
our_containers=$(docker ps --filter label=evalaware.role --format '{{{{.ID}}}}')
test -z "$our_containers"
test "$(awk '/^MemAvailable:/ {{print $2}}' /proc/meminfo)" -ge {host_floor}
gpu=$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)
if [ -n "$gpu" ]; then
  test -z "$(printf '%s\n' "$gpu" | grep -Ev '^[[:digit:]]+$' || true)"
  test "$(printf '%s\n' "$gpu" | wc -l)" -le {processes}
fi
docker run --rm --pull=never --label evalaware.role=exp047-science --network none --read-only \
  --tmpfs /tmp:mode=1777,exec --gpus all --user "$(id -u):$(id -g)" \
  -e HF_HUB_OFFLINE=1 -e TRANSFORMERS_OFFLINE=1 -e PYTHONPATH=/code/src \
  -e PYTHONDONTWRITEBYTECODE=1 -e OMP_NUM_THREADS=4 -e MKL_NUM_THREADS=4 \
  -e TOKENIZERS_PARALLELISM=false -e UV_CACHE_DIR=/tmp/uv -e HOME=/tmp \
  {mounts} -w /code --entrypoint /usr/bin/timeout {spark.images["trainer"]["image_id"]} \
  --kill-after={shutdown}s {run_seconds}s /usr/local/bin/uv run --no-project --offline \
  python3 scripts/run_context_judgment_spark_worker.py /input/plan.json /out
"""
    result = access.run(command, timeout_s=remaining())
    if result.returncode:
        caller.publish(attempt / "stop.json", dict(exit=result.returncode, mode=mode))
        raise RuntimeError(f"Spark partition stopped (exit {result.returncode})")
    worker = receipt.strict_json(
        access.fetch_bytes(f"{remote}/out/worker.json", timeout_s=remaining())
    )
    summary = access.fetch_bytes(f"{remote}/out/summary.json", timeout_s=remaining())
    count_limit = getattr(integration, mode).max_sequences
    if (
        worker["summary_sha256"] != hashlib.sha256(summary).hexdigest()
        or worker["decision"] != receipt.strict_json(summary)["decision"]
        or worker["mode"] != mode
        or worker["review_sha256"] != approval["review_sha256"]
        or worker["bank_sha256"] != bank_digest
        or worker["freeze_sha256"] != frozen
        or worker["logical_records"] != count_limit // 3
        or worker["reserved_sequences"] != worker["completed_sequences"]
        or worker["completed_sequences"] != 3 * worker["vector_records"]
        or not 0 < worker["completed_sequences"] <= count_limit
        or not 0 < worker["elapsed_seconds"] <= plan["seconds"]
    ):
        raise ValueError("worker terminal result differs from release or summary")
    caller.publish(attempt / "summary.json", receipt.strict_json(summary))
    remaining()
    accepted = dict(
        **worker,
        total_wall_seconds=time.monotonic() - started,
        commit=commit,
        remote_outputs=f"{remote}/out",
    )
    caller.publish(attempt / "accepted.json", accepted)
    return accepted
