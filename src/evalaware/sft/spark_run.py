"""SFT runs on the DGX Spark: staging, detached launch, progress and fetch (ADR-0021 S1–S7).

Contract: ADR-0021 (accepted with E1; S1 one platform per contrast with recorded image, lock,
driver and OS; S2 serving and training never overlap; S3 free-machine check and host snapshots
at the start and end of a run; S4 0700 directories; S5 only the selected rows go to the Spark;
S6 no host, port, user or key in a tracked file or log; S7 trainer smoke scope) and
docs/methods/compute.md. The script builders below are pure functions (tested without the host);
`SparkAccess` (evalaware.compute.spark) runs them.

Layout under `<layout.work>/sft-train/`: `code/<commit>/` (a `git archive` of the committed
repository), `arms/<config>/` (the prepared arm files and the A1 template text) and
`runs/<run>/` (`start.txt`, `end.txt`, `monitor.tsv`, `train.log`, `exit_code` and the trainer's
output under `result/`). The trainer container runs the pinned trainer image by id, as the
calling user, with the pinned weights read-only and the network unused (offline Hub).
"""

from __future__ import annotations

import math
import re
import shlex
import subprocess
from collections.abc import Mapping, Sequence
from pathlib import Path

from evalaware.compute.spark import REDACTED, SparkAccess, _remote_path
from evalaware.utils.config import SparkConfig
from evalaware.utils.paths import REPO_ROOT

ARCHIVE_PATHS = ("pyproject.toml", "uv.lock", "src", "scripts", "configs")
MEMORY_ENV = "EVALAWARE_PROCESS_MEMORY_GIB"
_RUN = re.compile(r"[a-z0-9][a-z0-9._-]*")

# Host snapshot of ADR-0021 S3 (counts only, no names): load, other users' processes and their
# resident memory, available memory, GPU temperature/power/clocks, driver, DGX OS and kernel.
SNAPSHOT_SCRIPT = r"""
echo "time $(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo "load $(cut -d' ' -f1-3 /proc/loadavg)"
ps -eo user=,rss= | awk -v me="$(id -un)" \
  '$1 != me {n++; r += $2} END {print "others", n+0, r*1024}'
echo "mem_available_bytes $(awk '/MemAvailable/ {print $2*1024}' /proc/meminfo)"
echo "gpu $(nvidia-smi --query-gpu=driver_version,temperature.gpu,power.draw,clocks.sm \
  --format=csv,noheader 2>/dev/null)"
echo "gpu_processes $(nvidia-smi --query-compute-apps=pid --format=csv,noheader 2>/dev/null \
  | grep -c . )"
echo "dgx_os $(grep -h DGX_SWBUILD_VERSION /etc/dgx-release 2>/dev/null | tail -1 | cut -d= -f2)"
echo "kernel $(uname -r)"
echo "oom_kill $(awk '/^oom_kill / {print $2}' /proc/vmstat)"
"""


def sft_root(spark: SparkConfig) -> str:
    """`<layout.work>/sft-train`, relative to the remote home."""
    return f"{spark.layout['work']}/sft-train"


def resolve_commit(requested: str | None = None) -> str:
    """The code version a Spark command uses: HEAD, or `requested` (a full hash that is HEAD or
    an ancestor of it: a declared evaluation version launched from a later checkout; review
    F1b.3). Raises otherwise."""
    head = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=REPO_ROOT, capture_output=True, text=True, check=True
    ).stdout.strip()
    if requested is None:
        return head
    if not re.fullmatch(r"[0-9a-f]{40}", requested):
        raise ValueError("a requested code version must be a full commit hash")
    ancestor = subprocess.run(
        ["git", "merge-base", "--is-ancestor", requested, head], cwd=REPO_ROOT, check=False
    )
    if ancestor.returncode != 0:
        raise ValueError(f"{requested[:12]} is not HEAD or an ancestor of it")
    return requested


def code_archive(commit: str) -> bytes:
    """A gzipped `git archive` of `commit` (pyproject, uv.lock, src, scripts, configs). Raises
    unless the working tree is clean and `commit` is HEAD or an ancestor of it
    (`resolve_commit`), so the archive is recorded, committed code."""
    dirty = subprocess.run(
        ["git", "status", "--porcelain"], cwd=REPO_ROOT, capture_output=True, text=True, check=True
    ).stdout.strip()
    if dirty or resolve_commit(commit) != commit:
        raise ValueError("commit the code first: the archive must equal a clean committed version")
    return subprocess.run(
        ["git", "archive", "--format=tar.gz", commit, *ARCHIVE_PATHS],
        cwd=REPO_ROOT,
        capture_output=True,
        check=True,
    ).stdout


def unpack_script(archive_rel: str, dest_rel: str) -> str:
    """Unpack an uploaded archive into a fresh 0700 directory (refuses an existing one)."""
    src, dest = _remote_path(archive_rel), _remote_path(dest_rel)
    return (
        f"set -e\numask 077\n"
        f"if [ -e {dest} ]; then echo exists; exit 0; fi\n"
        f"mkdir -p {dest}\ntar -xzf {src} -C {dest}\necho unpacked\n"
    )


def run_name(arm: str, seed: int, tag: str = "") -> str:
    """Directory/container name of one run: `<arm>-seed<seed>[-<tag>]`, lowercase."""
    name = f"{arm}-seed{seed}" + (f"-{tag}" if tag else "")
    name = name.replace("_", "-")
    if not _RUN.fullmatch(name):
        raise ValueError(f"unsafe run name {name!r}")
    return name


