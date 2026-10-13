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
import json
import os
import re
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


class SparkUnreachableError(RuntimeError):
    """ssh exited 255 (or, for an alias-accessed machine, timed out): the Spark could not be
    reached (or refused the connection).
    A coordinator treats it as transient and retries at its next step. Carries no remote output
    (S6)."""


SSH_UNREACHABLE = 255  # ssh's exit status for connection, authentication and transport errors
TRANSPORT_EXIT = 75  # exit status of a CLI that stopped on SparkUnreachableError (EX_TEMPFAIL)


@dataclass(frozen=True)
class RemoteResult:
    """Redacted outcome of one remote command."""

    returncode: int
    stdout: str
    stderr: str

    def check(self) -> RemoteResult:
        if self.returncode == SSH_UNREACHABLE:
            raise SparkUnreachableError("ssh could not reach the Spark (exit 255)")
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


def ssh_argv(ssh_command: str, connect_timeout_s: int, *, alias: bool = False) -> list[str]:
    """Split `ssh [options] <user>@<host>` (or, with `alias`, `ssh <alias>` of the user's SSH
    config with key authentication; ADR-0021 addendum of 2026-10-10) and insert non-interactive
    options before the target. An alias never prompts: BatchMode fails instead of asking.

    Returns the argv that ends with the target and `bash -s`, so the script goes on stdin.
    """
    toks = shlex.split(ssh_command)
    if not toks or Path(toks[0]).name != "ssh" or len(toks) < 2:
        raise ValueError("the SSH command must look like `ssh [options] <target>`")
    if alias:
        if "@" in toks[-1] or not all(c.isalnum() or c in "._-" for c in toks[-1]):
            raise ValueError("an alias target must be a bare SSH config host name")
        auth = ["-o", "BatchMode=yes"]
    else:
        if "@" not in toks[-1]:
            raise ValueError("the SSH command must look like `ssh [options] <user>@<host>`")
        auth = ["-o", "NumberOfPasswordPrompts=1"]
    extra = [
        "-o",
        f"ConnectTimeout={int(connect_timeout_s)}",
        *auth,
        "-o",
        "ServerAliveInterval=30",
    ]
    return [*toks[:-1], *extra, toks[-1], "bash -s"]


