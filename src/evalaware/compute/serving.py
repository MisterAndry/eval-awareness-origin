"""Serving the SFT rewriter and judge on the DGX Spark: start, readiness, settings, client, stop.

Contract: ADR-0021 S2, S3 and S6; ADR-0022 (pinned stack); configs/compute/rewrite-serving.yaml.
The functions return bash scripts for `SparkAccess.run` and parse what they print; they run
nothing themselves, so they are unit-tested without the host. Ports, aliases and API keys live in
the 0600 files `<secrets>/<role>.conn` (PORT, ALIAS) and `<role>.env` (VLLM_API_KEY) on the Spark;
scripts source them there and never print them.
"""

from __future__ import annotations

import re
import shlex

from evalaware.compute.spark import _remote_path, serving_command
from evalaware.utils.config import ServingConfig, SparkConfig

ROLES = ("rewriter", "judge")
_SETTINGS = {
    "enable_prefix_caching": re.compile(r"enable_prefix_caching=(True|False)"),
    "kv_cache_dtype": re.compile(r"kv_cache_dtype=([\w.]+)"),
    "moe_backend": re.compile(r"moe_backend='(\w+)'"),
}


def _role(role: str) -> str:
    if role not in ROLES:
        raise ValueError(f"unknown serving role {role!r}")
    return role


def secrets_dir(spark: SparkConfig) -> str:
    return f"$HOME/{spark.layout['secrets']}"


def start_script(spark: SparkConfig, serving: ServingConfig, role: str) -> str:
    """Create the role's secret files if missing (random port, alias and key; mode 0600), remove
    an old container of the role, and start the pinned server detached."""
    role = _role(role)
    s = secrets_dir(spark)
    make = (
        "import secrets, socket\n"
        "sock = socket.socket(); sock.bind(('127.0.0.1', 0)); port = sock.getsockname()[1]\n"
        f"open('{role}.conn', 'w').write(f'PORT={{port}}\\nALIAS=m-{{secrets.token_hex(6)}}\\n')\n"
        f"open('{role}.env', 'w').write(f'VLLM_API_KEY={{secrets.token_urlsafe(32)}}\\n')\n"
    )
    return (
        "set -e\numask 077\n"
        f'mkdir -p "{s}" && cd "{s}"\n'
        f"if [ ! -f {role}.conn ] || [ ! -f {role}.env ]; then python3 - <<'EOF'\n{make}EOF\nfi\n"
        f"docker rm -f evalaware-{role} >/dev/null 2>&1 || true\n"
        f"{serving_command(spark, serving, role)} >/dev/null\n"
        f"echo started {role}\n"
    )


def ready_script(spark: SparkConfig, role: str, timeout_s: int) -> str:
    """Poll the role's /v1/models with its key until HTTP 200; exit 1 after `timeout_s` or if
    the container stopped. Prints `ready <seconds>`."""
    role = _role(role)
    s = secrets_dir(spark)
    return (
        f'. "{s}/{role}.conn"; . "{s}/{role}.env"\n'
        f"for i in $(seq 1 {int(timeout_s) // 5}); do\n"
        '  code=$(curl -s -o /dev/null -w "%{http_code}" '
        '-H "Authorization: Bearer $VLLM_API_KEY" "http://127.0.0.1:$PORT/v1/models" || true)\n'
        '  if [ "$code" = "200" ]; then echo "ready $((i * 5))"; exit 0; fi\n'
        f'  if [ -z "$(docker ps -q --filter name=evalaware-{role})" ]; then\n'
        "    echo stopped; exit 1; fi\n"
        "  sleep 5\ndone\necho timeout; exit 1\n"
    )


def settings_script(role: str) -> str:
    """Print only the log fragments that show the resolved settings (no alias, port or key)."""
    role = _role(role)
    pattern = (
        "enable_prefix_caching=[A-Za-z]+|kv_cache_dtype=[A-Za-z0-9_.]+|moe_backend='[a-z0-9_]+'"
    )
    return f"docker logs evalaware-{role} 2>&1 | grep -o -E {shlex.quote(pattern)} | sort -u\n"


def parse_settings(text: str) -> dict[str, list[str]]:
    """Resolved settings in a server log: every distinct value per setting, in order found."""
    out: dict[str, list[str]] = {}
    for name, rx in _SETTINGS.items():
        values: list[str] = []
        for v in rx.findall(text):
            if v not in values:
                values.append(v)
        out[name] = values
    return out