def is_smoke_run(run: str, smoke_seed: int) -> bool:
    """Whether the training run named `run` (a `run_name`) used the smoke seed outside the
    primary list (ADR-0021 S7). Capability on a quarter-epoch checkpoint (`capability
    --checkpoint`) is refused for any other run, so it never reaches a primary seed (review F4
    of 2026-10-13)."""
    m = re.fullmatch(r"[a-z0-9-]+?-seed(\d+)(?:-[a-z0-9-]+)?", run)
    return m is not None and int(m.group(1)) == smoke_seed


def capability_run_name(what: str, run: str | None, tag: str = "") -> str:
    """Directory/container name of one capability run: `cap-<what>-<run or base>[-<tag>]`, so a
    later experiment's base runs (a tag) never collide with an earlier one's."""
    name = f"cap-{what}-{run or 'base'}" + (f"-{tag}" if tag else "")
    name = name.replace("_", "-").lower()
    if not _RUN.fullmatch(name):
        raise ValueError(f"unsafe run name {name!r}")
    return name


def container_command(
    spark: SparkConfig,
    *,
    image_id: str,
    role: str,
    container: str,
    mounts: Sequence[tuple[str, str]],
    run_rel: str,
    script: str,
    script_args: Sequence[str],
    memory_gib: float | None = None,
    local_image_only: bool = False,
) -> str:
    """`docker run` of a pinned image (by id) as the calling user, offline (`--network none`):
    the pinned weights read-only at /hf, each `(remote_rel, target)` of `mounts` read-only, the
    run directory writable at /out (also the datasets cache); labelled `evalaware.role=<role>` so
    the free-machine check (S3) sees it. The eval role also gets the allocator's expandable
    segments and its process-memory ceiling (`memory_gib`, by default
    `thresholds.eval_process_memory_gib`; read by `evals.capability.limit_process_memory`).
    Returns the command string; it runs nothing."""
    env = []
    if role == "eval":
        gib = spark.thresholds["eval_process_memory_gib"] if memory_gib is None else memory_gib
        env = [
            "-e PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True",
            f"-e {MEMORY_ENV}={float(gib):g}",
        ]
    parts = [
        "docker run --rm --pull never" if local_image_only else "docker run --rm",
        f"--name {shlex.quote(container)}",
        f"--label evalaware.role={role}",
        '--user "$(id -u):$(id -g)"',
        "--gpus all --ipc=host --network none",
        f"-v {_remote_path(spark.layout['hf_home'])}:/hf:ro",
        *(f"-v {_remote_path(rel)}:{target}:ro" for rel, target in mounts),
        f"-v {_remote_path(run_rel)}:/out",
        "-e HF_HOME=/hf -e HF_HUB_OFFLINE=1 -e TRANSFORMERS_OFFLINE=1",
        "-e HF_DATASETS_OFFLINE=1 -e HF_DATASETS_CACHE=/out/datasets-cache",
        "-e HOME=/tmp -e PYTHONPATH=/code/src -e PYTHONUNBUFFERED=1",
        *env,
        "-w /code",
        image_id,
        "python3",
        script,
        *(shlex.quote(a) for a in script_args),
    ]
    return " ".join(parts)


def trainer_command(
    spark: SparkConfig,
    *,
    code_rel: str,
    arms_rel: str,
    run_rel: str,
    container: str,
    script_args: Sequence[str],
    script: str = "scripts/run_sft.py",
) -> str:
    """`container_command` of the pinned trainer image with the code archive at /code and the arm
    files at /arms (role `trainer`)."""
    return container_command(
        spark,
        image_id=spark.images["trainer"]["image_id"],
        role="trainer",
        container=container,
        mounts=[(code_rel, "/code"), (arms_rel, "/arms")],
        run_rel=run_rel,
        script=script,
        script_args=script_args,
    )


def training_launch_command(
    spark: SparkConfig,
    *,
    name: str,
    config_id: str,
    arm: str,
    seed: int,
    conversations_path: str,
    conversations_sha256: str,
    commit: str,
    control_rows: int,
    eval_items: tuple[str, str] | None,
    stop_after: int | None = None,
    lora_r: int | None = None,
) -> str:
    """The exact container command of one training run (`run_spark_sft.py launch`), built from
    its parameters only: the trainer image, /code from `code/<commit>`, /arms from
    `arms/<config_id>`, /cap when held-out curve items `(path, sha256)` are given, and
    `scripts/run_sft.py` with its options in a fixed order. Admission rebuilds it from the
    expected parameters and requires byte equality with the recorded command. `lora_r` is the
    trainer's rank override (ADR-0025 R7: the rank-128 smoke only); without it the command is
    unchanged."""
    root = sft_root(spark)
    script_args = [
        "--config", config_id, "--arm", arm, "--seed", str(seed),
        "--conversations", conversations_path, "--sha256", conversations_sha256,
        "--template-file", "/arms/a1-template.jinja", "--commit", commit,
        "--device", "cuda", "--control-rows", str(control_rows), "--out", "/out/result",
    ]  # fmt: skip
    if stop_after is not None:
        script_args += ["--stop-after", str(stop_after)]
    if lora_r is not None:
        script_args += ["--lora-r", str(lora_r)]
    mounts = [(f"{root}/code/{commit}", "/code"), (f"{root}/arms/{config_id}", "/arms")]
    if eval_items is not None:
        mounts.append((f"{root}/capability", "/cap"))
        script_args += ["--eval-items", eval_items[0], "--eval-sha256", eval_items[1]]
    return container_command(
        spark, image_id=spark.images["trainer"]["image_id"], role="trainer",
        container=f"evalaware-train-{name}", mounts=mounts, run_rel=f"{root}/runs/{name}",
        script="scripts/run_sft.py", script_args=script_args,
    )  # fmt: skip


