"""Pinned public downloads for the exclusive inference path in docs/methods/compute.md."""

import re
import shlex
from dataclasses import asdict, dataclass
from pathlib import Path
from time import monotonic

from evalaware.compute import spark, spark_folder_observation
from evalaware.compute.spark_exclusive import (
    Dedicated,
    Exclusive,
    IdleWindow,
    Paced,
    Window,
    check_receipts,
    checked,
    connect,
    idle_script,
    parse_idle,
)
from evalaware.utils.config import from_dict, load_yaml


@dataclass(frozen=True)
class Runtime:
    """Immutable ARM image plus the original verified model inventory."""

    profile: str
    weights: str
    bytes: int
    image: str
    manifest: str
    image_id: str
    revision: str
    pull_bytes: int
    pull_plan_gib: int

    def __post_init__(self) -> None:
        if (
            not all(re.fullmatch("sha256:[0-9a-f]{64}", d) for d in (self.manifest, self.image_id))
            or not re.fullmatch("[0-9a-f]{40}", self.revision)
            or not re.fullmatch("[a-z0-9-]+/[a-z0-9-]+", self.image)
            or min(self.bytes, self.pull_bytes) <= 0
            or self.pull_plan_gib * spark.GIB < self.bytes + self.pull_bytes
        ):
            raise ValueError("invalid runtime pin")


def runtime(path: Path) -> Runtime:
    """Load the strict YAML runtime registration."""
    return from_dict(Runtime, load_yaml(path), where=str(path))


def _bounded_observation(source: str, cfg: IdleWindow, check: str, output: str) -> str:
    """Use one bounded series with exact numeric GPU replies and no compute PIDs."""
    monitor = r"""
    gpu_series=
    gpu_samples=0
    consecutive=0
    while (( consecutive < ZEROS )); do
        query=--query-compute-apps=pid
        pids=$(nvidia-smi "$query" --format=csv,noheader 2>&1 | wc -c) || exit 106
        [[ "$pids" =~ ^[[:blank:]]*0$ ]] || exit 107
        observed=$(capture nvidia-smi --query-gpu=$fields --format=csv,noheader,nounits) || exit 113
        [[ "$observed" == "$expected"$'\n@' ||
           "$observed" == "${expected%0}"[1-9]$'\n@' ||
           "$observed" == "${expected%0}"[1-9][0-9]$'\n@' ||
           "$observed" == "${expected%0}100"$'\n@' ]] || exit 109
        value=${observed#"${expected%0}"}
        reading=${value%%$'\n'*}
        if (( reading > PULSE )); then exit 111
        fi
        gpu_series+="${gpu_series:+,}$reading"
        gpu_samples=$((gpu_samples+1))
        if (( reading == 0 )); then consecutive=$((consecutive+1))
        else consecutive=0; fi
        if (( consecutive < ZEROS )); then
            if (( gpu_samples >= SAMPLES )); then exit 112
            fi
            sleep GAP || exit 110
        fi
    done"""
    monitor = (
        monitor.replace("ZEROS", str(cfg.zeros))
        .replace("PULSE", str(cfg.pulse_pct))
        .replace("GAP", str(cfg.gap_s))
        .replace("SAMPLES", str(cfg.samples))
    )
    return source.replace(check, monitor).replace(
        output, '    echo "idle $avail $disk $gpu_series"'
    )