def anchor_prologue(work_root: str | None) -> str:
    """Shell lines that make `$HOME` the work directory for one remote script (a machine whose
    layout lives under a dedicated work directory; ADR-0021 addendum of 2026-10-10), or "" for
    the first Spark (layout under the real home). The path must be absolute and exist; the
    script stops otherwise. The value comes from `.env` and is sent only on stdin."""
    if not work_root:
        return ""
    if not work_root.startswith("/") or ".." in work_root.split("/"):
        raise ValueError("the work root must be an absolute path without '..'")
    q = shlex.quote(work_root)
    return f'[ -d {q} ] || {{ echo "work root missing"; exit 1; }}\nexport HOME={q}\ncd "$HOME"\n'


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
    reading: ProbeReading,
    min_available_memory_gib: float,
    *,
    allow_our_servers: bool = False,
    max_other_gpu_processes: int = 0,
) -> list[str]:
    """Rule S3: reasons the machine is not free (empty list = free).

    `allow_our_servers` relaxes the "no vLLM of ours" and GPU-process conditions for serving
    sessions, which start their own servers; training checks never pass it.
    `max_other_gpu_processes` tolerates that many GPU compute processes while none of ours runs
    (a shared second machine, ADR-0021 addendum of 2026-10-10; 0 = the first Spark's rule).
    """
    failures = []
    ours = reading.our_vllm_processes or reading.our_containers
    allowed = 0 if ours else int(max_other_gpu_processes)
    if not allow_our_servers and reading.gpu_compute_processes > allowed:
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
        self._alias = config.access.get("password_env") is None
        self._argv = ssh_argv(cmd, config.access["connect_timeout_s"], alias=self._alias)
        self._terms = redaction_terms(self._env, cmd)
        root_env = config.access.get("work_root_env")
        self._work_root = None
        if root_env:
            self._work_root = self._env.get(root_env)
            if not self._work_root:
                raise KeyError(f"`.env` lacks {root_env}")
        self._prologue = anchor_prologue(self._work_root)
        self._identity_terms_loaded = not self._alias

    def redact(self, text: str) -> str:
        return redact(text, self._terms)

    IDENTITY_SCRIPT = (
        'u=$(id -un) || exit 11; [ -n "$u" ] || exit 11\n'
        '[ -n "$HOME" ] || exit 12\n'
        's=$(hostname) || exit 13; [ -n "$s" ] || exit 13\n'
        "f=$(hostname -f 2>/dev/null || true)\n"
        'printf "user=%s\\nhome=%s\\nhost=%s\\nfqdn=%s\\n" "$u" "$HOME" "$s" "$f"\n'
    )

    def _load_identity_terms(self) -> None:
        """With an alias, the remote user, home and host names are not in `.env`: read them once
        (never printed) and add them to the redaction terms (S6). Each field is read by its own
        command and checked: a failed command, or a missing user, home or host field, raises a
        sanitised error that carries none of the output, and the access stays closed for every
        later call (task-4 review R4 and re-review F3 of 2026-10-10)."""
        try:
            out = self._raw(self.IDENTITY_SCRIPT, 60)
        except subprocess.TimeoutExpired as exc:  # identity discovery exists only for an alias
            raise SparkUnreachableError("the remote identity query timed out") from exc
        if out.returncode == SSH_UNREACHABLE:  # still closed: the next call queries again
            raise SparkUnreachableError("ssh could not reach the Spark (exit 255)")
        fields = dict(line.split("=", 1) for line in out.stdout.splitlines() if "=" in line)
        need = ("user", "home", "host")
        if out.returncode != 0 or any(not fields.get(k, "").strip() for k in need):
            raise RuntimeError(
                f"remote identity query failed (exit {out.returncode}); output withheld (S6)"
            )
        values = {fields[k].strip() for k in (*need, "fqdn") if fields.get(k, "").strip()}
        extra = {v for v in values if len(v) >= _MIN_SECRET_LEN}
        self._terms = sorted(set(self._terms) | extra, key=len, reverse=True)
        self._identity_terms_loaded = True

    def _raw(self, script: str, timeout_s: float) -> subprocess.CompletedProcess:
        password = "" if self._alias else (self._env.get(self.config.access["password_env"]) or "")
        with tempfile.TemporaryDirectory() as tmp:
            child_env = dict(os.environ)
            if not self._alias:
                askpass = Path(tmp) / "askpass.sh"
                askpass.write_text('#!/bin/sh\nprintf "%s\\n" "$EVALAWARE_SSH_PASSWORD"\n')
                askpass.chmod(stat.S_IRWXU)
                child_env.update(
                    {
                        "EVALAWARE_SSH_PASSWORD": password,
                        "SSH_ASKPASS": str(askpass),
                        "SSH_ASKPASS_REQUIRE": "force",
                        "DISPLAY": os.environ.get("DISPLAY", ":0"),
                    }
                )
            return subprocess.run(
                self._argv,
                input=script,
                capture_output=True,
                text=True,
                timeout=timeout_s,
                env=child_env,
                check=False,
            )

    def run(
        self, script: str, *, timeout_s: float = 600, redact_stdout: bool = True
    ) -> RemoteResult:
        """Run `script` with bash on the Spark (after the work-root prologue, if any); returns
        the RemoteResult, redacted unless `redact_stdout` is False (only for `fetch_bytes`, whose
        stdout is base64 data that is never printed; redaction could corrupt it). stderr is
        always redacted."""
        if not self._identity_terms_loaded:
            self._load_identity_terms()
        try:
            proc = self._raw(self._prologue + script, timeout_s)
        except subprocess.TimeoutExpired as exc:
            if not self._alias:  # the first Spark's callers keep TimeoutExpired (review 2026-10-10)
                raise
            msg = f"the remote command timed out after {timeout_s:g} s"
            raise SparkUnreachableError(msg) from exc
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

    def env_value(self, key: str) -> str | None:
        """A `.env` value for a remote script (never printed: output is redacted)."""
        return self._env.get(key)


# Agent page-cache flush (ADR-0021 addendum of 2026-10-13, owner authorisation in chat): the
# owner's procedure with read-only state checks before and after. Other users' containers are
# identified only as running containers without our `evalaware.role` label; their ids are
# compared, never recorded. Every query fails closed (targeted re-review finding 1): a command
# that fails prints `!unreadable <query>` instead of a count, so a failure is never read as zero;
# its own error output is discarded (it could name hosts or containers).
FLUSH_STATE_SCRIPT = r"""
echo "@@ours"
if ids=$(docker ps --filter label=evalaware.role --format '{{.ID}}' 2>/dev/null); then
  printf '%s\n' "$ids" | awk 'NF' | wc -l
else
  echo "!unreadable docker-ps-ours"
fi
echo "@@gpu"
if pids=$(nvidia-smi --query-compute-apps=pid --format=csv,noheader 2>/dev/null); then
  printf '%s\n' "$pids" | awk 'NF' | wc -l
else
  echo "!unreadable nvidia-smi"
fi
echo "@@mem"
grep MemAvailable "$MEMINFO" 2>/dev/null || echo "!unreadable meminfo"
echo "@@others"
if ids=$(docker ps -q --no-trunc 2>/dev/null); then
  for id in $ids; do
    fmt='{{index .Config.Labels "evalaware.role"}}|{{.Id}} {{.State.Status}} {{.RestartCount}}'
    if line=$(docker inspect --format "$fmt" "$id" 2>/dev/null); then
      [ -n "${line%%|*}" ] || echo "${line#*|}"
    else
      echo "!unreadable docker-inspect"
    fi
  done
else
  echo "!unreadable docker-ps"
fi
echo "@@health"
code=$(curl -sS --max-time 15 -o /dev/null -w '%{http_code}' "$HEALTH_URL" 2>/dev/null) || code=000
echo "$code"
echo "@@end"
"""