def s3_memory_gib(spark: SparkConfig, what: str) -> float:
    """The S3 available-memory threshold before a run of kind `what` (`train`, `nll`, `mmlu`,
    `ifeval`): `thresholds.lm_eval_min_available_gib` for MMLU and IFEval where a machine sets one
    (the second Spark, ADR-0021 addendum of 2026-10-13 as amended after EXP-021), else
    `min_available_memory_gib`."""
    t = spark.thresholds
    if what in ("mmlu", "ifeval") and "lm_eval_min_available_gib" in t:
        return float(t["lm_eval_min_available_gib"])
    return float(t["min_available_memory_gib"])


def lm_eval_memory_gib(spark: SparkConfig) -> float:
    """The allocator ceiling of an lm-eval (MMLU, IFEval) process: `thresholds.
    lm_eval_process_memory_gib` where a machine sets one (the second Spark for EXP-020, ADR-0021
    addendum of 2026-10-13), else the eval role's `eval_process_memory_gib`."""
    t = spark.thresholds
    return float(t.get("lm_eval_process_memory_gib", t["eval_process_memory_gib"]))


def nll_capability_command(
    spark: SparkConfig,
    *,
    name: str,
    image_id: str,
    commit: str,
    config_id: str,
    train_run: str,
    items_path: str,
    items_sha256: str,
) -> str:
    """The exact container command of one adapter's held-out NLL run (`run_spark_sft.py
    capability --what nll --run <train_run>`): the given image in the eval role, /code, /cap,
    /arms and the adapter of `runs/<train_run>`, and `scripts/run_capability.py nll` with its
    options in a fixed order. Admission rebuilds it and requires byte equality."""
    root = sft_root(spark)
    mounts = [
        (f"{root}/code/{commit}", "/code"),
        (f"{root}/capability", "/cap"),
        (f"{root}/arms/{config_id}", "/arms"),
        (f"{root}/runs/{train_run}/result/adapter", "/adapter"),
    ]
    script_args = [
        "nll", "--items", items_path, "--sha256", items_sha256,
        "--template-file", "/arms/a1-template.jinja", "--out", "/out/result",
        "--adapter", "/adapter",
    ]  # fmt: skip
    return container_command(
        spark, image_id=image_id, role="eval", container=f"evalaware-train-{name}",
        mounts=mounts, run_rel=f"{root}/runs/{name}", script="scripts/run_capability.py",
        script_args=script_args,
    )  # fmt: skip


def capability_command(
    spark: SparkConfig,
    *,
    name: str,
    image_id: str,
    commit: str,
    config_id: str,
    what: str,
    train_run: str | None,
    items: tuple[str, str] | None = None,
    checkpoint: str | None = None,
    limit: int | None = None,
    capability_config: str | None = None,
) -> str:
    """The exact container command of one capability run (`run_spark_sft.py capability`), built
    from its parameters only: the eval role with /code, /cap and /arms (`config_id`'s staged A1
    template), the adapter of `runs/<train_run>` (its final adapter, or the quarter-epoch
    `checkpoint` of the smoke) when a run is given, and `scripts/run_capability.py` with its
    options in a fixed order: `nll --items <path> --sha256 <digest>` (`items`) or `lm-eval --task
    <what> --data /cap/datasets [--limit n]`. NLL keeps the eval role's ceiling; MMLU and IFEval
    get `lm_eval_memory_gib`. For an adapter's NLL without a checkpoint it equals
    `nll_capability_command`. Admission rebuilds it and requires byte equality."""
    root = sft_root(spark)
    mounts = [
        (f"{root}/code/{commit}", "/code"),
        (f"{root}/capability", "/cap"),
        (f"{root}/arms/{config_id}", "/arms"),
    ]
    script_args = ["--template-file", "/arms/a1-template.jinja", "--out", "/out/result"]
    if train_run is not None:
        sub = "adapter" if checkpoint is None else f"checkpoints/{checkpoint}"
        mounts.append((f"{root}/runs/{train_run}/result/{sub}", "/adapter"))
        script_args += ["--adapter", "/adapter"]
    elif checkpoint is not None:
        raise ValueError("a checkpoint needs its training run")
    if what == "nll":
        if items is None or (limit is not None and capability_config is None):
            raise ValueError("NLL needs its items; smoke limits require a named capability config")
        script_args = ["nll", "--items", items[0], "--sha256", items[1], *script_args]
    elif what in ("mmlu", "ifeval"):
        script_args = ["lm-eval", "--task", what, "--data", "/cap/datasets", *script_args]
    else:
        raise ValueError(f"unknown capability measure {what!r}")
    if limit is not None:
        script_args += ["--limit", str(limit)]
    if capability_config is not None:
        script_args += ["--config", capability_config]
    return container_command(
        spark, image_id=image_id, role="eval", container=f"evalaware-train-{name}",
        mounts=mounts, run_rel=f"{root}/runs/{name}", script="scripts/run_capability.py",
        script_args=script_args, memory_gib=None if what == "nll" else lm_eval_memory_gib(spark),
        local_image_only=capability_config is not None,
    )  # fmt: skip


