"""Access helper for the DGX Spark (ADR-0021 E1, rules S3, S4 and S6).

Commands run over SSH as `bash -s` with the script on stdin. The SSH command and password come from
the `.env` keys named in `configs/compute/dgx-spark.yaml`; the password reaches ssh through a
throw-away SSH_ASKPASS script that reads it from the child's environment, so it is never written to
disk or put on a command line. Every string the helper returns is redacted: each `.env` value, the
host, the port and the user are replaced by `<redacted>` (S6). `sudo` is never used.

The parsers and checks below are pure functions so that they can be unit-tested without the host.
"""

from __future__ import annotations

import base64
import hashlib
import os
import shlex
import stat
import subprocess
import tempfile
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

from dotenv import dotenv_values

from evalaware.utils.config import ServingConfig, SparkConfig
from evalaware.utils.paths import REPO_ROOT

GIB = 2**30
REDACTED = "<redacted>"
_MIN_SECRET_LEN = 3

# One remote call that prints what the S3/S4 checks need; parsed by parse_probe().
PROBE_SCRIPT = r"""
echo "@@df"; df -B1 --output=avail "$HOME" | tail -1
echo "@@mem"; grep MemAvailable /proc/meminfo
echo "@@gpu"; nvidia-smi --query-compute-apps=pid --format=csv,noheader
echo "@@vllm"; pgrep -u "$(id -u)" -f "vllm serve" | wc -l
echo "@@ours"; docker ps --filter label=evalaware.role --format '{{.ID}}' | wc -l
echo "@@load"; cut -d' ' -f1-3 /proc/loadavg
echo "@@driver"; nvidia-smi --query-gpu=driver_version,temperature.gpu,power.draw,clocks.sm \
  --format=csv,noheader
echo "@@end"
"""


@dataclass(frozen=True)
class RemoteResult:
    """Redacted outcome of one remote command."""

    returncode: int
    stdout: str
    stderr: str

    def check(self) -> RemoteResult:
        if self.returncode != 0:
            raise RuntimeError(f"remote command failed ({self.returncode}): {self.stderr[-2000:]}")
        return self


@dataclass(frozen=True)
class ProbeReading:
    """Values read by PROBE_SCRIPT (bytes for disk and memory)."""

    free_disk_bytes: int
    available_memory_bytes: int
    gpu_compute_processes: int
    our_vllm_processes: int
    our_containers: int
    load_average: tuple[float, float, float]
    gpu_status: str


def ssh_argv(ssh_command: str, connect_timeout_s: int) -> list[str]:
    """Split `ssh [options] <user>@<host>` and insert non-interactive options before the target.

    Returns the argv that ends with the target and `bash -s`, so the script goes on stdin.
    """
    toks = shlex.split(ssh_command)
    if not toks or Path(toks[0]).name != "ssh" or len(toks) < 2 or "@" not in toks[-1]:
        raise ValueError("the SSH command must look like `ssh [options] <user>@<host>`")
    extra = [
        "-o",
        f"ConnectTimeout={int(connect_timeout_s)}",
        "-o",
        "NumberOfPasswordPrompts=1",
        "-o",
        "ServerAliveInterval=30",
    ]
    return [*toks[:-1], *extra, toks[-1], "bash -s"]


def redaction_terms(env: Mapping[str, str | None], ssh_command: str) -> list[str]:
    """Strings to hide: every `.env` value plus the port, user and host of the SSH command.

    Returned longest first, so that a value containing another is replaced whole.
    """
    terms = {v for v in env.values() if v and len(v) >= _MIN_SECRET_LEN}
    toks = shlex.split(ssh_command)
    for i, tok in enumerate(toks[1:], start=1):
        if tok in ("-p", "-l") and i + 1 < len(toks):
            terms.add(toks[i + 1])
    target = toks[-1] if toks else ""
    terms.update(part for part in target.split("@") if part)
    return sorted((t for t in terms if len(t) >= _MIN_SECRET_LEN), key=len, reverse=True)


def redact(text: str, terms: list[str]) -> str:
    """Replace every term by REDACTED (terms must be longest first; see redaction_terms)."""
    for term in terms:
        text = text.replace(term, REDACTED)
    return text


