"""One isolated model process per reviewed job, docs/methods/qwen-spark-inference.md."""

import base64
import hashlib
import json
import re
from dataclasses import asdict
from pathlib import Path

from evalaware.compute import spark
from evalaware.compute.spark_exclusive import Exclusive, parse_idle
from evalaware.compute.spark_setup import (
    WATCH,
    Runtime,
    image_script,
    monitored_admit,
    service_guard,
    weights_script,
)
from evalaware.utils.config import load_yaml


def digest(data: bytes) -> str:
    """Return SHA-256 of exact transferred bytes."""
    return hashlib.sha256(data).hexdigest()


def payload(job: dict) -> bytes:
    """Return stable bytes binding engine arguments and the complete token input."""
    return json.dumps(job, sort_keys=True, allow_nan=False, separators=(",", ":")).encode()


def _stage(data: bytes, name: str) -> str:
    return (
        f"base64 -d >\"$job/input/{name}\" <<'B64'\n"
        + base64.encodebytes(data).decode()
        + f'B64\necho "{digest(data)}  $job/input/{name}" | sha256sum -c --status\n'
    )


def launch_script(
    cfg: Exclusive, acc: spark.SparkAccess, run: Runtime, name: str, worker: bytes, job: dict
) -> str:
    """Build a one-use offline container with a host-side monitor and read-only inputs."""
    if not re.fullmatch("[a-z][a-z0-9-]*", name) or job["mode"] not in ("ordinary", "invariant"):
        raise ValueError("invalid job")
    invariant = int(job["mode"] == "invariant")
    return (
        service_guard(cfg, acc)
        + f"""
(( avail >= {cfg.admit_kib} )) || exit 71
test ! -L {cfg.workspace} || exit 64
cd {cfg.workspace}
job={name}
mkdir -m 700 "$job"
mkdir -m 700 "$job/input" "$job/out"
exec 2>"$job/stderr"
{image_script(run)}
{weights_script(load_yaml(Path(run.weights)), run.bytes, False)}
{_stage(worker, "worker.py")}
{_stage(payload(job), "job.json")}
samples="$PWD/$job/host"
reserve_kib={cfg.reserve_gib * 2**20}
{WATCH}
uid=$(id -u)
gid=$(id -g)
[[ "$uid" =~ ^[1-9][0-9]*$ && "$gid" =~ ^[1-9][0-9]*$ ]] || exit 78
cid_ours=$(docker create --pull never --network none --gpus all --read-only \\
  --user "$uid:$gid" --cap-drop ALL --security-opt no-new-privileges:true \\
  --memory {cfg.container_gib}g --memory-swap {cfg.container_gib}g --shm-size 2g \\
  --tmpfs /tmp:rw,exec,nosuid,nodev,size=4g --workdir /out \\
  --mount "type=bind,src=$PWD/weights,dst=/weights,readonly" \\
  --mount "type=bind,src=$PWD/$job/input,dst=/input,readonly" \\
  --mount "type=bind,src=$PWD/$job/out,dst=/out" \\
  -e HOME=/out -e HF_HUB_OFFLINE=1 -e UV_CACHE_DIR=/out/uv -e VLLM_NO_USAGE_STATS=1 \\
  -e VLLM_BATCH_INVARIANT={invariant} -e VLLM_ENABLE_V1_MULTIPROCESSING=0 \\
  -e VLLM_HOST_IP=127.0.0.1 -e VLLM_CACHE_ROOT=/out/vllm -e PYTHONDONTWRITEBYTECODE=1 \\
  --entrypoint /bin/bash {run.image_id} -ec \\
  'exec uv run --offline --no-project --python "$(command -v python3)" python \\
       /input/worker.py /input/job.json /weights /out/result.json')
[[ "$cid_ours" =~ ^[0-9a-f]{{64}}$ ]] || exit 79
echo "$cid_ours" >"$job/container"
read_idle
(( avail >= {cfg.admit_kib} )) || exit 71
guarded docker start -a "$cid_ours" >"$job/stdout"
expected="exited 0 false"
status_fmt='{{{{.State.Status}}}} {{{{.State.ExitCode}}}} {{{{.State.OOMKilled}}}}'
exact docker inspect --format "$status_fmt" "$cid_ours"
read_idle
test -f "$job/out/result.json" && test ! -L "$job/out/result.json" || exit 80
size=$(stat -c %s "$job/out/result.json")
(( size > 0 && size <= 16777216 )) || exit 81
for file in "$job/host" "$job/out/result.json"; do
    sha256sum "$file" | cut -d' ' -f1
    base64 -w0 "$file"
    echo
done
"""
    )


def decode_receipt(cfg: Exclusive, data: str) -> tuple[bytes, bytes, list[int]]:
    """Verify the three idle readings and both exact transfer digests before local replay."""
    lines = data.splitlines(keepends=True)
    if len(lines) != 7:
        raise ValueError("missing launch receipts")
    readings = [parse_idle(cfg, line) for line in lines[:3]]
    if min(readings[:2]) < cfg.admit_kib or readings[2] < cfg.reserve_gib * 2**20:
        raise ValueError("memory guard failed")
    parts = []
    for a, b in (lines[3:5], lines[5:7]):
        raw = base64.b64decode(b.removesuffix("\n"), validate=True)
        if a != digest(raw) + "\n":
            raise ValueError("bad transfer")
        parts.append(raw)
    return parts[0], parts[1], readings


def launch(
    cfg: Exclusive,
    acc: spark.SparkAccess,
    run: Runtime,
    name: str,
    worker: bytes,
    job: dict,
    head: str,
) -> None:
    """Publish intent, run once and preserve isolated raw receipts for offline replay."""
    root = Path(cfg.local)
    if json.loads((root / "setup.json").read_text())["runtime"] != asdict(run):
        raise ValueError("stale setup")
    script = launch_script(cfg, acc, run, name, worker, job)
    monitored_admit(cfg, acc)
    directory = root / name
    directory.mkdir(mode=0o700)
    spark.publish_record(
        directory / "intent.json",
        dict(head=head, worker=digest(worker), data=digest(payload(job)), runtime=asdict(run)),
    )
    try:
        result = acc.run(script, timeout_s=24 * 3600, redact_stdout=False)
    except Exception:
        raise RuntimeError("unverified inference, inspect host before proceeding") from None
    if result.returncode or result.stderr:
        raise RuntimeError(f"unverified inference, exit {result.returncode}")
    host, output, readings = decode_receipt(cfg, result.stdout)
    for filename, raw in (("host", host), ("result.json", output)):
        with (directory / filename).open("xb") as f:
            f.write(raw)
    spark.publish_record(
        directory / "receipt.json",
        dict(host=digest(host), output=digest(output), available_kib=readings),
    )