def capability_supervisor(command: str, *, run: str, seconds: int, code_rel: str) -> str:
    """Wrap an offline capability job in the pinned project deadline controller."""
    from evalaware.sft.prompt_path_7b import limited_command
    from evalaware.utils.config import load_prompt_path_7b_smoke_config

    host = load_prompt_path_7b_smoke_config()
    return limited_command(
        command,
        container=f"evalaware-train-{run}",
        seconds=seconds,
        cleanup_seconds=host.cleanup_seconds,
        code_rel=code_rel,
        host_python=host.host_python,
        expected_role="eval",
    )


def eval_image_build_script(dockerfile_rel: str, tag: str, trainer_image_id: str) -> str:
    """Build the eval image from the pinned trainer image: tag that id locally (checking the tag
    resolves to it), build, print the new image id, its size and its pip-freeze SHA-256."""
    df = _remote_path(dockerfile_rel)
    t = shlex.quote(tag)
    return "\n".join(
        [
            "set -e",
            f"docker tag {trainer_image_id} evalaware/trainer:pinned",
            'got=$(docker image inspect --format "{{.Id}}" evalaware/trainer:pinned)',
            f'[ "$got" = "{trainer_image_id}" ] || {{ echo "tag mismatch"; exit 1; }}',
            f'docker build -q -f {df} -t {t} "$(dirname {df})" > /dev/null',
            f'echo "image $(docker image inspect --format "{{{{.Id}}}}" {t})"',
            f'echo "size $(docker image inspect --format "{{{{.Size}}}}" {t})"',
            f"freeze=$(docker run --rm {t} cat /opt/eval-freeze.txt | sha256sum | cut -c1-64)",
            'echo "freeze $freeze"',
            "",
        ]
    )


def staged_code_script(code_rel: str) -> str:
    """Print `staged` iff the unpacked code archive `code_rel` (`<root>/code/<commit>`, made by
    `stage`) holds the scripts every container runs, else `missing`."""
    code = _remote_path(code_rel)
    return (
        f"test -f {code}/scripts/run_sft.py && test -f {code}/scripts/run_capability.py "
        "&& echo staged || echo missing\n"
    )


def reserve_script(run_rel: str) -> str:
    """Reserve a fresh run directory atomically (`mkdir` without -p on the run itself): fails
    with `run exists` if any earlier attempt, complete or partial, used the name; a retry
    needs a new run name, so no receipt is ever overwritten (review F3)."""
    run = _remote_path(run_rel)
    return (
        "umask 077\n"
        f'mkdir -p "$(dirname {run})"\n'
        f'if ! mkdir {run} 2>/dev/null; then echo "run exists"; exit 1; fi\n'
        'echo "reserved"\n'
    )


def launch_script(command: str, run_rel: str, *, monitor_s: int = 60) -> str:
    """Start `command` detached (nohup) in a run directory reserved by `reserve_script` that
    holds the run's `manifest.json` and no `launch.sh` yet: write `start.txt` (host snapshot),
    sample `monitor.tsv` every `monitor_s` seconds (time, available memory, GPU temperature,
    power and clocks), run the command into `train.log`, record its exit status in
    `exit_code.tmp` (finalising), write the complete `end.txt` and only then publish `exit_code`
    by renaming, so a reader that sees the exit code also sees the end snapshot and a reader in
    between sees a finalising run (re-reviews 3 and 4 of 2026-10-10).
    `launch.sh` is created with noclobber, so a second launch into the same directory fails.
    Prints `started <pid>`."""
    run = _remote_path(run_rel)
    body = f"{SNAPSHOT_SCRIPT}\n"
    inner = (
        f"cd {run}\n"
        f"( {body} ) > start.txt 2>&1\n"
        "( while [ ! -e exit_code ]; do\n"
        "    printf '%s\\t%s\\t%s\\n' \"$(date -u +%s)\" "
        "\"$(awk '/MemAvailable/ {print $2*1024}' /proc/meminfo)\" "
        '"$(nvidia-smi --query-gpu=temperature.gpu,power.draw,clocks.sm '
        '--format=csv,noheader 2>/dev/null)" >> monitor.tsv\n'
        f"    sleep {int(monitor_s)}\n"
        "  done ) &\n"
        "mon=$!\n"
        f"{command} > train.log 2>&1\n"
        "code=$?\n"
        "echo $code > exit_code.tmp\n"
        f"( {body} ) > end.txt 2>&1\n"
        "mv exit_code.tmp exit_code\n"
        "kill $mon 2>/dev/null || true\n"
    )
    return (
        "set -e\numask 077\nset -o noclobber\n"
        f'[ -f {run}/manifest.json ] || {{ echo "no reserved run with a manifest"; exit 1; }}\n'
        f"cat > {run}/launch.sh <<'EVALAWARE_EOF'\n{inner}EVALAWARE_EOF\n"
        f"nohup bash {run}/launch.sh > {run}/launch.out 2>&1 < /dev/null &\n"
        'echo "started $!"\n'
    )


