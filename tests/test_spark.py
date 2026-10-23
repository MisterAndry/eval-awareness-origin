"""DGX Spark config and access helper (ADR-0021 S3/S4/S6, ADR-0022 fallback order)."""

from __future__ import annotations

import dataclasses

import pytest

from evalaware.compute import spark
from evalaware.utils import config as cfg

PROBE_OUT = """
@@df
625623633920
@@mem
MemAvailable:   119104876 kB
@@gpu
@@vllm
0
@@ours
0
@@load
0.10 0.12 0.09
@@driver
580.126.09, 41, 4.52 W, 208 MHz
@@end
"""


OTHER = "b" * 64
THIRD = "c" * 64
OURS_FULL = "a" * 64
LEAK = "http://user:pw@host.example:8443/x"
STATE_OUT = f"""
@@ours
@@gpu
4242
@@mem
MemAvailable:   31224148 kB
@@all
{OTHER}
@@inspect
|{OTHER} running 0
@@health
200
@@end
"""


def test_flush_state_guard_and_outcome():
    """Agent flush (ADR-0021 addendum of 2026-10-13): the state parser, the refusals (ours, too
    many GPU processes, no or a non-running other container, health not 200) and the outcome
    check (other containers, their status and restart counts, and health unchanged)."""
    s = spark.parse_flush_state(STATE_OUT)
    assert s == {"ours": 0, "gpu": 1, "available_kb": 31224148,
                 "others": {OTHER: ("running", 0)}, "health": "200", "unreadable": []}  # fmt: skip
    assert spark.flush_refusal(s, 2) is None
    for change, why in (
        ({"ours": 1}, "ours"), ({"gpu": 3}, "GPU"), ({"others": {}}, "not all running"),
        ({"others": {"x": ("restarting", 1)}}, "not all running"), ({"health": "503"}, "health"),
    ):  # fmt: skip
        assert why in spark.flush_refusal({**s, **change}, 2)
    assert spark.flush_problems(s, s) == []
    assert spark.flush_problems(s, {**s, "others": {}}) == [
        "the set of other running containers changed"
    ]
    restarted = {**s, "others": {OTHER: ("running", 1)}}
    assert "restart count" in spark.flush_problems(s, restarted)[0]
    assert "health" in spark.flush_problems(s, {**s, "health": "503"})[0]
    unreadable = spark.parse_flush_state(STATE_OUT.replace("@@health\n200", "@@health\n200\n2"))
    assert spark.flush_problems(s, unreadable) == [
        "the state after the flush is unreadable: health (malformed)"
    ]
    assert spark.memory_only(["available memory 29.8 GiB < 56.0 GiB"])
    assert not spark.memory_only([])
    both = ["available memory 1 GiB < 40 GiB", "3 GPU compute process(es) running"]
    assert not spark.memory_only(both)


@pytest.mark.parametrize(
    ("old", "new", "name"),
    [
        ("@@health\n200", "@@health\n200\nextra", "health (malformed)"),
        ("@@health\n200", f"@@health\n{LEAK}", "health (malformed)"),
        ("@@health\n200", "@@health\n!unreadable health", "health"),
        ("@@health\n200", f"@@health\n!unreadable {LEAK}", "unknown query"),
        ("kB", "MB", "meminfo (malformed)"),
        ("31224148 kB", "31224148 kB\nMemAvailable:   1 kB", "meminfo (malformed)"),
        ("@@gpu\n4242", "@@gpu\n4242 x", "nvidia-smi (malformed)"),
        ("@@ours\n", "@@ours\nnot-an-id\n", "docker-ps-ours (malformed)"),
        (f"|{OTHER} running 0", "garbage", "docker-inspect (malformed)"),
        (f"|{OTHER} running 0", f"|{OTHER} running 0\n|{OTHER} running 0",
         "docker-inspect (malformed)"),
        (f"|{OTHER} running 0", f"|{THIRD} running 0", "docker-inspect (malformed)"),
        (f"|{OTHER} running 0", f"trainer|{OTHER} running 0", "docker-ps-ours (inconsistent)"),
        ("@@end", "@@health\n200\n@@end", "state sections"),
        ("@@end", "@@extra\n@@end", "state sections"),
        ("@@end", "", "state sections"),
        ("@@end\n", "@@end\n@@health\n503\n", "state sections"),
        ("@@end\n", "@@end\nextra\n", "state sections"),
        ("@@gpu\n4242", "@@gpu\nNo running processes: garbage", "nvidia-smi (malformed)"),
        ("@@gpu\n4242", "@@gpu\nNo running processes found\n4242", "nvidia-smi (malformed)"),
        ("@@gpu\n4242", "@@gpu\n4242\n4242", "nvidia-smi (malformed)"),
        ("@@ours\n", f"@@ours\n{'a' * 12}\n{'a' * 12}\n", "docker-ps-ours (malformed)"),
        (f"{OTHER}\n@@inspect\n|{OTHER} running 0",
         f"{OTHER}\n{OTHER}\n@@inspect\n|{OTHER} running 1\n|{OTHER} running 0",
         "docker-inspect (malformed)"),
    ],
)  # fmt: skip
def test_flush_state_parser_names_malformed_output_by_fixed_names_only(old, new, name):
    """Second targeted re-review (findings 1 and 4): an extra health line, a malformed or
    repeated MemAvailable, a malformed id, an inspection that is garbage, repeated or names
    another container, a labelled container our count misses, and repeated, unknown or missing
    sections are unreadable; a refusal names fixed queries only, never remote text."""
    state = spark.parse_flush_state(STATE_OUT.replace(old, new, 1))
    assert name in state["unreadable"], state
    why = spark.flush_refusal(state, 2)
    assert why.startswith("unreadable state:") and name in why
    for secret in ("user", "pw", "host.example", "8443", "garbage", "extra"):
        assert secret not in why
    assert (
        spark.parse_flush_state(
            STATE_OUT.replace("@@gpu\n4242", "@@gpu\nNo running processes found")
        )["gpu"]
        == 0
    )


_STUBS = {
    "docker": """#!/bin/bash
for a in "$@"; do last=$a; done
case "$1" in
  ps)
    if [ "$2" = "--filter" ]; then
      [ -n "$FAIL_PS_OURS" ] && { echo "error at host-secret" >&2; exit 1; }
      [ -z "$OURS" ] || printf '%s\\n' $OURS
      exit 0
    fi
    [ -n "$FAIL_PS" ] && { echo "error at host-secret" >&2; exit 1; }
    [ -z "$ALL" ] || printf '%s\\n' $ALL;;
  inspect)
    [ "$last" = "$FAIL_INSPECT" ] && { echo "no such container host-secret" >&2; exit 1; }
    [ "$last" = "$BAD_INSPECT" ] && { echo "garbage host-secret"; exit 0; }
    # as real Docker: `<no value>` for a container without our label (B-2026-10-14)
    case "$last" in
      a*) echo "trainer|$last running 0";;
      *) echo "<no value>|$last running 0";;
    esac;;
esac
""",
    "nvidia-smi": """#!/bin/bash
case "$*" in
  *query-gpu*)
    [ -n "$FAIL_SMI_GPU" ] && exit 9
    printf '%s\\n' "${DRIVER:-610.57.04, 38, 10.07 W, 2411 MHz}";;
  *)
    [ -n "$FAIL_SMI" ] && { echo "NVML error host-secret" >&2; exit 9; }
    [ -n "$GPU_OUT" ] && { printf '%s\\n' "$GPU_OUT"; exit 0; }
    [ -z "$PIDS" ] || printf '%s\\n' $PIDS;;
esac
""",
    "id": """#!/bin/bash
[ -n "$FAIL_ID" ] && exit 1
echo 1000
""",
    "curl": """#!/bin/bash
[ -n "$FAIL_CURL" ] && { printf 000; exit 7; }
printf '%s' "${HEALTH:-200}"
""",
    "df": """#!/bin/bash
[ -n "$FAIL_DF" ] && exit 1
[ -n "$DF_OUT" ] && { printf '%s\\n' "$DF_OUT"; exit 0; }
printf '     Avail\\n625623633920\\n'
""",
    "pgrep": """#!/bin/bash
[ -n "$FAIL_PGREP" ] && exit 2
[ "$2" = "1000" ] || exit 2
[ -n "$PGREP_EMPTY_OK" ] && exit 0
[ -n "$VLLM" ] && { printf '%s\\n' $VLLM; exit "${PGREP_RC:-0}"; }
exit 1
""",
    # pipeline tools the scripts must not depend on: each fails if called
    "awk": "#!/bin/bash\nexit 1\n",
    "wc": "#!/bin/bash\nexit 1\n",
    "tail": "#!/bin/bash\nexit 1\n",
    "cut": "#!/bin/bash\nexit 1\n",
}