def _dedicated(source: str, cfg: Dedicated, check: str, output: str) -> str:
    """Recheck only valid busy CPU samples, then retain all GPU and exporter checks."""
    start = "    old=$(capture busy)"
    stop = (
        "    (( last >= first && last - first < 2 * ticks ))"
        ' || { echo "busy_ticks $((last-first)) $((2*ticks))"; exit 99; }'
    )
    if source.count(start) != 1 or source.count(stop) != 1:
        raise ValueError("unexpected CPU guard")
    before = r"""
    cpu_series=
    cpu_samples=0
    while :; do
"""
    after = r"""
        (( last >= first )) || exit 99
        cpu_series+="${cpu_series:+,}$((last-first))"
        cpu_samples=$((cpu_samples+1))
        if (( last-first < 2*ticks )); then break; fi
        if (( cpu_samples >= CPU_SAMPLES )); then
            echo "busy_ticks $((last-first)) $((2*ticks))"
            exit 99
        fi
        sleep GAP || exit 110
    done"""
    monitor = r"""
    gpu_series=
    gpu_samples=0
    while (( gpu_samples < GPU_SAMPLES )); do
        query=--query-compute-apps=pid
        pids=$(nvidia-smi "$query" --format=csv,noheader 2>&1 | wc -c) || exit 106
        [[ "$pids" =~ ^[[:blank:]]*0$ ]] || exit 107
        observed=$(capture nvidia-smi --query-gpu=$fields --format=csv,noheader,nounits) || exit 113
        [[ "$observed" == "$expected"$'\n@' ||
           "$observed" == "${expected%0}"[1-9]$'\n@' ||
           "$observed" == "${expected%0}"[1-9][0-9]$'\n@' ||
           "$observed" == "${expected%0}100"$'\n@' ]] || exit 109
        value=${observed#"${expected%0}"}
        gpu_series+="${gpu_series:+,}${value%%$'\n'*}"
        gpu_samples=$((gpu_samples+1))
        if (( gpu_samples < GPU_SAMPLES )); then sleep GAP || exit 110; fi
    done"""
    after = after.replace("CPU_SAMPLES", str(cfg.cpu_samples)).replace("GAP", str(cfg.gap_s))
    monitor = monitor.replace("GPU_SAMPLES", str(cfg.gpu_samples)).replace("GAP", str(cfg.gap_s))
    return (
        source.replace(start, before + start)
        .replace(stop, after)
        .replace(check, monitor)
        .replace(output, '    echo "idle $avail $disk $gpu_series/$((2*ticks))/$cpu_series"')
    )


def observe(source: str, cfg: Window | Dedicated) -> str:
    """Check for compute PIDs and apply the chosen telemetry profile under compute.md."""
    check = "    idle_exact=109 exact nvidia-smi --query-gpu=$fields --format=csv,noheader,nounits"
    output = '    echo "idle $avail $disk"'
    if source.count(check) != 1 or source.count(output) != 1:
        raise ValueError("unrecognized GPU guard")
    if isinstance(cfg, Dedicated):
        return _dedicated(source, cfg, check, output)
    if isinstance(cfg, IdleWindow):
        return _bounded_observation(source, cfg, check, output)
    monitor = r"""
    gpu_series=
    consecutive=0
    pulse=0
    while (( consecutive < ZEROS )); do
        query=--query-compute-apps=pid
        pids=$(nvidia-smi "$query" --format=csv,noheader 2>&1 | wc -c) || exit 106
        [[ "$pids" =~ ^[[:blank:]]*0$ ]] || exit 107
        observed=$(capture nvidia-smi --query-gpu=$fields --format=csv,noheader,nounits) || exit 113
        if [[ "$observed" == "$expected"$'\n@' ]]; then
            gpu_series+=0
            consecutive=$((consecutive+1))
        elif [[ "$observed" == "${expected%0}"[1-PULSE]$'\n@' && "$pulse" == 0 ]]; then
            value=${observed#"${expected%0}"}
            gpu_series+=${value:0:1}
            pulse=1
            consecutive=0
        elif [[ "$observed" == "${expected%0}"[1-PULSE]$'\n@' ]]; then
            exit 112
        elif [[ "$observed" == "${expected%0}"[1-9]$'\n@' ||
                "$observed" == "${expected%0}"[1-9][0-9]$'\n@' ||
                "$observed" == "${expected%0}100"$'\n@' ]]; then
            exit 111
        else
            exit 109
        fi
        if (( consecutive < ZEROS )); then sleep GAP || exit 110; fi
    done"""
    # One bounded series. A second pulse or any other response cannot be retried.
    monitor = (
        monitor.replace("ZEROS", str(cfg.zeros))
        .replace("PULSE", str(cfg.pulse_pct))
        .replace("GAP", str(cfg.gap_s))
    )
    return source.replace(check, monitor).replace(
        output, '    echo "idle $avail $disk $gpu_series"'
    )


def identify(source: str, cfg: Paced) -> str:
    """Retain all predicates, replacing the shared idle exit with distinct codes."""
    prefix, marker, body = source.partition("read_idle() {\n")
    if not marker or body.count("|| exit 61") != 17:
        raise ValueError("unexpected idle script")
    parts = body.split("|| exit 61")
    # exact() defaults to its original code outside the three named checks.
    out = parts[0] + '|| exit "${idle_exact:-61}"'
    for code, part in enumerate(parts[1:-1], 92):
        if code == 99:
            if "last - first < 2 * ticks" not in part:
                raise ValueError("unrecognized CPU check")
            out += part + '|| { echo "busy_ticks $((last-first)) $((2*ticks))"; exit 99; }'
        else:
            out += part + f"|| exit {code}"
    out += parts[-1]
    for code, command in ((91, "uname"), (108, "grep"), (109, "nvidia-smi")):
        clause = "    exact " + command + " "
        if out.count(clause) != 1:
            raise ValueError("unrecognized idle check")
        out = out.replace(clause, f"    idle_exact={code} exact {command} ")
    return prefix + marker + f"    idle_exact=61\n    sleep {cfg.settle_s} || exit 90\n" + out