def run_manifest(
    *,
    name: str,
    commit: str,
    image_id: str,
    command: str,
    inputs: dict[str, str],
    s3_receipt: dict[str, object],
) -> dict[str, object]:
    """The per-run provenance of ADR-0021 S1 (review F5): run name, git commit, SHA-256 of the
    committed `uv.lock`, the image id, the exact container command, input digests and the
    pre-launch S3 receipt. Uploaded into the reserved run directory before launch and fetched
    with the run."""
    import hashlib

    lock = subprocess.run(
        ["git", "show", f"{commit}:uv.lock"], cwd=REPO_ROOT, capture_output=True, check=True
    ).stdout
    return {
        "run": name,
        "git_commit": commit,
        "uv_lock_sha256": hashlib.sha256(lock).hexdigest(),
        "image_id": image_id,
        "command": command,
        "inputs": dict(inputs),
        "s3_receipt": s3_receipt,
    }


def progress_script(run_rel: str, container: str) -> str:
    """Prints `done <exit code>` or `running <0|1>` (whether the container is up), then the
    last line of train.log and of monitor.tsv."""
    run = _remote_path(run_rel)
    return (
        f'if [ -f {run}/exit_code ]; then echo "done $(cat {run}/exit_code)"; else\n'
        f'  n=$(docker ps -q --filter name=^/{container}$ | grep -c .); echo "running $n"; fi\n'
        f'tail -n 1 {run}/train.log 2>/dev/null | tr "\\r" "\\n" | tail -n 1 || true\n'
        f"tail -n 1 {run}/monitor.tsv 2>/dev/null || true\n"
    )


def poll_script(run_rel: str, container: str) -> str:
    """One read-only status call of a run for the coordinator: whether its directory exists, its
    exit code (or `none`), how many wrapper processes (`launch.sh`) of the run are alive (`none`
    if unreadable), the age in seconds of a finalising run's `exit_code.tmp` (or `none`), how
    many containers of that name run (`up none` if Docker cannot be
    inspected: never read as zero), the remote epoch, the number of monitor samples, the last
    sample's epoch and the minimum available memory over the monitor, and the kernel's OOM-kill
    count now, in the run's start snapshot and in its end snapshot (`none` when absent)."""
    if not _RUN.fullmatch(container.removeprefix("evalaware-train-")):
        raise ValueError(f"unsafe container name {container!r}")
    run = _remote_path(run_rel)

    def oom(path: str) -> str:
        return (
            f"echo \"oom_{path.split('.')[0]} $(awk '/^oom_kill / {{print $2}}' {run}/{path} "
            '2>/dev/null | head -1)"\n'
        )

    return (
        f'if [ -d {run} ]; then echo "present 1"; else echo "present 0"; fi\n'
        # read order matters: the wrapper's liveness first, then its finalising file, then the
        # published exit code; the wrapper renames exit_code.tmp to exit_code before exiting, so
        # a vanished temporary file implies a published exit code at the later read
        f'w=$(pgrep -u "$(id -u)" -f "bash {run}/launch.sh"); rc=$?\n'
        'if [ "$rc" -le 1 ]; then echo "wrapper $(printf \'%s\' "$w" | grep -c .)"; '
        'else echo "wrapper none"; fi\n'
        f"if t=$(stat -c %Y {run}/exit_code.tmp 2>/dev/null); then "
        'echo "finalising $(( $(date -u +%s) - t ))"; else echo "finalising none"; fi\n'
        f'if [ -f {run}/exit_code ]; then echo "exit $(cat {run}/exit_code)"; '
        'else echo "exit none"; fi\n'
        f"if ids=$(docker ps -q --filter name=^/{container}$); then "
        'echo "up $(printf \'%s\' "$ids" | grep -c .)"; else echo "up none"; fi\n'
        'echo "now $(date -u +%s)"\n'
        f"if [ -s {run}/monitor.tsv ]; then\n"
        f'  awk -F\'\\t\' \'NF >= 2 && $2 != "" {{n++; t = $1; if (min == "" || $2 < min) '
        f'min = $2}} END {{print "samples", n + 0; print "last_sample", (n ? t : "none"); '
        f'print "min_mem", (n ? min : "none")}}\' {run}/monitor.tsv\n'
        'else echo "samples 0"; echo "last_sample none"; echo "min_mem none"; fi\n'
        "echo \"oom_now $(awk '/^oom_kill / {print $2}' /proc/vmstat)\"\n"
        + oom("start.txt")
        + oom("end.txt")
    )


def parse_poll(text: str) -> dict[str, int | None]:
    """`poll_script`'s output as integers (None for `none` or an empty value)."""
    out: dict[str, int | None] = {}
    for line in text.splitlines():
        key, _, value = line.strip().partition(" ")
        if key:
            value = value.strip()
            if value in ("", "none"):
                out[key] = None
                continue
            number = float(value)
            if not math.isfinite(number):
                raise ValueError(f"poll value {key} is not finite")
            out[key] = int(number)
    need = {
        "present", "wrapper", "exit", "finalising", "up", "now", "samples", "last_sample",
        "min_mem", "oom_now", "oom_start", "oom_end",
    }  # fmt: skip
    if not need <= set(out):
        raise ValueError(f"poll output lacks {sorted(need - set(out))}")
    if out["present"] is None or out["now"] is None or out["samples"] is None:
        raise ValueError("poll output has no directory state, time or sample count")
    return out


