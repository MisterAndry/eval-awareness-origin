"""Exclusive Spark-B admission for docs/methods/compute.md, ADR-0105."""

import json
import re
import shlex
from dataclasses import asdict, dataclass
from io import StringIO
from pathlib import Path

from dotenv import dotenv_values

from evalaware.compute import spark
from evalaware.utils.config import from_dict, load_spark_config, load_yaml


@dataclass(frozen=True)
class Exclusive:
    """One smoke workspace, one admission boundary and one immutable host profile."""

    host: str
    driver: str
    memory_kib: int
    workspace: str
    local: str
    reserve_gib: int
    container_gib: int
    disk_plan_gib: int

    def __post_init__(self) -> None:
        if (
            self.host != "dgx-spark-b"
            or not re.fullmatch(r"[0-9]+[.][0-9]+[.][0-9]+", self.driver)
            or not re.fullmatch(r"[a-z][a-z0-9-]*", self.workspace)
            or min(self.memory_kib, self.container_gib, self.disk_plan_gib) <= 0
            or self.reserve_gib < 16
            or self.admit_kib > self.memory_kib
        ):
            raise ValueError("invalid exclusive profile")

    @property
    def admit_kib(self) -> int:
        """Minimum available memory before smoke, in KiB."""
        return (self.reserve_gib + self.container_gib) * 2**20


def connect(config: Path, credentials: Path) -> tuple[Exclusive, spark.SparkAccess]:
    """Read only the Spark-B SSH and work-root keys. No interpolation or shell sourcing."""
    cfg = from_dict(Exclusive, load_yaml(config), where=str(config))
    host = load_spark_config(cfg.host)
    keys = tuple(host.access[k] + "=" for k in ("ssh_command_env", "work_root_env"))
    lines = [line for line in credentials.read_text().splitlines() if line.startswith(keys)]
    if len(lines) != len(keys):
        raise ValueError("missing or duplicate Spark-B access")
    env = dotenv_values(stream=StringIO("\n".join(lines)), interpolate=False)
    return cfg, spark.SparkAccess(host, env)


# Use only local Docker. Every query must succeed and match its entire grammar.
# An idle couple of seconds cannot rule out future background activity.
_IDLE = r"""
set -euo pipefail
umask 077
export LC_ALL=C DOCKER_HOST=unix:///var/run/docker.sock
unset DOCKER_CONTEXT
read_idle() {
    arch=$(uname -m 2>&1) || exit 61
    [[ "$arch" == aarch64 ]] || exit 61
    ticks=$(getconf CLK_TCK 2>&1) || exit 61
    [[ "$ticks" =~ ^[1-9][0-9]*$ ]] || exit 61
    busy() {
        awk '$1=="cpu" {if(NF!=11) exit 1; for(i=2;i<=NF;i++) if($i!~/^[0-9]+$/) exit 1
             printf "%.0f\n",$2+$3+$4+$7+$8+$9; n++} END {if(n!=1) exit 1}' /proc/stat
    }
    old=$(busy) || exit 61
    sleep 2 || exit 61
    now=$(busy) || exit 61
    (( now >= old && now - old < 2 * ticks )) || exit 61
    readmem=$(awk '/^Mem(Total|Available):/ {if (NF!=3 || $2!~/^[1-9][0-9]*$/ || $3!="kB") exit 1
       print $1,$2}' /proc/meminfo 2>&1) || exit 61
    [[ "$readmem" =~ ^MemTotal:\ ([0-9]+)$'\n'MemAvailable:\ ([0-9]+)$ ]] || exit 61
    total=${BASH_REMATCH[1]}
    avail=${BASH_REMATCH[2]}
    (( total == expected_total && 0 < avail && avail <= total )) || exit 61
    free=$(df -B1 --output=avail . 2>&1) || exit 61
    [[ "$free" =~ ^[[:blank:]]*Avail$'\n'[[:blank:]]*([1-9][0-9]*)$ ]] || exit 61
    disk=${BASH_REMATCH[1]}
    (( disk >= disk_min )) || exit 61
    oom=$(grep '^oom_kill ' /proc/vmstat 2>&1) || exit 61
    [[ "$oom" == "oom_kill 0" ]] || exit 61
    fields=name,compute_cap,driver_version,utilization.gpu
    device=$(nvidia-smi --query-gpu=$fields --format=csv,noheader,nounits 2>&1) || exit 61
    [[ "$device" == "NVIDIA GB10, 12.1, $driver, 0" ]] || exit 61
    cid=$(docker ps --no-trunc -q 2>&1) || exit 61
    [[ -z "$cid" ]] || exit 61
    pids=$(nvidia-smi --query-compute-apps=pid --format=csv,noheader 2>&1) || exit 61
    [[ -z "$pids" ]] || exit 61
    echo "idle $avail $disk"
}
read_idle
"""


