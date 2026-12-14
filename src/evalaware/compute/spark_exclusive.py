"""Exclusive Spark-B admission for docs/methods/compute.md, ADR-0105."""

import hashlib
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


@dataclass(frozen=True)
class Paced(Exclusive):
    """A passive pause before each complete idle sample under the speed protocol."""

    settle_s: int

    def __post_init__(self) -> None:
        super().__post_init__()
        if type(self.settle_s) is not int or self.settle_s <= 0:
            raise ValueError("expected integral positive settling time")


@dataclass(frozen=True)
class DedicatedRule:
    """Prospective telemetry and prelaunch patience under docs/methods/compute.md."""

    gpu_samples: int
    cpu_samples: int
    gap_s: int

    def apply(self, profile: Paced) -> "Dedicated":
        """Preserve the original capacity, deployment and settling delay."""
        return Dedicated(
            **{k: getattr(profile, k) for k in Paced.__dataclass_fields__}, **asdict(self)
        )


@dataclass(frozen=True)
class Dedicated(Paced):
    """Check CPU windows and record every valid GPU percentage without a threshold."""

    gpu_samples: int
    cpu_samples: int
    gap_s: int

    def __post_init__(self) -> None:
        super().__post_init__()
        if any(
            type(x) is not int or x <= 0 for x in (self.gpu_samples, self.cpu_samples, self.gap_s)
        ):
            raise ValueError("invalid observation policy")

    def require(self, series: str) -> None:
        """Validate GPU readings, CPU threshold and all busy windows through first pass."""
        gpu, threshold, cpu = series.split("/")
        values = gpu.split(",")
        ticks = cpu.split(",")
        if (
            len(values) != self.gpu_samples
            or any(not re.fullmatch("0|[1-9][0-9]?|100", s) for s in values)
            or not re.fullmatch("[1-9][0-9]{0,6}", threshold)
            or int(threshold) % 2
            or int(threshold) > 2 * 999999
            or len(ticks) > self.cpu_samples
            or any(not re.fullmatch("0|[1-9][0-9]{0,15}", s) for s in ticks)
            or any(int(x) < int(threshold) for x in ticks[:-1])
            or int(ticks[-1]) >= int(threshold)
        ):
            raise ValueError("invalid dedicated telemetry")


@dataclass(frozen=True)
class Window(Paced):
    """One terminal zero-utilization series, no compute process throughout."""

    zeros: int
    pulse_pct: int
    gap_s: int

    def __post_init__(self) -> None:
        super().__post_init__()
        if (
            any(type(v) is not int for v in (self.zeros, self.pulse_pct, self.gap_s))
            or self.zeros < 2
            or not 0 < self.pulse_pct < 10
            or self.gap_s <= 0
        ):
            raise ValueError("invalid observation window")

    def require(self, series: str) -> None:
        """Reject any other series, including samples after an earlier complete clearance."""
        ending = "0" * self.zeros
        if series == ending:
            return
        if not re.fullmatch(f"0{{0,{self.zeros - 1}}}[1-{self.pulse_pct}]" + ending, series):
            raise ValueError("unconfirmed GPU idle series")


@dataclass(frozen=True)
class IdleWindow(Window):
    """Prospective Spark-B readings with consecutive zeros per docs/methods/compute.md."""

    samples: int

    def __post_init__(self) -> None:
        # The archived Window admits a single one-digit pulse. Keep that profile separate.
        Paced.__post_init__(self)
        if (
            any(type(v) is not int for v in (self.samples, self.zeros, self.pulse_pct, self.gap_s))
            or not 2 <= self.zeros <= self.samples
            or not 0 < self.pulse_pct < 100
            or self.gap_s <= 0
        ):
            raise ValueError("invalid bounded GPU profile")

    def require(self, series: str) -> None:
        """Require a legal CSV sequence ending at its first qualifying run of zeros."""
        values = series.split(",")
        if not self.zeros <= len(values) <= self.samples:
            raise ValueError("invalid GPU observation count")
        consecutive = 0
        for value in values:
            if (
                consecutive >= self.zeros
                or not re.fullmatch("0|[1-9][0-9]?", value)
                or int(value) > self.pulse_pct
            ):
                raise ValueError("unreachable GPU observation")
            consecutive = consecutive + 1 if value == "0" else 0
        if consecutive != self.zeros:
            raise ValueError("no terminal GPU clearance")