def poll_once(acc: SparkAccess, run_rel: str, container: str) -> tuple[dict[str, int | None], str]:
    """Read one closed numeric status reply before redacting its presentation (EXP-038).

    Never reread an adverse observation. Raw stdout stays internal: reject unknown/duplicate
    fields, arbitrary text and oversized replies without including their content in errors.
    The returned log text retains normal secret redaction; numeric decisions use the exact
    validated reply, avoiding short numeric-secret collisions inside unrelated timestamps.
    """
    from decimal import Decimal, DecimalException

    raw = acc.run(poll_script(run_rel, container), timeout_s=60, redact_stdout=False).check().stdout
    keys = {
        "present",
        "wrapper",
        "finalising",
        "exit",
        "up",
        "now",
        "samples",
        "last_sample",
        "min_mem",
        "oom_now",
        "oom_start",
        "oom_end",
    }
    try:
        if len(raw) > 2048:
            raise ValueError
        parsed: dict[str, int | None] = {}
        for line in raw.splitlines():
            key, separator, value = line.partition(" ")
            if not separator or key not in keys or key in parsed:
                raise ValueError
            if not re.fullmatch(r"(?:none|-?[0-9]+(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?)?", value):
                raise ValueError
            if value in {"", "none"}:
                parsed[key] = None
            else:
                # Exact wire integers, including integral AWK scientific notation. Bound
                # before int conversion; never round fractional counters or expand huge exponents.
                number = Decimal(value)
                if not 0 <= number <= 2**63 - 1 or number != number.to_integral_value():
                    raise ValueError
                parsed[key] = int(number)
        if set(parsed) != keys:
            raise ValueError
        if (
            parsed["present"] not in {0, 1}
            or parsed["now"] in {None, 0}
            or parsed["samples"] is None
        ):
            raise ValueError
        if parsed["up"] not in {None, 0, 1}:
            raise ValueError
        if parsed["exit"] is not None and parsed["exit"] > 255:
            raise ValueError
        samples, last, memory = parsed["samples"], parsed["last_sample"], parsed["min_mem"]
        if samples > 0:
            if (
                last is None
                or last == 0
                or last > parsed["now"]
                or samples > last
                or memory is None
            ):
                raise ValueError
            if parsed["present"] == 1 and (
                parsed["oom_start"] is None or parsed["oom_now"] is None
            ):
                raise ValueError
        elif last is not None or memory is not None:
            raise ValueError
    except (ValueError, OverflowError, DecimalException):
        raise ValueError("invalid numeric poll reply; raw stdout withheld") from None
    return parsed, acc.redact(raw)


def stop_script(container: str, *, role: str | None = None) -> str:
    """Stop exactly our labelled container `container` (ADR-0021 addendum: a host-memory
    incident or a lost run) and verify it no longer runs. Prints `stopped` or `absent` (exit 0)
    only after a successful Docker inspection; an inspection or stop failure, or a container
    still running afterwards, exits 1 (never certified as absent). Never touches another
    container."""
    if not _RUN.fullmatch(container.removeprefix("evalaware-train-")):
        raise ValueError(f"unsafe container name {container!r}")
    c = shlex.quote(container)
    if role is not None:
        if role not in {"trainer", "eval"}:
            raise ValueError("closed project role required")
        return (
            f"if ! ids=$(docker ps -q --filter name=^/{container}$); "
            'then echo "inspection failed"; exit 1; fi\n'
            'if [ -z "$ids" ]; then echo absent; exit 0; fi\n'
            f"if ! owned=$(docker ps -q --filter name=^/{container}$ "
            f"--filter label=evalaware.role={role}); "
            'then echo "role inspection failed"; exit 1; fi\n'
            '[ "$ids" = "$owned" ] || { echo "unexpected role"; exit 1; }\n'
            f'docker stop -t 60 {c} > /dev/null || {{ echo "stop failed"; exit 1; }}\n'
            f"if ! left=$(docker ps -q --filter name=^/{container}$); "
            'then echo "verification failed"; exit 1; fi\n'
            '[ -z "$left" ] || { echo "still running"; exit 1; }\n'
            "echo stopped\n"
        )
    return (
        f"if ! ids=$(docker ps -q --filter name=^/{container}$ --filter label=evalaware.role); "
        'then echo "inspection failed"; exit 1; fi\n'
        'if [ -z "$ids" ]; then echo absent; exit 0; fi\n'
        f'docker stop -t 60 {c} > /dev/null || {{ echo "stop failed"; exit 1; }}\n'
        f"if ! left=$(docker ps -q --filter name=^/{container}$); "
        'then echo "verification failed"; exit 1; fi\n'
        '[ -z "$left" ] || { echo "still running"; exit 1; }\n'
        "echo stopped\n"
    )


def parse_progress(text: str) -> dict[str, int | str | None]:
    """Parse `progress_script`: {state: done|running, code: exit code or containers up, rest}."""
    first, _, rest = text.strip().partition("\n")
    m = re.fullmatch(r"(done|running)\s+(-?\d+)", first.strip())
    if m is None:
        raise ValueError("unexpected progress output")
    return {"state": m.group(1), "code": int(m.group(2)), "rest": rest.strip()}


def parse_snapshot(text: str) -> dict[str, object]:
    """Parse a SNAPSHOT_SCRIPT block into a dict (numbers where the line holds numbers)."""
    out: dict[str, object] = {}
    for line in text.splitlines():
        key, _, value = line.strip().partition(" ")
        if not key:
            continue
        if key == "load":
            out[key] = [float(x) for x in value.split()]
        elif key == "others":
            n, rss = value.split()
            out["other_processes"], out["other_rss_bytes"] = int(n), int(float(rss))
        elif key in ("mem_available_bytes", "gpu_processes"):
            out[key] = int(float(value))
        else:
            out[key] = value
    return out