def idle_script(cfg: Exclusive, access: spark.SparkAccess) -> str:
    """Check the exact host, CPU, GPU, Docker, disk, OOM and memory state once."""
    if access.config.id != cfg.host:
        raise ValueError("wrong host")
    minimum = cfg.disk_plan_gib + int(access.config.thresholds["min_free_disk_gib"])
    return (
        f"driver={shlex.quote(cfg.driver)}\n"
        f"expected_total={cfg.memory_kib}\ndisk_min={minimum * spark.GIB}\n" + _IDLE
    )


def checked(access: spark.SparkAccess, command: str) -> str:
    """Require an error-free SSH receipt. Do not log remote diagnostics."""
    result = access.run(command, redact_stdout=False)
    if result.returncode or result.stderr:
        raise RuntimeError(f"unverified Spark operation, exit {result.returncode}")
    return result.stdout


def parse_idle(cfg: Exclusive, receipt: str) -> int:
    """Return verified available KiB for one closed-form idle receipt."""
    match = re.fullmatch(r"idle ([1-9][0-9]*) ([1-9][0-9]*)\n", receipt)
    if not match or int(match[1]) > cfg.memory_kib:
        raise ValueError("invalid idle receipt")
    minimum = load_spark_config(cfg.host).thresholds["min_free_disk_gib"]
    if int(match[2]) < (cfg.disk_plan_gib + minimum) * spark.GIB:
        raise ValueError("disk floor")
    return int(match[1])


def prepare_memory(cfg: Exclusive, access: spark.SparkAccess) -> dict:
    """Admit the initial smoke boundary once. Any partial action permanently blocks replay."""
    root = Path(cfg.local)
    intent, outcome = root / "memory-intent.json", root / "memory.json"
    if intent.exists() or outcome.exists():
        raise RuntimeError("boundary already used")
    script = idle_script(cfg, access)
    initial = parse_idle(cfg, checked(access, script))
    flush = initial < cfg.admit_kib
    record = dict(profile=asdict(cfg), initial_kib=initial, flush=flush)
    spark.publish_record(intent, record)
    command = script.removesuffix("read_idle\n")
    command += f"mkdir -m 700 {cfg.workspace}\nsync -f {cfg.workspace}\nread_idle\n"
    if flush:
        image_id = access.config.flush["image_id"]
        if not re.fullmatch(r"sha256:[a-f0-9]{64}", image_id):
            raise ValueError("invalid flush pin")
        command += f"(( avail < {cfg.admit_kib} )) || exit 62\n" + spark.flush_script(image_id)
    else:
        command += f"(( avail >= {cfg.admit_kib} )) || exit 62\n"
    command += "read_idle\n"
    lines = checked(access, command).splitlines(keepends=True)
    if len(lines) != (4 if flush else 2):
        raise ValueError("incomplete memory receipt")
    before, after = (parse_idle(cfg, lines[i]) for i in (0, -1))
    if flush != (before < cfg.admit_kib) or after < cfg.admit_kib:
        raise ValueError("changed guard or insufficient memory")
    if flush:
        result = "".join(lines[1:3])
        if not re.fullmatch(r"before_kb [1-9][0-9]*\nafter_kb [1-9][0-9]*\n", result):
            raise ValueError("invalid flush receipt")
        prior, post = spark.parse_flush_result(result)
        if not prior < cfg.admit_kib <= post <= cfg.memory_kib:
            raise ValueError("unconfirmed flush")
        record.update(flush_before_kib=prior, flush_after_kib=post)
    record.update(before_kib=before, after_kib=after, verified=True)
    spark.publish_record(outcome, record)
    return record


def admit(cfg: Exclusive, access: spark.SparkAccess) -> int:
    """Require matching durable local receipts and a fresh idle check before load."""
    root = Path(cfg.local)
    intent = json.loads((root / "memory-intent.json").read_text())
    outcome = json.loads((root / "memory.json").read_text())
    if (
        intent["profile"] != asdict(cfg)
        or any(outcome[k] != v for k, v in intent.items())
        or outcome["verified"] is not True
        or not cfg.admit_kib <= outcome["after_kib"] <= cfg.memory_kib
    ):
        raise ValueError("missing or conflicting admission")
    receipt = checked(access, idle_script(cfg, access) + f"test -d {cfg.workspace}\n")
    available = parse_idle(cfg, receipt)
    if available < cfg.admit_kib:
        raise RuntimeError("insufficient available memory")
    return available