def parse_probe(text: str) -> ProbeReading:
    """Parse PROBE_SCRIPT output into a ProbeReading; raises ValueError on a missing section."""
    sections: dict[str, list[str]] = {}
    current: str | None = None
    for line in text.splitlines():
        if line.startswith("@@"):
            current = line[2:].strip()
            sections[current] = []
        elif current is not None and line.strip():
            sections[current].append(line.strip())
    need = ("df", "mem", "gpu", "vllm", "ours", "load", "driver", "end")
    missing = [k for k in need if k not in sections]
    if missing:
        raise ValueError(f"probe output lacks sections {missing}")
    mem_fields = sections["mem"][0].split()
    if mem_fields[-1] != "kB":
        raise ValueError("MemAvailable is not in kB")
    gpu = [x for x in sections["gpu"] if not x.lower().startswith("no running")]
    load = tuple(float(x) for x in sections["load"][0].split()[:3])
    return ProbeReading(
        free_disk_bytes=int(sections["df"][0]),
        available_memory_bytes=int(mem_fields[1]) * 1024,
        gpu_compute_processes=len(gpu),
        our_vllm_processes=int(sections["vllm"][0]),
        our_containers=int(sections["ours"][0]),
        load_average=load,  # type: ignore[arg-type]
        gpu_status=" ".join(sections["driver"]),
    )


def disk_guard(free_bytes: int, planned_bytes: int, min_free_gib: float) -> tuple[bool, float]:
    """Rule S4: is at least `min_free_gib` left after writing `planned_bytes`?

    Returns (ok, GiB left afterwards).
    """
    left = (free_bytes - planned_bytes) / GIB
    return left >= min_free_gib, left


def free_machine_failures(
    reading: ProbeReading, min_available_memory_gib: float, *, allow_our_servers: bool = False
) -> list[str]:
    """Rule S3: reasons the machine is not free (empty list = free).

    `allow_our_servers` relaxes the "no vLLM of ours" and GPU-process conditions for serving
    sessions, which start their own servers; training checks never pass it.
    """
    failures = []
    if not allow_our_servers and reading.gpu_compute_processes > 0:
        failures.append(f"{reading.gpu_compute_processes} GPU compute process(es) running")
    mem_gib = reading.available_memory_bytes / GIB
    if mem_gib < min_available_memory_gib:
        failures.append(f"available memory {mem_gib:.1f} GiB < {min_available_memory_gib} GiB")
    if not allow_our_servers and (reading.our_vllm_processes or reading.our_containers):
        failures.append("a vLLM process or container of ours is running")
    return failures


class SparkAccess:
    """Run redacted commands on the Spark with the `.env` access keys (ADR-0021 S6)."""

    def __init__(self, config: SparkConfig, env: Mapping[str, str | None] | None = None) -> None:
        self.config = config
        self._env = dict(env) if env is not None else dotenv_values(REPO_ROOT / ".env")
        cmd = self._env.get(config.access["ssh_command_env"])
        if not cmd:
            raise KeyError(f"`.env` lacks {config.access['ssh_command_env']}")
        self._argv = ssh_argv(cmd, config.access["connect_timeout_s"])
        self._terms = redaction_terms(self._env, cmd)

    def redact(self, text: str) -> str:
        return redact(text, self._terms)

    def run(
        self, script: str, *, timeout_s: float = 600, redact_stdout: bool = True
    ) -> RemoteResult:
        """Run `script` with bash on the Spark; returns the RemoteResult, redacted unless
        `redact_stdout` is False (only for `fetch_bytes`, whose stdout is base64 data that is
        never printed; redaction could corrupt it). stderr is always redacted."""
        password = self._env.get(self.config.access["password_env"]) or ""
        with tempfile.TemporaryDirectory() as tmp:
            askpass = Path(tmp) / "askpass.sh"
            askpass.write_text('#!/bin/sh\nprintf "%s\\n" "$EVALAWARE_SSH_PASSWORD"\n')
            askpass.chmod(stat.S_IRWXU)
            child_env = {
                **os.environ,
                "EVALAWARE_SSH_PASSWORD": password,
                "SSH_ASKPASS": str(askpass),
                "SSH_ASKPASS_REQUIRE": "force",
                "DISPLAY": os.environ.get("DISPLAY", ":0"),
            }
            proc = subprocess.run(
                self._argv,
                input=script,
                capture_output=True,
                text=True,
                timeout=timeout_s,
                env=child_env,
                check=False,
            )
        stdout = self.redact(proc.stdout) if redact_stdout else proc.stdout
        return RemoteResult(proc.returncode, stdout, self.redact(proc.stderr))

    def put_bytes(self, data: bytes, remote_rel: str, *, timeout_s: float = 600) -> str:
        """Write `data` to `$HOME/<remote_rel>` (parent directories created with umask 077) and
        check its SHA-256 on the Spark. Returns the digest."""
        digest = hashlib.sha256(data).hexdigest()
        path = _remote_path(remote_rel)
        script = (
            f'set -e\numask 077\nmkdir -p "$(dirname {path})"\n'
            f"base64 -d > {path} <<'EVALAWARE_EOF'\n"
            f"{base64.b64encode(data).decode()}\nEVALAWARE_EOF\n"
            f"sha256sum {path} | cut -d' ' -f1\n"
        )
        got = self.run(script, timeout_s=timeout_s).check().stdout.strip()
        if got != digest:
            raise RuntimeError(f"upload of {remote_rel} does not match its SHA-256")
        return digest

    def fetch_bytes(self, remote_rel: str, *, timeout_s: float = 600) -> bytes:
        """Read `$HOME/<remote_rel>` through an unredacted base64 channel and check its SHA-256
        against the digest computed on the Spark. Returns the bytes; nothing is printed."""
        path = _remote_path(remote_rel)
        script = f"set -e\nsha256sum {path} | cut -d' ' -f1\nbase64 -w0 {path}\necho\n"
        out = self.run(script, timeout_s=timeout_s, redact_stdout=False).check().stdout
        digest, _, payload = out.partition("\n")
        data = base64.b64decode(payload.strip())
        if hashlib.sha256(data).hexdigest() != digest.strip():
            raise RuntimeError(f"download of {remote_rel} does not match its SHA-256")
        return data

    def probe(self) -> ProbeReading:
        """Read the S3/S4 quantities in one call."""
        return parse_probe(self.run(PROBE_SCRIPT, timeout_s=120).check().stdout)