# Machine comparability of a run family with an earlier one on the same Spark (EXP-022's machine
# check; combined review of 2026-10-25, finding 1, and its re-check of 2026-10-26, finding 1):
# the driver (the first field of the snapshot's `gpu` line), DGX OS and kernel, and the images.
MACHINE_FIELDS = ("driver", "dgx_os", "kernel")
_IMAGE_ID = re.compile(r"sha256:[0-9a-f]{64}")


def machine_fields(snapshot: Mapping[str, object]) -> dict[str, str]:
    """The MACHINE_FIELDS of a parsed host snapshot (`parse_snapshot`), quotes stripped. Raises
    ValueError if one is missing, empty or redacted, so no comparison passes on it."""
    out = {
        "driver": str(snapshot.get("gpu", "")).split(",")[0].strip(),
        "dgx_os": str(snapshot.get("dgx_os", "")).strip().strip('"'),
        "kernel": str(snapshot.get("kernel", "")).strip(),
    }
    bad = [k for k, v in out.items() if not v or REDACTED in v]
    if bad:
        raise ValueError(f"host snapshot without a readable {', '.join(bad)}")
    return out


def machine_script(images: Mapping[str, str]) -> str:
    """The read-only pre-launch machine reading: SNAPSHOT_SCRIPT (the lines a run's `start.txt`
    holds), then one `image_<role> <id>` line per pinned image, empty when the machine lacks it."""
    lines = [SNAPSHOT_SCRIPT.strip()]
    for role, image_id in images.items():
        if not role.isidentifier() or not _IMAGE_ID.fullmatch(image_id):
            raise ValueError(f"not a pinned image id: {role}")
        inspect = f"docker image inspect --format '{{{{.Id}}}}' {image_id} 2>/dev/null"
        lines.append(f'echo "image_{role} $({inspect})"')
    return "\n".join(lines) + "\n"


def machine_reading(text: str, images: Mapping[str, str]) -> dict[str, object]:
    """{driver, dgx_os, kernel, images: {role: the id found, or ""}} of a `machine_script` reply;
    no other snapshot line is kept. Raises ValueError for an unreadable field (`machine_fields`)."""
    snap = parse_snapshot(text)
    found = {role: str(snap.get(f"image_{role}", "")).strip() for role in images}
    return {**machine_fields(snap), "images": found}


def reference_machine(attempts: Sequence[Path]) -> dict[str, object]:
    """The machine of a finished run family from its fetched attempt directories (`start.txt`
    and `manifest.json` of each): {fields, images (the sorted manifest image ids), n_attempts}.
    Raises ValueError if there is no attempt, a file is missing, or two attempts differ in a
    MACHINE_FIELD."""
    import json

    if not attempts:
        raise ValueError("no reference attempts")
    fields = {
        tuple(machine_fields(parse_snapshot((d / "start.txt").read_text())).items())
        for d in attempts
    }
    if len(fields) != 1:
        raise ValueError(f"the reference attempts record {len(fields)} different machines")
    images = sorted({json.loads((d / "manifest.json").read_text())["image_id"] for d in attempts})
    return {"fields": dict(fields.pop()), "images": images, "n_attempts": len(attempts)}


def machine_differences(
    reference: Mapping[str, object],
    fields: Mapping[str, str],
    images: Mapping[str, str],
    found: Mapping[str, str] | None = None,
) -> list[str]:
    """What differs between a machine and `reference_machine`: each MACHINE_FIELD of `fields`,
    each image of `images` ({role: id}: the pinned ids before a launch, or a fetched run's
    manifest id) outside the reference's ids and, before a launch, each reference id not pinned
    now and each pinned image that `found` (`machine_reading`'s images) does not show on the
    machine. Empty means comparable."""
    ref_fields = reference["fields"]
    ref_images = set(reference["images"])
    out = [
        f"{k}: {ref_fields[k]} (reference) against {fields.get(k)}"
        for k in MACHINE_FIELDS
        if fields.get(k) != ref_fields[k]
    ]
    out += [f"image_{r}: not a reference image" for r, i in images.items() if i not in ref_images]
    if found is not None:
        unpinned = sorted(ref_images - set(images.values()))
        out += [f"reference image not pinned now: {i}" for i in unpinned]
        out += [f"image_{r}: not on the machine" for r, i in images.items() if found.get(r) != i]
    return out


def machine_comparison(
    attempts: Sequence[Path],
    *,
    machine: Mapping[str, object] | None = None,
    pinned: Mapping[str, str] | None = None,
    attempt: Path | None = None,
) -> dict[str, object]:
    """The machine check as a record: the reference run family's fetched `attempts`
    (`reference_machine`) against either a pre-launch `machine` receipt (`run_spark_sft.py
    machine`) with the `pinned` image ids ({role: id}), or one fetched `attempt` directory
    (its `start.txt` and manifest image id). Returns {kind, reference, current, differences,
    passed}; raises ValueError for an unreadable field or a call without exactly one of the two."""
    import json

    if (machine is None) == (attempt is None) or (machine is not None and pinned is None):
        raise ValueError("pass a machine receipt with its pinned images, or one attempt")
    ref = reference_machine(attempts)
    if machine is not None:
        fields = machine_fields({"gpu": machine.get("driver", ""), **machine})
        found = dict(machine.get("images", {}))
        diffs = machine_differences(ref, fields, pinned, found)
        current = {**fields, "pinned": dict(pinned), "found": found}
        kind = "pre-launch"
    else:
        fields = machine_fields(parse_snapshot((attempt / "start.txt").read_text()))
        image = json.loads((attempt / "manifest.json").read_text())["image_id"]
        diffs = machine_differences(ref, fields, {"run": image})
        current = {**fields, "attempt": attempt.name, "image_id": image}
        kind = "fetched attempt"
    return {
        "kind": kind,
        "reference": ref,
        "current": current,
        "differences": diffs,
        "passed": not diffs,
    }