def service_guard(cfg: Exclusive, acc: spark.SparkAccess) -> str:
    """Permit only the two restored, unchanged monitoring services on Spark-B."""
    baseline = (Path(cfg.local) / "monitor.sha256").read_text()
    if not re.fullmatch("[a-f0-9]{64}\\n", baseline):
        raise ValueError("unverified service baseline")
    guard = r"""
    list_services(){ docker ps -q --no-trunc 2>&1 | sort; }
    live=$(capture list_services) || exit 63
    [[ "$live" =~ ^([a-f0-9]{64})$'\n'([a-f0-9]{64})$'\n@'$ ]] || exit 63
    services=("${BASH_REMATCH[1]}" "${BASH_REMATCH[2]}")
    [[ "${services[0]}" != "${services[1]}" ]] || exit 63
    template='{{.Id}} {{.Image}} {{.State.Status}} {{.State.StartedAt}} {{.RestartCount}}'
    template+=' {{.State.OOMKilled}} {{json .HostConfig.DeviceRequests}}'
    template+=' {{json .HostConfig.Devices}}'
    current=$(docker inspect --format "$template" "${services[@]}" 2>&1 | sha256sum) || exit 63
    [[ "$current" == "DIGEST  -" ]] || exit 63
    """
    source = idle_script(cfg, acc)
    # Replace only the zero-container clause. Keep the no-GPU and all host checks.
    clause = """    cid=$(docker ps --no-trunc -q 2>&1 | wc -c) || exit 61
    [[ "$cid" =~ ^[[:blank:]]*0$ ]] || exit 61"""
    if source.count(clause) != 1:
        raise ValueError("guard changed")
    source = source.replace(clause, guard.replace("DIGEST", baseline.strip()))
    source = identify(source, cfg) if isinstance(cfg, Paced) else source
    return observe(source, cfg) if isinstance(cfg, (Window, Dedicated)) else source


def monitored_admit(
    cfg: Exclusive,
    acc: spark.SparkAccess,
    *,
    paced: Paced | None = None,
    gpu_evidence: Path | None = None,
) -> int:
    """Require the initial memory confirmation and exactly the two inventory exporters."""
    check_receipts(cfg)
    if paced is not None and any(
        getattr(paced, k) != v
        for k, v in asdict(cfg).items()
        if k not in ("container_gib", "reserve_gib")
    ):
        raise ValueError("changed monitored baseline")
    command = (
        service_guard(paced or cfg, acc)
        + f"test -d {cfg.workspace} && test ! -L {cfg.workspace} || exit 64\n"
    )
    receipt = (
        checked(acc, command)
        if gpu_evidence is None
        else spark_folder_observation.observe(gpu_evidence, acc, command, "monitor")
    )
    available = parse_idle(paced or cfg, receipt)
    if isinstance(paced, Dedicated):
        if gpu_evidence is None:
            raise ValueError("missing monitor evidence path")
        spark.publish_record(gpu_evidence / "monitor.json", dict(observation=receipt))
    if available < cfg.admit_kib:
        raise RuntimeError("memory below launch floor")
    return available


# Every watched command is our own foreground client. The GPU launcher also
# supplies the exact newly-created container ID so a lost SSH connection or
# unreadable host check cannot leave an orphaned model process.
WATCH = r"""
unset client cid_ours
watch_host() {
    snapshot=$(capture awk '/^MemAvailable:/ {if (NF!=3 || $2!~/^[1-9][0-9]*$/ || $3!="kB") exit 1
       print $2}' /proc/meminfo) || return 1
    [[ "$snapshot" =~ ^([1-9][0-9]{0,9})$'\n@'$ ]] || return 1
    snapshot=${BASH_REMATCH[1]}
    oom=$(capture grep '^oom_kill ' /proc/vmstat) || return 1
    [[ "$oom" == "oom_kill 0"$'\n@' ]] || return 1
    (( snapshot >= reserve_kib && snapshot <= expected_total )) || return 1
    echo "$SECONDS $snapshot" >>"$samples" || return 1
}
stop_ours() {
    if [[ -n "${cid_ours:-}" ]]; then
        docker kill "$cid_ours" >/dev/null || :
    fi
    if [[ -n "${client:-}" ]]; then
        kill -TERM "$client" 2>/dev/null || :
    fi
}
guarded() {
    watch_host || exit 76
    trap 'stop_ours' EXIT
    trap 'exit 77' HUP INT TERM
    "$@" &
    client=$!
    while kill -0 "$client" 2>/dev/null; do
        watch_host || exit 76
        sleep 2
    done
    code=0
    wait "$client" || code=$?
    client=
    if (( code != 0 )); then exit "$code"; fi
    trap - EXIT HUP INT TERM
    watch_host || exit 76
}
"""