def _remote_path(remote_rel: str) -> str:
    """`$HOME/<remote_rel>` for a shell script; the relative path may not escape the home."""
    if remote_rel.startswith("/") or ".." in remote_rel.split("/") or not remote_rel:
        raise ValueError("remote paths are relative to the home and stay inside it")
    if not all(c.isalnum() or c in "/._-" for c in remote_rel):
        raise ValueError(f"unsafe remote path {remote_rel!r}")
    return f"$HOME/{remote_rel}"


def vllm_docker_command(
    config: SparkConfig,
    role: str,
    attempt_index: int,
    *,
    max_model_len: int,
    max_num_seqs: int,
    gpu_memory_utilization: float,
    extra_args: Sequence[str] = (),
) -> str:
    """Shell command that starts one vLLM server of `role` for backend attempt `attempt_index`.

    The container runs the pinned serving image by id, reads weights offline from the pinned
    revision in layout.hf_home (mounted read-only) and binds to 127.0.0.1 (S6). The port, the
    served alias and the API key are not in the command: they come from the 0600 files
    `<secrets>/<role>.conn` (PORT, ALIAS) and `<secrets>/<role>.env` (VLLM_API_KEY), which the
    caller creates on the Spark. Returns the command string; it runs nothing.
    """
    attempt = config.backend_order[role][attempt_index]
    pin = config.pin(attempt.weights)
    secrets = f"$HOME/{config.layout['secrets']}"
    env_flags = " ".join(f"-e {k}={shlex.quote(v)}" for k, v in sorted(attempt.env.items()))
    parts = [
        f". {secrets}/{role}.conn &&",
        "docker run -d",
        f"--name evalaware-{role}",
        f"--label evalaware.role={role}",
        f"--label evalaware.attempt={attempt_index}",
        "--gpus all --ipc=host --network host",
        f"-v $HOME/{config.layout['hf_home']}:/hf:ro",
        "-e HF_HOME=/hf -e HF_HUB_OFFLINE=1",
        env_flags,
        f"--env-file {secrets}/{role}.env",
        config.images["serving"]["image_id"],
        "vllm serve",
        shlex.quote(pin.repo),
        f"--revision {pin.revision}",
        '--served-model-name "$ALIAS"',
        '--host 127.0.0.1 --port "$PORT"',
        f"--moe-backend {attempt.moe_backend}",
        f"--max-model-len {int(max_model_len)}",
        f"--max-num-seqs {int(max_num_seqs)}",
        f"--gpu-memory-utilization {float(gpu_memory_utilization)}",
        "--language-model-only",
        "--generation-config vllm",
        *extra_args,
    ]
    return " ".join(p for p in parts if p)


def serving_command(config: SparkConfig, serving: ServingConfig, role: str) -> str:
    """`vllm_docker_command` for `role` with every server setting of the serving config
    (rewrite-serving.yaml): batch limits, memory fraction, KV dtype, prefix caching and seed."""
    spec = serving.roles[role]
    server = spec["server"]
    caching = (
        "--enable-prefix-caching"
        if server["enable_prefix_caching"]
        else "--no-enable-prefix-caching"
    )
    return vllm_docker_command(
        config,
        role,
        int(spec["attempt"]),
        max_model_len=int(server["max_model_len"]),
        max_num_seqs=int(server["max_num_seqs"]),
        gpu_memory_utilization=float(server["gpu_memory_utilization"]),
        extra_args=(
            f"--max-num-batched-tokens {int(server['max_num_batched_tokens'])}",
            f"--kv-cache-dtype {server['kv_cache_dtype']}",
            caching,
            f"--seed {int(server['seed'])}",
        ),
    )