_FLUSH_PY = """import os
from pathlib import Path


def available_kb():
    for line in Path("/proc/meminfo").read_text().splitlines():
        if line.startswith("MemAvailable:"):
            return int(line.split()[1])


print("before_kb", available_kb(), flush=True)
os.sync()
Path("/proc/sys/vm/drop_caches").write_text("3\\n")
print("after_kb", available_kb(), flush=True)
"""


def flush_state_script(health_url: str, meminfo: str = "/proc/meminfo") -> str:
    """The read-only state around an agent cache flush: our containers (label `evalaware.role`),
    GPU compute processes, MemAvailable, every other running container as `<id> <status>
    <restart count>`, and the HTTP code of the other user's server health URL (from `.env`).
    `meminfo` is only replaced by tests that run the script locally. Parsed by
    `parse_flush_state`."""
    return (
        f"HEALTH_URL={shlex.quote(health_url)}\nMEMINFO={shlex.quote(meminfo)}\n"
        + FLUSH_STATE_SCRIPT
    )


def parse_flush_state(text: str) -> dict:
    """{'ours', 'gpu', 'available_kb', 'others': {id: (status, restarts)}, 'health': code,
    'unreadable': [query, ...]} from FLUSH_STATE_SCRIPT output. A query that failed
    (`!unreadable <query>`) or printed something malformed is listed in 'unreadable' and its
    value is None, never zero (targeted re-review finding 1). Raises ValueError on a missing
    section (the script did not run to its end)."""
    sections: dict[str, list[str]] = {}
    current: str | None = None
    for line in text.splitlines():
        if line.startswith("@@"):
            current = line[2:].strip()
            sections[current] = []
        elif current is not None and line.strip():
            sections[current].append(line.strip())
    missing = [k for k in ("ours", "gpu", "mem", "others", "health", "end") if k not in sections]
    if missing:
        raise ValueError(f"flush state lacks sections {missing}")
    unreadable: list[str] = []

    def read(key: str, parse):  # noqa: ANN001, ANN202
        lines = sections[key]
        failed = [line.split(maxsplit=1)[-1] for line in lines if line.startswith("!unreadable")]
        if failed:
            unreadable.extend(failed)
            return None
        try:
            return parse(lines)
        except (ValueError, IndexError):
            unreadable.append(f"{key} (malformed)")
            return None

    def count(lines: list[str]) -> int:
        (line,) = lines
        return int(line)

    def others(lines: list[str]) -> dict:
        found = {}
        for line in lines:
            cid, status, restarts = line.split()
            found[cid] = (status, int(restarts))
        return found

    return {
        "ours": read("ours", count),
        "gpu": read("gpu", count),
        "available_kb": read("mem", lambda lines: int(lines[0].split()[1])),
        "others": read("others", others),
        "health": sections["health"][0] if sections["health"] else "000",
        "unreadable": unreadable,
    }


def memory_only(failures: Sequence[str]) -> bool:
    """Whether an S3 check failed on available memory alone (`free_machine_failures`), the only
    case in which an agent flush may run."""
    return bool(failures) and all(f.startswith("available memory ") for f in failures)


def flush_refusal(state: Mapping, max_other_gpu_processes: int) -> str | None:
    """Why an agent flush must not run now (None = it may): an unreadable query (finding 1), a
    container of ours, more GPU compute processes than other users may hold, no other running
    container or one not running, or a health code other than 200 (the owner's procedure checks
    that server)."""
    if state["unreadable"]:
        return f"unreadable state: {', '.join(state['unreadable'])}"
    if state["ours"]:
        return "a container of ours is running"
    if state["gpu"] > max_other_gpu_processes:
        return f"{state['gpu']} GPU compute processes"
    if not state["others"] or any(s != "running" for s, _ in state["others"].values()):
        return "the other users' containers are not all running"
    if state["health"] != "200":
        return f"the other server's health is HTTP {state['health']}"
    return None