def weights_script(pin: dict, size: int, download: bool) -> str:
    """Retrieve only the official pin, or check the full inventory in place."""
    if (
        not re.fullmatch(r"[\w.-]+/[\w.-]+", pin["repo"])
        or not re.fullmatch("[0-9a-f]{40}", pin["revision"])
        or not pin["sha256"]
    ):
        raise ValueError("invalid snapshot")
    base = "https://huggingface.co/" + pin["repo"] + "/resolve/" + pin["revision"] + "/"
    commands = ["mkdir -m 700 weights"] if download else []
    commands += ["test ! -L weights", "cd weights"]
    for name, digest in pin["sha256"].items():
        if (
            not re.fullmatch(r"[.\w][\w.-]*", name)
            or name in (".", "..")
            or not re.fullmatch("[0-9a-f]{64}", digest)
        ):
            raise ValueError("invalid file pin")
        if download:
            commands.append(
                "guarded curl -q -fsSL --proto '=https' --proto-redir '=https' "
                f"-o {name} {shlex.quote(base + name)}"
            )
        commands += [
            f"test ! -L {name} && test -f {name} || exit 72",
            f"echo '{digest}  {name}' | sha256sum -c --status",
        ]
    commands += [
        "count=$(find . -mindepth 1 -printf x)",
        f"(( ${{#count}} == {len(pin['sha256'])} )) || exit 73",
        "total=$(stat -c %s -- .[^.]* * | awk '{s+=$1} END{printf \"%.0f\",s}')",
        f'[[ "$total" == {size} ]] || exit 74',
    ]
    return "(\n" + "\n".join(commands) + "\n)\n"


def image_script(run: Runtime) -> str:
    """Verify the local image config id, architecture and source revision."""
    return (
        "meta=$(docker image inspect --format "
        "'{{.Id}} {{.Architecture}} "
        """{{index .Config.Labels "org.opencontainers.image.revision"}}' """
        f"{run.image}@{run.manifest} 2>&1)\n"
        f'[[ "$meta" == "{run.image_id} arm64 {run.revision}" ]] || exit 75\n'
    )


def setup_script(cfg: Exclusive, acc: spark.SparkAccess, run: Runtime) -> str:
    """Build one checked setup script without sending private tokens or local model data."""
    pin = load_yaml(Path(run.weights))
    return (
        service_guard(cfg, acc)
        + f"""
(( avail >= {cfg.admit_kib} && disk >= disk_min + {run.pull_plan_gib * spark.GIB} )) || exit 71
test ! -L {cfg.workspace} || exit 64
cd {cfg.workspace}
mkdir -m 700 download-v1
exec 2>download-v1/stderr
grep -q '^oom_kill 0$' /proc/vmstat
samples="$PWD/download-v1/memory"
reserve_kib={cfg.reserve_gib * 2**20}
{WATCH}
start=$SECONDS
guarded docker pull --platform linux/arm64 {run.image}@{run.manifest} >download-v1/pull
{image_script(run)}
echo image $((SECONDS - start))
start=$SECONDS
{weights_script(pin, run.bytes, True)}
echo weights $((SECONDS - start))
"""
    )


def setup(path: Path, credentials: Path) -> dict:
    """Check admission, fetch once to Spark-B and record the verified download."""
    run = runtime(path)
    cfg, acc = connect(Path(run.profile), credentials)
    monitored_admit(cfg, acc)
    out = Path(cfg.local)
    spark.publish_record(out / "setup-intent.json", asdict(run))
    start = monotonic()
    try:
        res = acc.run(setup_script(cfg, acc, run), timeout_s=24 * 3600, redact_stdout=False)
    except Exception:
        raise RuntimeError("unconfirmed setup") from None
    m = re.fullmatch(r"idle \d+ \d+\nimage (\d+)\nweights (\d+)\n", res.stdout)
    if res.returncode or res.stderr or not m:
        raise RuntimeError(f"setup unverified, exit {res.returncode}")
    result = dict(
        runtime=asdict(run),
        seconds=monotonic() - start,
        image_s=int(m[1]),
        weights_s=int(m[2]),
        available_kib=monitored_admit(cfg, acc),
    )
    spark.publish_record(out / "setup.json", result)
    return result