def _run_script(tmp_path, script, **env):  # noqa: ANN001, ANN003, ANN202
    """`script` run by bash with the stub commands above first on PATH; returns stdout."""
    import subprocess

    stubs = tmp_path / "bin"
    if not stubs.exists():
        stubs.mkdir()
        for name, body in _STUBS.items():
            (stubs / name).write_text(body)
            (stubs / name).chmod(0o755)
    base = {"PATH": f"{stubs}:/usr/bin:/bin", "OURS": "", "ALL": OTHER, "PIDS": "4242"}
    return subprocess.run(
        ["/bin/bash", "-s"], input=script, capture_output=True, text=True, env={**base, **env}
    ).stdout


def _run_state(tmp_path, meminfo="MemAvailable:   31224148 kB\n", **env):  # noqa: ANN001, ANN003, ANN202
    path = tmp_path / "meminfo"
    if meminfo is None:
        path = tmp_path / "absent"
    else:
        path.write_text(meminfo)
    script = spark.flush_state_script("http://127.0.0.1:1/h", meminfo=str(path))
    out = _run_script(tmp_path, script, **env)
    return spark.parse_flush_state(out), out


def test_flush_state_queries_fail_closed_when_a_command_fails(tmp_path):
    """Targeted re-reviews of 2026-10-13 (finding 1 and its follow-up), with the real state script
    and stub commands: a failed or malformed query is unreadable and refuses the flush; a real
    zero stays a readable zero; no pipeline tool is used (`awk`, `wc`, `tail`, `cut` fail here);
    the commands' own error output never reaches the result."""
    ok, _ = _run_state(tmp_path)
    assert ok == {"ours": 0, "gpu": 1, "available_kb": 31224148,
                  "others": {OTHER: ("running", 0)}, "health": "200", "unreadable": []}  # fmt: skip
    assert spark.flush_refusal(ok, 2) is None
    zero, _ = _run_state(tmp_path, PIDS="")
    assert zero["gpu"] == 0 and zero["unreadable"] == []
    ours, _ = _run_state(tmp_path, OURS=OURS_FULL[:12], ALL=f"{OTHER} {OURS_FULL}")
    assert ours["ours"] == 1 and set(ours["others"]) == {OTHER}
    assert "ours" in spark.flush_refusal(ours, 2)
    for env, query in (
        ({"FAIL_PS_OURS": "1", "PIDS": "1 2"}, "docker-ps-ours"),  # the first review's fixture
        ({"FAIL_SMI": "1"}, "nvidia-smi"),
        ({"FAIL_PS": "1"}, "docker-ps"),
        ({"FAIL_INSPECT": OTHER}, "docker-inspect"),
        ({"ALL": f"{OTHER} {THIRD}", "BAD_INSPECT": THIRD}, "docker-inspect (malformed)"),
        ({"meminfo": None}, "meminfo"),
        ({"meminfo": "MemAvailable:   31224148 MB\n"}, "meminfo (malformed)"),
        ({"FAIL_CURL": "1"}, "health"),
        ({"HEALTH": "200\nextra"}, "health (malformed)"),
        ({"OURS": "", "ALL": f"{OTHER} {OURS_FULL}"}, "docker-ps-ours (inconsistent)"),
    ):  # fmt: skip
        state, out = _run_state(tmp_path, **env)
        assert query in state["unreadable"], (env, state)
        why = spark.flush_refusal(state, 2)
        assert why.startswith("unreadable state:")
        assert "host-secret" not in why + str(state)  # nothing remote reaches a diagnostic
        if "BAD_INSPECT" not in env:  # error output is discarded on the Spark already
            assert "host-secret" not in out


def test_probe_queries_fail_closed_when_a_command_fails(tmp_path):
    """Targeted re-reviews of 2026-10-13 (finding 3 of the second, finding 2 of the third), with
    the real S3 probe and stub commands: a failed query or a malformed value raises (a launch is
    refused), naming fixed queries only; failed Docker, NVIDIA and `id` queries are never read
    as zero; valid output parses as before."""
    (tmp_path / "meminfo").write_text("MemAvailable:   67108864 kB\n")
    (tmp_path / "loadavg").write_text("0.10 0.12 0.09 1/234 5678\n")
    script = spark.probe_script(str(tmp_path / "meminfo"), str(tmp_path / "loadavg"))
    r = spark.parse_probe(_run_script(tmp_path, script))
    assert (r.free_disk_bytes, r.available_memory_bytes) == (625623633920, 67108864 * 1024)
    assert (r.gpu_compute_processes, r.our_vllm_processes, r.our_containers) == (1, 0, 0)
    assert r.load_average == (0.10, 0.12, 0.09)
    assert r.gpu_status == "610.57.04, 38, 10.07 W, 2411 MHz"
    two = f"{'a' * 12} {'b' * 12}"
    busy = spark.parse_probe(_run_script(tmp_path, script, VLLM="11 12", OURS=two, PIDS=""))
    assert (busy.our_vllm_processes, busy.our_containers, busy.gpu_compute_processes) == (2, 2, 0)
    idle = spark.parse_probe(_run_script(tmp_path, script, GPU_OUT="No running processes found"))
    assert idle.gpu_compute_processes == 0
    for env, match in (
        ({"FAIL_PS_OURS": "1", "FAIL_SMI": "1"}, "failed: nvidia-smi, docker-ps-ours"),
        ({"FAIL_DF": "1"}, "failed: df"),
        ({"FAIL_ID": "1"}, "failed: id"),  # `pgrep -u ""` must never read as no process
        ({"FAIL_PGREP": "1"}, "failed: pgrep"),
        ({"VLLM": "11 x"}, "failed: pgrep"),
        ({"VLLM": "11", "PGREP_RC": "1"}, "failed: pgrep"),
        ({"PGREP_EMPTY_OK": "1"}, "failed: pgrep"),  # exit 0 must list a pid
        ({"OURS": "not-hex"}, "failed: docker-ps-ours"),
        ({"FAIL_SMI_GPU": "1"}, "failed: nvidia-smi-gpu"),
        ({"DF_OUT": "1\ngarbage\n625623633920"}, "malformed"),
        ({"GPU_OUT": "No running processes: garbage"}, "malformed"),
        ({"PIDS": "7 7"}, "malformed"),
        ({"DRIVER": "http://user:pw@host-secret:1/x"}, "malformed"),
    ):  # fmt: skip
        out = _run_script(tmp_path, script, **env)
        with pytest.raises(ValueError, match=match) as exc:
            spark.parse_probe(out)
        assert "host-secret" not in str(exc.value)
    absent = spark.probe_script(str(tmp_path / "none"), str(tmp_path / "none"))
    with pytest.raises(ValueError, match="meminfo, loadavg"):
        spark.parse_probe(_run_script(tmp_path, absent))
    for load in ("-1.00 nan 0.09", f"1{'0' * 400}.0 0.12 0.09"):  # negative, nan, infinite
        (tmp_path / "load2").write_text(f"{load} 1/234 5678\n")
        odd = spark.probe_script(str(tmp_path / "meminfo"), str(tmp_path / "load2"))
        with pytest.raises(ValueError, match="malformed"):
            spark.parse_probe(_run_script(tmp_path, odd))