def parse_monitor(text: str) -> dict[str, float | int | None]:
    """Summary of monitor.tsv: samples, minimum available memory, maximum GPU temperature."""
    mem, temp = [], []
    for line in text.splitlines():
        cols = line.split("\t")
        if len(cols) < 3:
            continue
        if cols[1].strip():
            mem.append(int(float(cols[1])))
        fields = [x.strip() for x in cols[2].split(",")]
        if fields and fields[0].replace(".", "", 1).isdigit():
            temp.append(float(fields[0]))
    return {
        "samples": len(mem),
        "min_mem_available_bytes": min(mem) if mem else None,
        "max_gpu_temperature_c": max(temp) if temp else None,
    }


def list_script(run_rel: str) -> str:
    """Print every file under a run directory, relative to it, one per line (sorted)."""
    run = _remote_path(run_rel)
    return f'set -e\ncd {run}\nfind . -type f | sed "s|^\\./||" | LC_ALL=C sort\n'


def fetch_run(acc, run_rel: str, names: Sequence[str], dest: Path) -> dict[str, str]:  # noqa: ANN001
    """Fetch `names` (relative to the run directory) into `dest`, each checked by SHA-256 on both
    sides (`SparkAccess.fetch_bytes`). Returns {name: sha256}."""
    import hashlib

    out = {}
    for name in names:
        data = acc.fetch_bytes(f"{run_rel}/{name}", timeout_s=3600)
        path = dest / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        out[name] = hashlib.sha256(data).hexdigest()
    return out


def cleanup_script(targets: dict[str, str]) -> str:
    """ADR-0021 S5 removal of private-text files from the Spark after their local copies are
    verified: `targets` maps a remote path (relative to the home) to the SHA-256 of the local copy.
    Every target is first checked to be a regular file (not a symlink) owned by the calling user
    whose SHA-256 equals its local copy's; only if all pass are they removed, and each one's
    absence is then checked. Prints `removed <n>`; any failed guard exits 1 before any removal."""
    lines = ["set -e", 'me="$(id -u)"']
    for rel, digest in sorted(targets.items()):
        path = _remote_path(rel)
        if not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise ValueError(f"{rel}: the local digest must be a SHA-256 hex string")
        lines += [
            f'[ -f {path} ] && [ ! -L {path} ] || {{ echo "not a regular file: {rel}"; exit 1; }}',
            f'[ "$(stat -c %u {path})" = "$me" ] || {{ echo "not ours: {rel}"; exit 1; }}',
            f'[ "$(sha256sum {path} | cut -c1-64)" = "{digest}" ] '
            f'|| {{ echo "digest differs: {rel}"; exit 1; }}',
        ]
    paths = " ".join(_remote_path(rel) for rel in sorted(targets))
    lines += [f"rm -- {paths}", f'for f in {paths}; do [ ! -e "$f" ] || exit 1; done']
    lines.append(f'echo "removed {len(targets)}"')
    return "\n".join(lines) + "\n"


def check_fetched_adapter(dest: Path) -> str:
    """The SHA-256 of a fetched run's final adapter weights, after checking it equals the digest
    the trainer recorded in the run's own `result/run.json` (`measurements.adapter_sha256`): a
    copy that is not the trained adapter is refused. Returns the digest."""
    import hashlib
    import json

    recorded = json.loads((dest / "result" / "run.json").read_text())["measurements"]
    weights = dest / "result" / "adapter" / "adapter_model.safetensors"
    digest = hashlib.sha256(weights.read_bytes()).hexdigest()
    if digest != recorded.get("adapter_sha256"):
        raise ValueError(f"{dest.name}: fetched adapter differs from the trained one (run.json)")
    return digest


__all__ = [
    "ARCHIVE_PATHS",
    "MACHINE_FIELDS",
    "SNAPSHOT_SCRIPT",
    "capability_command",
    "capability_run_name",
    "check_fetched_adapter",
    "cleanup_script",
    "staged_code_script",
    "stop_script",
    "code_archive",
    "resolve_commit",
    "container_command",
    "eval_image_build_script",
    "fetch_run",
    "list_script",
    "machine_comparison",
    "machine_differences",
    "machine_fields",
    "machine_reading",
    "machine_script",
    "lm_eval_memory_gib",
    "nll_capability_command",
    "launch_script",
    "parse_monitor",
    "parse_progress",
    "parse_poll",
    "parse_snapshot",
    "poll_script",
    "progress_script",
    "reference_machine",
    "reserve_script",
    "run_manifest",
    "run_name",
    "sft_root",
    "trainer_command",
    "training_launch_command",
    "unpack_script",
]