def flush_script(image_id: str) -> str:
    """The owner's flush procedure (chat, 2026-10-13): a throw-away container of the pinned image
    (`--pull never`, no network, no GPU) in the host PID namespace enters PID 1's mount namespace
    and root with `nsenter` and runs `sync; drop_caches 3` with the host's python3, printing
    MemAvailable before and after (`before_kb`, `after_kb`; `parse_flush_result`)."""
    if not (image_id.startswith("sha256:") and len(image_id) == 71):
        raise ValueError("the flush image must be a pinned sha256 id")
    return (
        "set -e\n"
        "docker run --rm -i --pull never --network none --pid host --runtime runc "
        "--cap-add SYS_ADMIN --cap-add SYS_PTRACE --security-opt apparmor=unconfined "
        "--env NVIDIA_VISIBLE_DEVICES=void --entrypoint /usr/bin/nsenter "
        f"{image_id} --target 1 --mount --root --wd -- /usr/bin/python3 - <<'PY'\n"
        f"{_FLUSH_PY}PY\n"
    )


def parse_flush_result(text: str) -> tuple[int, int]:
    """(before_kb, after_kb) printed by `flush_script`; raises ValueError if either is missing."""
    values = dict(line.split() for line in text.splitlines() if line.endswith(tuple("0123456789")))
    try:
        return int(values["before_kb"]), int(values["after_kb"])
    except KeyError as exc:
        raise ValueError("the flush printed no before/after reading") from exc


def flush_problems(before: Mapping, after: Mapping) -> list[str]:
    """What changed for other users across a flush (empty = nothing): an unreadable state after
    it (finding 1; nothing can be compared), the set of other running containers, any status or
    restart count, or the health code leaving 200."""
    if after["unreadable"]:
        return [f"the state after the flush is unreadable: {', '.join(after['unreadable'])}"]
    problems = []
    if set(before["others"]) != set(after["others"]):
        problems.append("the set of other running containers changed")
    if any(after["others"].get(c, v) != v for c, v in before["others"].items()):
        problems.append("another container's status or restart count changed")
    if after["health"] != "200":
        problems.append(f"the other server's health is HTTP {after['health']}")
    return problems


# Durable flush records in a receipts directory (targeted re-review finding 2). Each agent flush
# writes `flush-intent-<stamp>.json` before the mutation and `flush-<stamp>.json` (its outcome)
# after the post-check; `flush-resolved-<stamp>.json` records the owner's decision on a flush
# that did not end `ok`. The stamp is the flush's time with `-` for `:`.
_FLUSH_RECORD = re.compile(
    r"flush-(intent-|resolved-)?(\d{4}-\d\d-\d\dT\d\d-\d\d(?:-\d\d)?Z)\.json"
)


def flush_stamp(time: str) -> str:
    """The file stamp of a flush time (`2026-10-13T13:39:37Z` -> `2026-10-13T13-39-37Z`)."""
    return time.replace(":", "-")


def flush_records(receipts: Path) -> dict[str, dict[str, Path]]:
    """{stamp: {'intent' | 'outcome' | 'resolved': path}} of the flush records in `receipts`
    (empty if the directory does not exist)."""
    records: dict[str, dict[str, Path]] = {}
    for path in sorted(receipts.glob("flush-*.json")) if receipts.is_dir() else []:
        m = _FLUSH_RECORD.fullmatch(path.name)
        if m:
            kind = {"intent-": "intent", "resolved-": "resolved"}.get(m.group(1) or "", "outcome")
            records.setdefault(m.group(2), {})[kind] = path
    return records


def unresolved_flush(receipts: Path) -> str | None:
    """Why an earlier agent flush blocks any further flush and launch (None = none does; the
    re-review's finding 2): an intent without an outcome (the flush may have run: pending
    verification), an outcome whose status is not `ok` or that lists problems, or a record that
    cannot be read, unless the owner's resolution record for that flush exists."""
    for stamp, kinds in sorted(flush_records(receipts).items()):
        if "resolved" in kinds:
            continue
        if "outcome" not in kinds:
            return f"flush {stamp} has no outcome (pending verification)"
        try:
            outcome = json.loads(kinds["outcome"].read_text())
            status, problems = outcome.get("status", "ok"), list(outcome["problems"])
        except (ValueError, KeyError, TypeError, AttributeError):
            return f"flush {stamp}: unreadable outcome"
        if status != "ok" or problems:
            return f"flush {stamp}: {status}: {'; '.join(problems)}"[:300]
    return None


def last_flush_time(receipts: Path) -> str | None:
    """The newest agent flush's time (`time` of its intent or outcome), or None if there is
    none or none can be read (an unreadable record is `unresolved_flush`'s concern)."""
    times = []
    for kinds in flush_records(receipts).values():
        for kind in ("intent", "outcome"):
            if kind in kinds:
                try:
                    times.append(str(json.loads(kinds[kind].read_text())["time"]))
                except (ValueError, KeyError, TypeError):  # unresolved_flush reports it
                    pass
    return max(times) if times else None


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