def test_parse_probe_rejects_malformed_output_without_copying_it():
    for old, new in (
        ("kB", "MB"), ("@@ours\n0", "@@ours\n0 1"), ("@@df\n625623633920", "@@df\nx"),
        ("@@gpu\n", "@@gpu\n12 x\n"), ("@@load\n0.10 0.12 0.09", "@@load\n0.10 0.12"),
        ("@@end", "@@ours\n0\n@@end"), ("@@end", "@@extra\n@@end"), ("@@end", "@@end\nx"),
        ("@@df\n625623633920", "@@df\n1\ngarbage\n625623633920"),
        ("@@load\n0.10 0.12 0.09", "@@load\n0.10 nan 0.09"),
        ("580.126.09, 41, 4.52 W, 208 MHz", "http://user@host:1/x"),
        ("@@driver\n580.126.09, 41, 4.52 W, 208 MHz\n", "@@driver\n"),
    ):  # fmt: skip
        with pytest.raises(ValueError):
            spark.parse_probe(PROBE_OUT.replace(old, new, 1))
    with pytest.raises(ValueError, match="unknown query") as exc:
        spark.parse_probe(PROBE_OUT.replace("@@ours\n0", f"@@ours\n!unreadable {LEAK}"))
    assert "host.example" not in str(exc.value)


def test_flush_script_is_the_owners_procedure_with_a_pinned_image():
    image = cfg.load_spark_config("dgx-spark-b").flush["image_id"]
    script = spark.flush_script(image)
    for part in ("--pull never", "--network none", "--pid host", "--runtime runc",
                 "NVIDIA_VISIBLE_DEVICES=void", f"{image} --target 1 --mount --root",
                 "drop_caches", "os.sync()", "<<'PY'\n"):  # fmt: skip
        assert part in script
    assert script.rstrip().endswith("PY") and "sudo" not in script
    with pytest.raises(ValueError, match="pinned"):
        spark.flush_script("nvcr.io/nvidia/vllm:26.06-py3")
    assert spark.parse_flush_result("before_kb 10\nafter_kb 20\n") == (10, 20)
    with pytest.raises(ValueError):
        spark.parse_flush_result("before_kb 10\n")
    url = "http://127.0.0.1:1/health"
    assert spark.flush_state_script(url).startswith(f"HEALTH_URL={url}\n")
    # only the second Spark has a flush; its keys are exact
    assert cfg.load_spark_config("dgx-spark").flush == {}
    b = cfg.load_spark_config("dgx-spark-b")
    with pytest.raises(ValueError, match="flush"):
        dataclasses.replace(b, flush={"image_id": image})
    with pytest.raises(ValueError, match="flush"):
        dataclasses.replace(b, flush={"image_id": "latest", "health_url_env": "X"})