def settings_match(found: dict[str, list[str]], serving: ServingConfig, role: str) -> list[str]:
    """Differences between the resolved settings of a server log and the pinned ones (empty list
    = match): prefix caching must read exactly the pinned value; every KV dtype named must be
    the pinned one or its torch name; the MoE backend must be the pinned attempt's."""
    server = serving.roles[role]["server"]
    problems = []
    if found["enable_prefix_caching"] != [str(server["enable_prefix_caching"])]:
        problems.append(f"prefix caching {found['enable_prefix_caching']}")
    kv = server["kv_cache_dtype"]
    allowed = {kv, "torch.float8_e4m3fn"} if kv == "fp8_e4m3" else {kv}
    if not found["kv_cache_dtype"] or not set(found["kv_cache_dtype"]) <= allowed:
        problems.append(f"kv cache dtype {found['kv_cache_dtype']}")
    return problems


def client_script(
    spark: SparkConfig,
    role: str,
    client_rel: str,
    requests_rel: str,
    out_rel: str,
    *,
    pass_index: int,
    concurrency: int,
    timeout_s: float,
) -> str:
    """Run the stdlib client (`vllm_client.py`, uploaded to `client_rel`) on the Spark against
    the role's server; its output file is `out_rel`. Prints the client's one summary line."""
    role = _role(role)
    s = secrets_dir(spark)
    return (
        f'set -e\numask 077\n. "{s}/{role}.conn"; . "{s}/{role}.env"\n'
        f'mkdir -p "$(dirname {_remote_path(out_rel)})"\n'
        'EVALAWARE_PORT="$PORT" EVALAWARE_ALIAS="$ALIAS" EVALAWARE_API_KEY="$VLLM_API_KEY" '
        f"python3 {_remote_path(client_rel)} --requests {_remote_path(requests_rel)} "
        f"--out {_remote_path(out_rel)} --pass-index {int(pass_index)} "
        f"--concurrency {int(concurrency)} --timeout {float(timeout_s)}\n"
    )


def detached_client_script(
    spark: SparkConfig,
    role: str,
    client_rel: str,
    requests_rel: str,
    out_rel: str,
    *,
    pass_index: int,
    concurrency: int,
    timeout_s: float,
) -> str:
    """`client_script` started with nohup so that it outlives the SSH session (long bulk runs):
    its log goes to `<out_rel>.log` and its process id to `<out_rel>.pid`. Refuses to start while
    a client recorded there is still alive. Prints `started <pid>`."""
    body = client_script(
        spark,
        role,
        client_rel,
        requests_rel,
        out_rel,
        pass_index=pass_index,
        concurrency=concurrency,
        timeout_s=timeout_s,
    )
    out = _remote_path(out_rel)
    run = body.split("\n", 1)[1]  # without `set -e`: the detached shell must not stop early
    return (
        f'set -e\numask 077\nmkdir -p "$(dirname {out})"\n'
        f'if [ -f "{out}.pid" ] && kill -0 "$(cat "{out}.pid")" 2>/dev/null; then\n'
        '  echo "a client is still running" >&2; exit 3\nfi\n'
        f'nohup bash -c {shlex.quote(run)} > "{out}.log" 2>&1 < /dev/null &\n'
        f'echo $! > "{out}.pid"\necho "started $(cat "{out}.pid")"\n'
    )


def progress_script(out_rel: str) -> str:
    """Progress of a detached client: prints `lines <n> alive <0|1>` (result lines written so far
    and whether its process still runs) and the last line of its log."""
    out = _remote_path(out_rel)
    return (
        f'n=0; [ -f "{out}" ] && n=$(wc -l < "{out}")\n'
        f'alive=0; [ -f "{out}.pid" ] && kill -0 "$(cat "{out}.pid")" 2>/dev/null && alive=1\n'
        'echo "lines $n alive $alive"\n'
        f'[ -f "{out}.log" ] && tail -n 1 "{out}.log" || true\n'
    )


def parse_progress(text: str) -> dict[str, int | str]:
    """Parse `progress_script` output into {lines, alive, last}."""
    first, _, rest = text.strip().partition("\n")
    m = re.fullmatch(r"lines\s+(\d+)\s+alive\s+([01])", first.strip())
    if m is None:
        raise ValueError("unexpected progress output")
    return {"lines": int(m.group(1)), "alive": int(m.group(2)), "last": rest.strip()}


def stop_script() -> str:
    """Stop and remove every server container of ours (label evalaware.role)."""
    return (
        "ids=$(docker ps -aq --filter label=evalaware.role)\n"
        'if [ -n "$ids" ]; then docker rm -f $ids >/dev/null; fi\n'
        "docker ps -aq --filter label=evalaware.role | wc -l\n"
    )