@dataclass(frozen=True)
class IdleRule:
    """Reusable prospective Spark-B policy in the reviewed compute YAML."""

    samples: int
    zeros: int
    pulse_pct: int
    gap_s: int

    def apply(self, original: Paced) -> IdleWindow:
        """Preserve the verified host, pacing and resource profile per compute.md."""
        base = {k: getattr(original, k) for k in Paced.__dataclass_fields__}
        return IdleWindow(**base, **asdict(self))


def connect(config: Path, credentials: Path) -> tuple[Exclusive, spark.SparkAccess]:
    """Read only the Spark-B SSH and work-root keys. No interpolation or shell sourcing."""
    cfg = from_dict(Exclusive, load_yaml(config), where=str(config))
    host = load_spark_config(cfg.host)
    keys = tuple(host.access[k] + "=" for k in ("ssh_command_env", "work_root_env"))
    lines = [line for line in credentials.read_text().splitlines() if line.startswith(keys)]
    if len(lines) != len(keys):
        raise ValueError("missing or duplicate Spark-B access")
    env = dotenv_values(stream=StringIO("\n".join(lines)), interpolate=False)
    try:
        return cfg, spark.SparkAccess(host, env)
    except Exception:
        raise RuntimeError("invalid private access") from None


# Use only local Docker. Every query must succeed and match its entire grammar.
# An idle couple of seconds cannot rule out future background activity.
_IDLE = r"""
set -euo pipefail
cd -- "$HOME" || exit 60
[[ "$PWD" -ef "$HOME" ]] || exit 60
umask 077
export LC_ALL=C DOCKER_HOST=unix:///var/run/docker.sock
unset DOCKER_CONTEXT
read_idle() {
    exact() {
        "$@" 2>&1 | cmp -s - <(printf '%s\n' "$expected") || exit 61
    }
    # Preserve trailing line breaks and make control bytes visible in shell variables.
    capture() {
        "$@" 2>&1 | tr -c '[:print:]\n\t' '?' || return 1
        printf '@'
    }
    expected=aarch64
    exact uname -m
    counter=$(capture getconf CLK_TCK) || exit 61
    [[ "$counter" =~ ^([1-9][0-9]{0,5})$'\n@'$ ]] || exit 61
    ticks=${BASH_REMATCH[1]}
    busy() {
        awk '$1=="cpu" {if(NF!=11) exit 1; for(i=2;i<=NF;i++) if($i!~/^[0-9]+$/) exit 1
             printf "%.0f\n",$2+$3+$4+$7+$8+$9; n++} END {if(n!=1) exit 1}' /proc/stat
    }
    old=$(capture busy) || exit 61
    [[ "$old" =~ ^([0-9]{1,16})$'\n@'$ ]] || exit 61
    first=${BASH_REMATCH[1]}
    sleep 2 || exit 61
    now=$(capture busy) || exit 61
    [[ "$now" =~ ^([0-9]{1,16})$'\n@'$ ]] || exit 61
    last=${BASH_REMATCH[1]}
    (( last >= first && last - first < 2 * ticks )) || exit 61
    readmem=$(capture awk '/^Mem(Total|Available):/ {
      if(NF!=3 || $2!~/^[1-9][0-9]*$/ || $3!="kB") exit 1
      print $1,$2}' /proc/meminfo) || exit 61
    pattern='^MemTotal: ([0-9]{1,10})'$'\n''MemAvailable: ([0-9]{1,10})'$'\n''@$'
    [[ "$readmem" =~ $pattern ]] || exit 61
    total=${BASH_REMATCH[1]}
    avail=${BASH_REMATCH[2]}
    (( total == expected_total && 0 < avail && avail <= total )) || exit 61
    free=$(capture df -B1 --output=avail .) || exit 61
    pattern='^[[:blank:]]*Avail'$'\n''[[:blank:]]*([1-9][0-9]{0,17})'$'\n''@$'
    [[ "$free" =~ $pattern ]] || exit 61
    disk=${BASH_REMATCH[1]}
    (( disk >= disk_min )) || exit 61
    expected="oom_kill 0"
    exact grep '^oom_kill ' /proc/vmstat
    fields=name,compute_cap,driver_version,utilization.gpu
    expected="NVIDIA GB10, 12.1, $driver, 0"
    exact nvidia-smi --query-gpu=$fields --format=csv,noheader,nounits
    cid=$(docker ps --no-trunc -q 2>&1 | wc -c) || exit 61
    [[ "$cid" =~ ^[[:blank:]]*0$ ]] || exit 61
    query=--query-compute-apps=pid
    pids=$(nvidia-smi "$query" --format=csv,noheader 2>&1 | wc -c) || exit 61
    [[ "$pids" =~ ^[[:blank:]]*0$ ]] || exit 61
    echo "idle $avail $disk"
}
read_idle
"""