def _rss():
    import importlib.util

    from evalaware.utils.paths import REPO_ROOT

    spec = importlib.util.spec_from_file_location("rss", REPO_ROOT / "scripts" / "run_spark_sft.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class _FlushAcc:
    """A fake second-Spark access: S3 reading `mem_kb`, flush state before/after, the flush."""

    def __init__(self, mem_kb, before=STATE_OUT, after=STATE_OUT, url="http://127.0.0.1:1/h",
                 flush_raises=None):  # fmt: skip
        self.config = cfg.load_spark_config("dgx-spark-b")
        self.mem_kb, self.states, self.url, self.scripts = mem_kb, [before, after], url, []
        self.flush_raises, self.probes = flush_raises, 0

    def env_value(self, key):
        return self.url if key == self.config.flush["health_url_env"] else None

    def probe(self):
        self.probes += 1
        return spark.parse_probe(
            PROBE_OUT.replace("119104876", str(self.mem_kb)).replace("@@gpu\n", "@@gpu\n1234\n")
        )

    def read(self, script, **kw):  # the flush path never re-reads (review 2026-10-23, F1)
        raise AssertionError("the agent flush reads its state once, with `run`")

    def run(self, script, **kw):
        self.scripts.append(script)
        if "drop_caches" in script:
            if self.flush_raises is not None:
                raise self.flush_raises
            return spark.RemoteResult(0, "before_kb 31224148\nafter_kb 70079664\n", "")
        return spark.RemoteResult(0, self.states.pop(0), "")


def _records(d):  # noqa: ANN001, ANN202
    """(flush id, intent path, outcome path) of the only flush in `d`."""
    (intent,) = d.glob("flush-intent-*.json")
    flush_id = intent.name.removeprefix("flush-intent-").removesuffix(".json")
    return flush_id, intent, d / f"flush-{flush_id}.json"


def test_a_redacted_read_only_reply_is_read_again(monkeypatch):
    """Batch log B-2026-10-14, 2026-10-23 09:55Z: a short all-digit `.env` value inside an
    unrelated number corrupts it on redaction. `read` reads such a reply again after each pause
    of REREAD_DELAYS_S and returns the last reply as it is (still redacted: the parser fails
    closed); a clean reply is read once; the probe reads this way; `run` never re-reads."""
    import subprocess as sp

    c = cfg.load_spark_config("dgx-spark-b")
    env = {
        c.access["ssh_command_env"]: "ssh spark-b", c.access["work_root_env"]: "/home/zed/wk1",
        "SOME_PORT": "4242",
    }  # fmt: skip
    replies, pauses, calls = [], [], []

    def fake(argv, input, **kw):  # noqa: A002, ANN001
        if input.startswith("u=$(id -un)"):
            return sp.CompletedProcess(argv, 0, "user=zed\nhome=/home/zed\nhost=box\nfqdn=\n", "")
        calls.append(input)
        return sp.CompletedProcess(argv, 0, replies.pop(0), "")

    monkeypatch.setattr(spark.subprocess, "run", fake)
    monkeypatch.setattr(spark.time, "sleep", pauses.append)
    acc = spark.SparkAccess(c, env=env)
    hit, clean = "now 1792742427\n", "now 1792742431\n"
    replies[:] = [hit]
    assert spark.REDACTED in acc.run("echo\n").stdout  # `run` keeps the redacted reply
    assert pauses == [] and len(calls) == 1 and replies == []
    replies[:] = [clean]
    assert acc.read("x\n").stdout == clean and pauses == []
    replies[:] = [hit, clean]
    assert acc.read("x\n").stdout == clean and pauses == [15.0]
    pauses.clear()
    replies[:] = [hit, hit, hit, clean]
    out = acc.read("x\n")
    assert out.stdout == f"now 17927{spark.REDACTED}7\n" and pauses == [15.0, 60.0]
    assert replies == [clean]  # three reads at most
    pauses.clear()
    corrupt = PROBE_OUT.replace("119104876", "114242876")
    replies[:] = [corrupt, PROBE_OUT]
    assert acc.probe().available_memory_bytes == 119104876 * 1024 and pauses == [15.0]
    replies[:] = [corrupt] * 3
    with pytest.raises(ValueError):  # a lasting collision still fails closed
        acc.probe()
    pauses.clear()
    failed = corrupt.replace("@@load\n0.10 0.12 0.09", "@@load\n!unreadable loadavg")
    replies[:] = [failed, PROBE_OUT]
    with pytest.raises(ValueError):  # a reported failed query is kept, never replaced
        acc.probe()
    assert replies == [PROBE_OUT] and pauses == []

    def failing(argv, input, **kw):  # noqa: A002, ANN001
        calls.append(input)
        return sp.CompletedProcess(argv, 2, hit, "")

    monkeypatch.setattr(spark.subprocess, "run", failing)
    n = len(calls)
    assert acc.read("x\n").returncode == 2 and len(calls) == n + 1 and pauses == []


def test_a_redacted_post_flush_state_is_unverified_not_replaced(tmp_path, monkeypatch):
    """Targeted review of 2026-10-23, finding 1, with the real SparkAccess: the post-flush state
    shows the other server unhealthy (HTTP 503) and a redaction collision in its memory value; a
    clean healthy reply would follow. The flush reads its state once: exit 3 with the 503 and the
    unreadable state recorded, one flush, one post-check, no pause; the coordinator then stops
    for `resolve-flush`."""
    import json
    import subprocess as sp

    mod = _rss()
    c = cfg.load_spark_config("dgx-spark-b")
    env = {
        c.access["ssh_command_env"]: "ssh spark-b", c.access["work_root_env"]: "/home/zed/wk1",
        c.flush["health_url_env"]: "http://127.0.0.1:1/h", "SOME_PORT": "7731",
    }  # fmt: skip
    low = PROBE_OUT.replace("119104876", "31224148").replace("@@gpu\n", "@@gpu\n1234\n")
    states = [STATE_OUT, STATE_OUT.replace("31224148", "70773176").replace("@@health\n200",
              "@@health\n503"), STATE_OUT]  # fmt: skip
    calls, pauses = [], []

    def fake(argv, input, **kw):  # noqa: A002, ANN001
        if input.startswith("u=$(id -un)"):
            return sp.CompletedProcess(argv, 0, "user=zed\nhome=/home/zed\nhost=box\nfqdn=\n", "")
        if "drop_caches" in input:
            calls.append("flush")
            return sp.CompletedProcess(argv, 0, "before_kb 31224148\nafter_kb 70079664\n", "")
        if 'echo "@@health"' in input:
            calls.append("state")
            return sp.CompletedProcess(argv, 0, states.pop(0), "")
        calls.append("probe")
        return sp.CompletedProcess(argv, 0, low, "")

    monkeypatch.setattr(spark.subprocess, "run", fake)
    monkeypatch.setattr(spark.time, "sleep", pauses.append)
    acc = spark.SparkAccess(c, env=env)
    assert mod.flush(acc, "mmlu", tmp_path) == 3
    assert calls == ["probe", "state", "flush", "state"] and pauses == [] and len(states) == 1
    (outcome,) = tmp_path.glob("flush-2*.json")
    r = json.loads(outcome.read_text())  # the adverse observation is kept, not replaced
    assert r["status"] == "problems" and r["health_http"] == {"before": "200", "after": "503"}
    assert any("after the flush is unreadable" in p for p in r["problems"])


def test_flush_command_runs_only_on_a_memory_shortfall_and_records_counts_only(tmp_path):
    import json

    mod = _rss()
    # S3 for MMLU fails on memory alone: flushed, intent and outcome published, exit 0
    acc = _FlushAcc(31_224_148)
    assert mod.flush(acc, "mmlu", tmp_path) == 0
    assert sum("drop_caches" in s for s in acc.scripts) == 1
    assert sum("@@health" in s for s in acc.scripts) == 2  # state before and after, once each
    flush_id, intent, outcome = _records(tmp_path)
    text = intent.read_text() + outcome.read_text()
    r = json.loads(outcome.read_text())
    assert r["id"] == flush_id and r["time"].replace(":", "-") == flush_id[:20]
    assert r["for"] == "mmlu" and r["status"] == "ok" and r["problems"] == []
    assert r["other_containers"] == {"before": 1, "after": 1}
    assert OTHER not in text and acc.url not in text  # no container id, no URL
    assert not list(tmp_path.glob(".*"))  # no temporary file left
    # S3 passes: nothing runs; FLUSH_NOTHING_DONE
    acc = _FlushAcc(70_000_000)
    assert mod.flush(acc, "mmlu", tmp_path / "b") == spark.FLUSH_NOTHING_DONE
    assert acc.scripts == []
    # refused (health not 200): no flush script, no record
    acc = _FlushAcc(31_224_148, before=STATE_OUT.replace("@@health\n200", "@@health\n000"))
    assert mod.flush(acc, "mmlu", tmp_path / "c") == spark.FLUSH_NOTHING_DONE
    assert not any("drop_caches" in s for s in acc.scripts) and not (tmp_path / "c").exists()
    # the other server restarted across the flush: exit 3 with the problem recorded
    acc = _FlushAcc(31_224_148, after=STATE_OUT.replace(f"{OTHER} running 0", f"{OTHER} running 1"))
    assert mod.flush(acc, "mmlu", tmp_path / "d") == 3
    assert json.loads(_records(tmp_path / "d")[2].read_text())["status"] == "problems"
    # no `.env` health URL, or an unusable one: refused before anything runs
    for bad in (
        None,
        "curl -k http://127.0.0.1:1/h",
        "curl -sS -o /dev/null http://127.0.0.1:1&x@127.0.0.2:1/h",  # a shell sees another host
        "curl -sS http://127.0.0.1:1/h?a=1&b=2",  # an unquoted query ampersand
        "curl --max-time 15s http://127.0.0.1:1/h",
        "curl -sS http://127.0.0.1:1/h\u00a0",  # a shell keeps the no-break space in the URL
        "curl -w {ok,http://127.0.0.2:1/h} http://127.0.0.1:1/h",  # brace expansion: two URLs
        "curl -o *.fmt http://127.0.0.1:1/h",  # pathname expansion
    ):
        acc = _FlushAcc(31_224_148, url=bad)
        with pytest.raises(SystemExit, match="lacks"):
            mod.flush(acc, "mmlu", tmp_path / "e")
        assert acc.scripts == [] and acc.probes == 0 and not (tmp_path / "e").exists()
    # the owner's curl command form: the state script queries only its URL
    url = "http://127.0.0.1:1/h"
    command = f'curl -sS --max-time 15 -o /dev/null -w "H %{{http_code}}\\n" {url}'
    acc = _FlushAcc(31_224_148, url=command)
    assert mod.flush(acc, "mmlu", tmp_path / "f") == 0
    assert all(s.startswith(f"HEALTH_URL={url}\n") for s in acc.scripts if "@@health" in s)
    assert sum("@@health" in s for s in acc.scripts) == 2


@pytest.mark.parametrize(
    ("value", "want"),
    [
        ("http://10.0.0.1:8000/health", "http://10.0.0.1:8000/health"),
        (" \thttps://h.example/v1/models\t ", "https://h.example/v1/models"),
        ("https://h.example/v1/models\n", None),  # only spaces and tabs are trimmed
        (
            'curl -sS --max-time 15 -o /dev/null -w "Health HTTP %{http_code}\\n" http://h:1/x',
            "http://h:1/x",
        ),
        ("curl --silent --show-error -m 5 --connect-timeout 3 http://h:1/x", "http://h:1/x"),
        ("curl http://h:1/x", "http://h:1/x"),
        ("curl -sS -o /dev/null -w '%{http_code}' http://h:1/x", "http://h:1/x"),
        ("curl\t-s\t-S  http://h:1/x", "http://h:1/x"),
        (None, None),
        ("", None),
        ("h:1/x", None),  # no scheme
        ("ftp://h/x", None),
        ("http://h:1/x http://h:2/y", None),  # two URLs
        ("wget -q http://h:1/x", None),  # not curl
        ("/usr/bin/curl http://h:1/x", None),
        ("curl -k http://h:1/x", None),  # an option that changes the request
        ("curl -H 'Host: other' http://h:1/x", None),
        ("curl --resolve h:1:10.0.0.2 http://h:1/x", None),
        ("curl --max-time=15 http://h:1/x", None),
        ("curl http://h:1/x -sS", None),  # the URL is not last
        ("curl -o http://h:1/x", None),  # the URL is the output file's argument
        ("curl -sS", None),
        ('curl -w "unbalanced http://h:1/x', None),
        ("curl -sS http://h:1/x; reboot", None),
        ("curl -sS 'http://h:1/x;reboot'", None),
        # a shell would pass curl `http://first.example` (the review of cf8d40d, finding 1)
        ("curl -sS -w '%{http_code}' http://first.example&tag@second.example/health", None),
        ("curl -sS http://h:1/x?a=1&b=2", None),  # an unquoted query ampersand
        ("curl -sS 'http://h:1/x?a=1&b=2'", None),  # a quoted URL, or one with a query
        ("curl -sS 'http://h:1/x'", None),
        ("curl -sS http://h:1/x?a=1", None),  # an unquoted glob character
        ("curl -sS http://h:1/[1-2]", None),  # curl's URL globbing
        ("curl -sS http://h:1/{a,b}", None),
        ("curl -sS http://$HOST/x", None),  # an expansion
        ('curl -sS -o "$(id)" http://h:1/x', None),
        ("curl -sS -o `id` http://h:1/x", None),
        ("curl -sS > /dev/null http://h:1/x", None),  # a redirection
        ("curl -sS | true http://h:1/x", None),
        ("curl -sS -w '&' http://h:1/x", None),  # a format character outside the alphabet
        ("curl -sS # http://h:1/x", None),  # a comment
        ("curl -sS\nhttp://h:1/x", None),  # two lines
        ("curl -sS \\\nhttp://h:1/x", None),
        ("curl -sS \\ http://h:1/x", None),  # an escaped space joins the URL to an option
        # timeouts take a number (finding 2)
        ("curl --max-time 15s http://h:1/x", None),
        ("curl --connect-timeout http://decoy/ http://h:1/x", None),
        ("curl -m -H http://h:1/x", None),
        ("curl -m 2.5 http://h:1/x", "http://h:1/x"),
        ("curl -o -H http://h:1/x", None),  # output goes to /dev/null only
        ("curl -o /dev/null2 http://h:1/x", None),
        ("curl -w", None),
        # whitespace and expansions a shell treats differently (the review of 9667b08)
        ("curl -sS http://h:1/x\u00a0", None),
        ("curl -sS http://h:1/x\r", None),
        ("curl -sS http://h:1/x\v", None),
        ("curl -sS http://h:1/x\f", None),
        ("curl\u00a0-sS http://h:1/x", None),
        ("curl -w {ok,http://down.example/health} http://h:1/x", None),
        ("curl -w {ok,-k} http://h:1/x", None),
        ("curl -w %{http_code} http://h:1/x", None),  # an unquoted format
        ("curl -w *.fmt http://h:1/x", None),
        ("curl -o *.fmt http://h:1/x", None),
        ('curl -w \'{"code":"%{http_code}"}\' http://h:1/x', None),
        ('curl -w "%{http_code}$X" http://h:1/x', None),
        ('curl -w "a\\"b" http://h:1/x', None),
        ("curl -sS http://h:1/~u", None),  # a tilde
        ("curl -sS http://h\u00e9:1/x", None),  # a non-ASCII URL
        ("curl -m \u0661\u0665 http://h:1/x", None),  # non-ASCII digits
        ("HTTP://h:1/x", None),
        ("CURL http://h:1/x", None),
        ("curl -sS http://h:1/" + "x" * 600, None),  # longer than 512 characters
    ],
)
def test_health_url_takes_a_url_or_the_owners_curl_command_only(value, want):
    assert spark.health_url(value) == want


@pytest.mark.parametrize(
    "command",
    [
        'curl -sS --max-time 15 -o /dev/null -w "Health HTTP %{http_code}\\n" http://h:1/x',
        "curl --silent --show-error -m 5 --connect-timeout 2.5 http://h:1/x",
        "curl -Ss --output /dev/null --write-out '%{http_code} {}, =:.-_' https://a.b-c_d:9/e/f",
        "curl\t-s\t-S  http://u%40v@h:1/x=1+2,3",
    ],
)
def test_a_shell_passes_curl_only_the_url_health_url_takes(command, tmp_path):
    """Every accepted command, run by bash with curl stubbed, gives curl the extracted URL as its
    only URL and last argument (the review of 9667b08: command equivalence)."""
    import subprocess

    url = spark.health_url(command)
    assert url is not None
    stub = 'curl() { printf "%s\\0" "$@"; }\n'
    out = subprocess.run(
        ["bash", "-c", stub + command], capture_output=True, check=True, cwd=tmp_path
    )
    args = [a.decode() for a in out.stdout.split(b"\0")[:-1]]
    assert args[-1] == url and [a for a in args if "://" in a] == [url]


class _Killed(BaseException):
    """The flushing process dies (a kill, a power loss): nothing after this line runs."""


def test_a_flush_exit_status_is_ok_only_when_verified(tmp_path):
    """Targeted re-reviews of 2026-10-13: any failure before the mutation is FLUSH_NOTHING_DONE
    with no record; after the intent, a lost connection, a malformed or an unreadable post-check
    is 3 (`unverified` or `problems`); a kill after the intent propagates, leaving the intent
    without an outcome. EXP-020's coordinator trusts only these statuses (its ledger)."""
    import json

    mod = _rss()

    class Down(_FlushAcc):
        def probe(self):
            raise spark.SparkUnreachableError("ssh exit 255")

    class Broken(_FlushAcc):
        def run(self, script, **kw):
            self.scripts.append(script)
            return spark.RemoteResult(1, "", "failed")

    for name, acc in (("down", Down(31_224_148)), ("broken", Broken(31_224_148))):
        assert mod.flush(acc, "mmlu", tmp_path / name) == spark.FLUSH_NOTHING_DONE
        assert not (tmp_path / name).exists()
        assert not any("drop_caches" in s for s in acc.scripts)
    lost = spark.SparkUnreachableError("ssh exit 255")
    unreadable_after = STATE_OUT.replace("@@health\n200", "@@health\n!unreadable health")
    for name, acc, status in (
        ("lost", _FlushAcc(31_224_148, flush_raises=lost), "unverified"),
        ("malformed", _FlushAcc(31_224_148, after="@@ours\n"), "problems"),
        ("unreadable", _FlushAcc(31_224_148, after=unreadable_after), "problems"),
    ):  # fmt: skip
        assert mod.flush(acc, "mmlu", tmp_path / name) == 3
        _, intent, outcome = _records(tmp_path / name)
        record = json.loads(outcome.read_text())
        assert record["status"] == status and record["problems"]
        assert json.loads(intent.read_text())["time"] == record["time"]
    with pytest.raises(_Killed):
        mod.flush(_FlushAcc(31_224_148, flush_raises=_Killed()), "mmlu", tmp_path / "killed")
    _, intent, outcome = _records(tmp_path / "killed")
    assert intent.exists() and not outcome.exists()


def test_flush_identifiers_and_atomic_publication(tmp_path):
    """Receipt identifiers are unique per flush and need a valid UTC time (month 99 is
    refused); publishing never overwrites a record and leaves no temporary file."""
    import json

    ids = {spark.new_flush_id("2026-10-13T13:39:37Z") for _ in range(50)}
    assert len(ids) == 50 and all(i.startswith("2026-10-13T13-39-37Z-") for i in ids)
    for bad in ("2026-10-13 13:39", "2026-99-13T13:39:37Z", "2026-10-13T25:00:00Z"):
        with pytest.raises(ValueError):
            spark.new_flush_id(bad)
    path = tmp_path / "pub" / "flush-x.json"
    spark.publish_record(path, {"a": 1})
    with pytest.raises(FileExistsError):
        spark.publish_record(path, {"a": 2})
    assert json.loads(path.read_text()) == {"a": 1}
    assert [p.name for p in path.parent.iterdir()] == ["flush-x.json"]


def test_durable_replacement_syncs_the_file_and_its_directory_or_fails_closed(
    tmp_path, monkeypatch
):
    """Fourth targeted re-review, finding 1: `replace_durably` (the coordinator's ledger) and
    `publish_record` sync the temporary file and the directory before returning; a failed sync
    raises, leaves the old content and no temporary file."""
    synced = []
    real = spark.sync_fd
    monkeypatch.setattr(spark, "sync_fd", lambda fd: synced.append(fd) or real(fd))
    path = tmp_path / "ledger.json"
    path.write_text("old")
    spark.replace_durably(path, "new")
    assert path.read_text() == "new" and len(synced) == 2  # the file, then the directory
    spark.publish_record(tmp_path / "flush-y.json", {"a": 1})
    assert len(synced) == 4

    def fail(fd):  # noqa: ANN001, ANN202
        raise OSError("no sync")

    monkeypatch.setattr(spark, "sync_fd", fail)
    with pytest.raises(OSError):
        spark.replace_durably(path, "newer")
    assert path.read_text() == "new"
    assert sorted(p.name for p in tmp_path.iterdir()) == ["flush-y.json", "ledger.json"]


def test_spark_config_loads_with_pins_and_order():
    c = cfg.load_spark_config()
    assert "dgx-spark" in cfg.list_configs("compute")
    assert c.pin("gemma-4-26b-a4b-nvfp4").revision.startswith("a19cfe00")
    assert c.pin("qwen3.6-35b-a3b-nvfp4-fast").revision.startswith("1c3f884b")
    assert c.pin("olmo3-7b-base").revision == cfg.load_model_config("olmo3-7b-base").revision
    assert c.pin("olmo3-7b-base").repo == cfg.load_model_config("olmo3-7b-base").hf_id
    rewriter = [(a.weights, a.moe_backend) for a in c.backend_order["rewriter"]]
    assert rewriter[0] == ("gemma-4-26b-a4b-nvfp4", "cutlass")
    assert rewriter[-1][0] == "gemma-4-26b-a4b-it-bf16"  # bf16 only after every NVFP4 backend
    assert c.backend_order["judge"][0].env == {"CUTE_DSL_ARCH": "sm_121a"}
    assert c.backend_order["judge"][-1].weights == "qwen3.6-35b-a3b-fp8"


def _raw() -> dict:
    return cfg.load_yaml(cfg.CONFIGS_DIR / "compute" / "dgx-spark.yaml")


@pytest.mark.parametrize(
    "mutate",
    [
        lambda d: d["weights"]["olmo3-7b-base"].update(revision="a81bae42"),
        lambda d: d["images"]["serving"].update(image_id="latest"),
        lambda d: d["images"]["trainer"].update(base_image_id="sha256:" + "0" * 64),
        lambda d: d["layout"].update(hf_home="/abs/hf"),
        lambda d: d["layout"].update(work="elsewhere/work"),
        lambda d: d["backend_order"]["judge"].insert(
            0, {"weights": "qwen3.6-35b-a3b-fp8", "moe_backend": "auto"}
        ),
        lambda d: d["backend_order"]["rewriter"].append(
            {"weights": "qwen3.6-35b-a3b-nvfp4-fast", "moe_backend": "marlin"}
        ),
        lambda d: d["backend_order"].pop("judge"),
    ],
)
def test_spark_config_rejects_bad_values(mutate):
    d = _raw()
    mutate(d)
    with pytest.raises(ValueError):
        cfg.from_dict(cfg.SparkConfig, d)


def test_ssh_argv_puts_options_before_target_and_reads_stdin():
    argv = spark.ssh_argv("ssh -p 2222 alice@example.org", 15)
    assert argv[:3] == ["ssh", "-p", "2222"]
    assert argv[-2:] == ["alice@example.org", "bash -s"]
    assert "ConnectTimeout=15" in argv
    with pytest.raises(ValueError):
        spark.ssh_argv("mosh alice@example.org", 15)


def test_redaction_hides_env_values_host_port_user():
    env = {"SSH": "ssh -p 2222 alice@example.org", "PW": "hunter2pw", "SHORT": "ab"}
    terms = spark.redaction_terms(env, env["SSH"])
    text = "alice@example.org:2222 said hunter2pw; ab stays"
    out = spark.redact(text, terms)
    for secret in ("alice", "example.org", "2222", "hunter2pw"):
        assert secret not in out
    assert "ab stays" in out
    assert terms == sorted(terms, key=len, reverse=True)


def test_parse_probe_and_checks():
    r = spark.parse_probe(PROBE_OUT)
    assert r.free_disk_bytes == 625623633920
    assert r.available_memory_bytes == 119104876 * 1024
    assert r.gpu_compute_processes == 0
    assert r.load_average == (0.10, 0.12, 0.09)
    assert spark.free_machine_failures(r, 100) == []
    busy = dataclasses.replace(r, gpu_compute_processes=1, our_vllm_processes=1)
    assert len(spark.free_machine_failures(busy, 100)) == 2
    assert spark.free_machine_failures(busy, 100, allow_our_servers=True) == []
    assert spark.free_machine_failures(r, 200)  # 113.6 GiB < 200 GiB
    with pytest.raises(ValueError):
        spark.parse_probe(PROBE_OUT.replace("@@end", ""))


def test_parse_probe_ignores_no_running_processes_line():
    r = spark.parse_probe(PROBE_OUT.replace("@@gpu\n", "@@gpu\nNo running processes found\n"))
    assert r.gpu_compute_processes == 0


def test_disk_guard():
    ok, left = spark.disk_guard(200 * spark.GIB, 53 * spark.GIB, 100)
    assert ok and left == pytest.approx(147)
    ok, left = spark.disk_guard(150 * spark.GIB, 53 * spark.GIB, 100)
    assert not ok and left == pytest.approx(97)


def test_access_requires_ssh_key_and_redacts():
    c = cfg.load_spark_config()
    with pytest.raises(KeyError):
        spark.SparkAccess(c, env={})
    acc = spark.SparkAccess(
        c, env={c.access["ssh_command_env"]: "ssh -p 2222 bob@host.example", "X": "tok-123456"}
    )
    assert acc.redact("bob host.example 2222 tok-123456") == " ".join([spark.REDACTED] * 4)


def test_vllm_docker_command_pins_image_revision_and_backend():
    c = cfg.load_spark_config()
    cmd = spark.vllm_docker_command(
        c, "judge", 0, max_model_len=8192, max_num_seqs=8, gpu_memory_utilization=0.35
    )
    assert c.images["serving"]["image_id"] in cmd
    assert "--revision 1c3f884bc99aac2524f6d49bcbac8c88401afd66" in cmd
    assert "--moe-backend flashinfer_b12x" in cmd and "-e CUTE_DSL_ARCH=sm_121a" in cmd
    assert "--host 127.0.0.1" in cmd and "HF_HUB_OFFLINE=1" in cmd and ":/hf:ro" in cmd
    # port, alias and key come from the 0600 files on the Spark, never from the command
    assert '"$PORT"' in cmd and '"$ALIAS"' in cmd and "--env-file" in cmd
    assert "--api-key" not in cmd
    fallback = spark.vllm_docker_command(
        c, "rewriter", 2, max_model_len=8192, max_num_seqs=8, gpu_memory_utilization=0.3
    )
    assert "google/gemma-4-26B-A4B-it" in fallback and "--moe-backend auto" in fallback


def test_trainer_freeze_matches_pinned_hash():
    import hashlib

    c = cfg.load_spark_config()
    freeze = cfg.CONFIGS_DIR / "compute" / "trainer-freeze.txt"
    digest = hashlib.sha256(freeze.read_bytes()).hexdigest()
    assert digest == c.images["trainer"]["pip_freeze_sha256"]
    lines = freeze.read_text().splitlines()
    assert f"torch=={c.images['trainer']['versions']['torch']}" in lines


def test_selected_attempts_are_the_ones_that_passed():
    c = cfg.load_spark_config()
    assert (c.selected("rewriter").weights, c.selected("rewriter").moe_backend) == (
        "gemma-4-26b-a4b-nvfp4",
        "cutlass",
    )
    assert (c.selected("judge").weights, c.selected("judge").moe_backend) == (
        "qwen3.6-35b-a3b-nvfp4-fast",
        "marlin",
    )
    d = _raw()
    d["selected_attempt"]["judge"] = 9
    with pytest.raises(ValueError):
        cfg.from_dict(cfg.SparkConfig, d)


# ---- second Spark (ADR-0021 addendum of 2026-10-10): alias access, work-root anchor, shared GPU


def test_alias_argv_never_prompts_and_rejects_user_host_targets():
    argv = spark.ssh_argv("ssh spark-b", 15, alias=True)
    assert argv[-2:] == ["spark-b", "bash -s"] and "BatchMode=yes" in argv
    assert "NumberOfPasswordPrompts=1" not in argv
    for bad in ("ssh bob@host", "ssh 'a b'", "ssh a;b"):
        with pytest.raises(ValueError):
            spark.ssh_argv(bad, 15, alias=True)
    with pytest.raises(ValueError):
        spark.ssh_argv("ssh spark-b", 15)  # the password route still needs user@host


def test_anchor_prologue_makes_the_work_root_home_or_stops():
    assert spark.anchor_prologue(None) == ""
    pro = spark.anchor_prologue("/home/u/work dir")
    assert "export HOME='/home/u/work dir'" in pro and 'cd "$HOME"' in pro and "exit 1" in pro
    for bad in ("relative/path", "/home/u/../etc"):
        with pytest.raises(ValueError):
            spark.anchor_prologue(bad)


def test_shared_gpu_rule_tolerates_others_but_never_ours():
    r = spark.parse_probe(PROBE_OUT)
    other = dataclasses.replace(r, gpu_compute_processes=1)
    assert spark.free_machine_failures(other, 40) != []  # first Spark's rule: none at all
    assert spark.free_machine_failures(other, 40, max_other_gpu_processes=2) == []
    three = dataclasses.replace(r, gpu_compute_processes=3)
    assert spark.free_machine_failures(three, 40, max_other_gpu_processes=2) != []
    ours = dataclasses.replace(r, gpu_compute_processes=1, our_containers=1)
    fails = spark.free_machine_failures(ours, 40, max_other_gpu_processes=2)
    assert any("GPU" in f for f in fails) and any("ours" in f for f in fails)
    low = dataclasses.replace(r, available_memory_bytes=39 * spark.GIB)
    assert spark.free_machine_failures(low, 40, max_other_gpu_processes=2) != []


def test_second_spark_config_keeps_the_first_unchanged():
    """The second Spark trained EXP-019 without serving; the addendum of 2026-10-13 adds the frozen
    serving stack's pins for EXP-020 (the first Spark's attempts), used only after the owner's
    release and serving answer."""
    b = cfg.load_spark_config("dgx-spark-b")
    assert b.access["password_env"] is None and b.access["work_root_env"]
    assert b.thresholds["min_available_memory_gib"] == 40
    assert b.selected_attempt == cfg.load_spark_config().selected_attempt
    assert (
        b.images["trainer"]["base_image_id"]
        == cfg.load_spark_config().images["serving"]["image_id"]
    )
    a = cfg.load_spark_config()
    assert set(a.backend_order) == set(cfg.SparkConfig.SERVING_ROLES)
    assert "max_other_gpu_processes" not in a.thresholds
    raw = cfg.load_yaml(cfg.CONFIGS_DIR / "compute" / "dgx-spark-b.yaml")
    with pytest.raises(ValueError, match="unknown keys"):
        cfg.from_dict(cfg.SparkConfig, raw | {"access": raw["access"] | {"sudo_env": "X"}})
    with pytest.raises(ValueError, match="backend_order"):
        cfg.from_dict(cfg.SparkConfig, raw | {"backend_order": {"rewriter": []}})


def test_alias_access_runs_the_prologue_and_redacts_identity(monkeypatch):
    import subprocess as sp

    c = cfg.load_spark_config("dgx-spark-b")
    env = {c.access["ssh_command_env"]: "ssh spark-b", c.access["work_root_env"]: "/home/zed/wk1"}
    calls = []

    def fake_run(argv, input, **kwargs):  # noqa: A002, ANN001
        calls.append((argv, input, kwargs["env"]))
        if input.startswith("u=$(id -un)"):
            out = "user=zed\nhome=/home/zed\nhost=boxname\nfqdn=boxname.lan\n"
            return sp.CompletedProcess(argv, 0, out, "")
        return sp.CompletedProcess(argv, 0, "zed at boxname in /home/zed/wk1 ok\n", "")

    monkeypatch.setattr(spark.subprocess, "run", fake_run)
    acc = spark.SparkAccess(c, env=env)
    out = acc.run("echo hi\n")
    r = spark.REDACTED
    assert out.stdout.strip() == f"{r} at {r} in {r} ok"  # user, host and work root
    script = calls[-1][1]
    assert script.startswith("[ -d /home/zed/wk1 ]") and "export HOME=/home/zed/wk1" in script
    assert script.endswith("echo hi\n") and "SSH_ASKPASS" not in calls[-1][2]
    assert "BatchMode=yes" in calls[-1][0]


def test_alias_identity_discovery_fails_closed(monkeypatch):
    import subprocess as sp

    c = cfg.load_spark_config("dgx-spark-b")
    env = {c.access["ssh_command_env"]: "ssh spark-b", c.access["work_root_env"]: "/home/zed/wk1"}
    calls = []

    def failing(argv, input, **kwargs):  # noqa: A002, ANN001
        calls.append(input)
        return sp.CompletedProcess(argv, 255, "", "Permission denied for zed@realhost.lan")

    monkeypatch.setattr(spark.subprocess, "run", failing)
    acc = spark.SparkAccess(c, env=env)
    with pytest.raises(RuntimeError) as err:
        acc.run("echo hi\n")
    assert "zed" not in str(err.value) and "realhost" not in str(err.value)
    assert len(calls) == 1  # the command itself never ran
    with pytest.raises(RuntimeError):  # and stays closed on the next call
        acc.run("echo hi\n")
    assert len(calls) == 2 and all(c.startswith("u=$(id -un)") for c in calls)


@pytest.mark.parametrize(
    "out",
    [
        "user=\nhome=/home/zed\nhost=boxname\nfqdn=\n",  # the user command failed silently
        "home=/home/zed\nhost=boxname\n",  # no user field
        "user=zed\nhome=\nhost=boxname\n",
        "user=zed\nhome=/home/zed\nhost=\n",
        "zed\n/home/zed\nboxname\n",  # unstructured lines
    ],
)
def test_partial_identity_output_fails_closed(monkeypatch, out):
    import subprocess as sp

    c = cfg.load_spark_config("dgx-spark-b")
    env = {c.access["ssh_command_env"]: "ssh spark-b", c.access["work_root_env"]: "/home/zed/wk1"}
    calls = []

    def fake(argv, input, **kwargs):  # noqa: A002, ANN001
        calls.append(input)
        return sp.CompletedProcess(argv, 0, out, "zed at boxname")

    monkeypatch.setattr(spark.subprocess, "run", fake)
    acc = spark.SparkAccess(c, env=env)
    with pytest.raises(RuntimeError) as err:
        acc.run("echo hi\n")
    assert "zed" not in str(err.value) and len(calls) == 1


def test_identity_script_checks_each_field_separately():
    s = spark.SparkAccess.IDENTITY_SCRIPT
    assert "exit 11" in s and "exit 12" in s and "exit 13" in s and "user=%s" in s


def test_unreachable_spark_is_a_distinct_transient_error(monkeypatch):
    import subprocess as sp

    assert issubclass(spark.SparkUnreachableError, RuntimeError)
    with pytest.raises(spark.SparkUnreachableError):
        spark.RemoteResult(255, "", "ssh: connect to host x port 22: timed out").check()
    with pytest.raises(RuntimeError) as err:
        spark.RemoteResult(1, "", "boom").check()
    assert not isinstance(err.value, spark.SparkUnreachableError)
    c = cfg.load_spark_config("dgx-spark-b")
    env = {c.access["ssh_command_env"]: "ssh spark-b", c.access["work_root_env"]: "/home/zed/wk1"}
    monkeypatch.setattr(
        spark.subprocess, "run", lambda argv, input, **kw: sp.CompletedProcess(argv, 255, "", "x")
    )
    acc = spark.SparkAccess(c, env=env)
    with pytest.raises(spark.SparkUnreachableError):  # identity discovery, still closed
        acc.run("echo hi\n")
    assert not acc._identity_terms_loaded

    def slow(argv, input, **kw):
        if input.startswith("u=$(id -un)"):
            return sp.CompletedProcess(argv, 0, "user=zed\nhome=/home/zed\nhost=b\nfqdn=\n", "")
        raise sp.TimeoutExpired(argv, kw.get("timeout", 1))

    monkeypatch.setattr(spark.subprocess, "run", slow)
    acc = spark.SparkAccess(c, env=env)
    with pytest.raises(spark.SparkUnreachableError):
        acc.run("sleep 999\n", timeout_s=1)


def test_the_first_spark_keeps_timeout_expired(monkeypatch):
    import subprocess as sp

    c = cfg.load_spark_config()
    acc = spark.SparkAccess(c, env={c.access["ssh_command_env"]: "ssh -p 2222 bob@host.example"})

    def slow(argv, input, **kw):
        raise sp.TimeoutExpired(argv, kw.get("timeout", 1))

    monkeypatch.setattr(spark.subprocess, "run", slow)
    with pytest.raises(sp.TimeoutExpired):
        acc.run("sleep 999\n", timeout_s=1)


def test_full_sync_is_required_where_the_platform_has_it(tmp_path, monkeypatch):
    """Fifth targeted re-review, finding 1: with `F_FULLFSYNC` a failure raises and never falls
    back to `fsync`; an interrupted call is retried; without it `fsync` is used. A failed
    directory sync after the rename raises with the new content visible (documented)."""
    import errno

    fsyncs, calls = [], []
    monkeypatch.setattr(spark.os, "fsync", lambda fd: fsyncs.append(fd))
    monkeypatch.setattr(spark.fcntl, "F_FULLFSYNC", 51, raising=False)
    results = [OSError(errno.EIO, "io")]

    def fake_fcntl(fd, op, *a):  # noqa: ANN001, ANN002, ANN202
        calls.append(op)
        if results:
            raise results.pop(0)
        return 0

    monkeypatch.setattr(spark.fcntl, "fcntl", fake_fcntl)
    with pytest.raises(OSError):
        spark.sync_fd(3)
    assert fsyncs == [] and calls == [51]
    results[:] = [InterruptedError(errno.EINTR, "intr")]
    spark.sync_fd(3)
    assert calls == [51, 51, 51] and fsyncs == []
    monkeypatch.delattr(spark.fcntl, "F_FULLFSYNC")
    spark.sync_fd(3)
    assert fsyncs == [3]

    # the directory sync after the rename fails: raised, new content visible
    monkeypatch.setattr(spark.fcntl, "F_FULLFSYNC", 51, raising=False)
    path = tmp_path / "ledger.json"
    path.write_text("old")
    results[:] = [None, OSError(errno.EIO, "io")]  # the file syncs; the directory fails

    def file_then_dir(fd, op, *a):  # noqa: ANN001, ANN002, ANN202
        r = results.pop(0)
        if r is not None:
            raise r
        return 0

    monkeypatch.setattr(spark.fcntl, "fcntl", file_then_dir)
    with pytest.raises(OSError):
        spark.replace_durably(path, "new")
    assert path.read_text() == "new"


@pytest.mark.parametrize("compress", [False, True])
def test_put_script_writes_the_exact_bytes_and_prints_their_digest(tmp_path, compress):
    """B-2026-10-14: `put_bytes` may send a large request file gzip-compressed; run by bash, the
    script writes the original bytes (with U+2028 and a missing final newline) and prints the
    SHA-256 of those bytes, so the caller's digest check is unchanged."""
    import hashlib
    import subprocess

    data = ('{"key": "a", "body": "x y"}\n' * 5000 + "tail").encode()
    script = spark.put_script(data, "w/sub/requests.jsonl", compress=compress)
    out = subprocess.run(
        ["bash"], input=script, capture_output=True, text=True, check=True,
        env={"HOME": str(tmp_path), "PATH": "/usr/bin:/bin:/usr/sbin:/sbin"},
    )  # fmt: skip
    assert (tmp_path / "w/sub/requests.jsonl").read_bytes() == data
    assert out.stdout.strip() == hashlib.sha256(data).hexdigest()
    assert (len(script) < len(data) / 10) is compress


def test_put_script_fails_on_a_corrupt_compressed_payload(tmp_path):
    """A broken gzip stream fails the script (pipefail), so no digest is printed."""
    import subprocess

    script = spark.put_script(b"abc" * 1000, "w/f.jsonl", compress=True)
    lines = script.split("\n")
    i = next(k for k, line in enumerate(lines) if line.startswith("base64 -d")) + 1
    lines[i] = lines[i][:20] + "AAAA" + lines[i][24:]
    out = subprocess.run(
        ["bash"], input="\n".join(lines), capture_output=True, text=True,
        env={"HOME": str(tmp_path), "PATH": "/usr/bin:/bin:/usr/sbin:/sbin"},
    )  # fmt: skip
    assert out.returncode != 0 and out.stdout.strip() == ""


def test_flush_state_reads_dockers_no_value_as_an_unlabelled_container():
    """B-2026-10-14, the first real flush: Docker prints `<no value>` for a missing label key,
    so every other user's container was malformed and the flush refused. It now reads as an
    unlabelled (other) container, like an empty label; a labelled one stays ours, and any other
    text in the label field stays malformed."""
    for label in ("<no value>", ""):
        state = spark.parse_flush_state(STATE_OUT.replace(f"|{OTHER}", f"{label}|{OTHER}", 1))
        assert state["unreadable"] == [] and list(state["others"]) == [OTHER], label
    bad = spark.parse_flush_state(STATE_OUT.replace(f"|{OTHER}", f"<none>|{OTHER}", 1))
    assert "docker-inspect (malformed)" in bad["unreadable"]
    mine = spark.parse_flush_state(STATE_OUT.replace(f"|{OTHER}", f"trainer|{OTHER}", 1))
    assert "docker-ps-ours (inconsistent)" in mine["unreadable"]