def idle_script(cfg: Exclusive, access: spark.SparkAccess) -> str:
    """Check the exact host, CPU, GPU, Docker, disk, OOM and memory state once."""
    if access.config.id != cfg.host:
        raise ValueError("wrong host")
    root = access.env_value(access.config.access["work_root_env"])
    if not root or not root.startswith("/"):
        raise ValueError("missing work root")
    minimum = cfg.disk_plan_gib + int(access.config.thresholds["min_free_disk_gib"])
    return (
        "(( $? == 0 )) || exit 60\n"
        f'[[ "$HOME" == {shlex.quote(root)} ]] || exit 60\n'
        f"driver={shlex.quote(cfg.driver)}\n"
        f"expected_total={cfg.memory_kib}\ndisk_min={minimum * spark.GIB}\n" + _IDLE
    )


def guard_error(code: int, stdout: str) -> str:
    """Disclose only the idle exit and a well-formed CPU failure count."""
    message = f"exit {code}"
    if code == 99:
        found = re.search(r"(?:^|\n)busy_ticks (-?[0-9]{1,16}) ([0-9]{1,7})\n\Z", stdout)
        if found:
            message += f", busy ticks {found[1]}, limit {found[2]}"
    return message


def checked(access: spark.SparkAccess, command: str) -> str:
    """Require an error-free SSH receipt. Do not log remote diagnostics."""
    try:
        result = access.run(command, redact_stdout=False)
    except Exception:
        raise RuntimeError("unconfirmed Spark operation") from None
    if result.returncode or result.stderr:
        raise RuntimeError(
            f"unverified Spark operation, {guard_error(result.returncode, result.stdout)}"
        )
    return result.stdout


def parse_idle(cfg: Exclusive, receipt: str) -> int:
    """Return verified available KiB for one closed-form idle receipt."""
    if isinstance(cfg, (Window, Dedicated)):
        if not receipt.endswith("\n"):
            raise ValueError("missing terminator")
        raw, _, series = receipt[:-1].rpartition(" ")
        cfg.require(series)
        receipt = raw + "\n"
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
    # This witness is created only after both records and their directory
    # entries are durable. Loss or damage to the witness also blocks admission.
    digest = hashlib.sha256(outcome.read_bytes()).hexdigest()
    with (root / "memory-confirmed.sha256").open("x") as proof:
        proof.write(digest + "\n")
    return record


def check_receipts(cfg: Exclusive) -> None:
    """Verify the durable intent, outcome and confirmation before any new operation."""
    root = Path(cfg.local)

    def read(name: str) -> dict:
        data = (root / name).read_text()
        record = json.loads(data)
        if not isinstance(record, dict) or data != json.dumps(record, indent=1) + "\n":
            raise ValueError("damaged admission receipt")
        return record

    intent = read("memory-intent.json")
    outcome = read("memory.json")
    digest = hashlib.sha256((root / "memory.json").read_bytes()).hexdigest()
    if (root / "memory-confirmed.sha256").read_text() != digest + "\n":
        raise ValueError("unconfirmed durable receipt")
    fields = {"profile", "initial_kib", "flush"}
    before = {"initial_kib", "before_kib"}
    after = {"after_kib"}
    if intent.get("flush") is True:
        before.add("flush_before_kib")
        after.add("flush_after_kib")
    if (
        set(intent) != fields
        or set(outcome) != fields | before | after | {"verified"}
        or type(intent["flush"]) is not bool
        or json.dumps(intent["profile"]) != json.dumps(asdict(cfg))
        or any(json.dumps(outcome[k]) != json.dumps(v) for k, v in intent.items())
        or outcome["verified"] is not True
        or any(
            type(outcome[k]) is not int or not 0 < outcome[k] <= cfg.memory_kib
            for k in before | after
        )
        or any((outcome[k] < cfg.admit_kib) != intent["flush"] for k in before)
        or any(outcome[k] < cfg.admit_kib for k in after)
    ):
        raise ValueError("missing or conflicting admission")


def admit(cfg: Exclusive, access: spark.SparkAccess) -> int:
    """Require matching durable local receipts and a fresh idle check before load."""
    check_receipts(cfg)
    receipt = checked(access, idle_script(cfg, access) + f"test -d {cfg.workspace}\n")
    available = parse_idle(cfg, receipt)
    if available < cfg.admit_kib:
        raise RuntimeError("insufficient available memory")
    return available
