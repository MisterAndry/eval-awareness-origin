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


STATE_OUT = """
@@ours
0
@@gpu
1
@@mem
MemAvailable:   31224148 kB
@@others
sha256abc running 0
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
                 "others": {"sha256abc": ("running", 0)}, "health": "200",
                 "unreadable": []}  # fmt: skip
    assert spark.flush_refusal(s, 2) is None
    for change, why in (
        ({"ours": 1}, "ours"), ({"gpu": 3}, "GPU"), ({"others": {}}, "not all running"),
        ({"others": {"x": ("restarting", 1)}}, "not all running"), ({"health": "000"}, "health"),
    ):  # fmt: skip
        assert why in spark.flush_refusal({**s, **change}, 2)
    assert spark.flush_problems(s, s) == []
    assert spark.flush_problems(s, {**s, "others": {}}) == [
        "the set of other running containers changed"
    ]
    restarted = {**s, "others": {"sha256abc": ("running", 1)}}
    assert "restart count" in spark.flush_problems(s, restarted)[0]
    assert "health" in spark.flush_problems(s, {**s, "health": "503"})[0]
    with pytest.raises(ValueError, match="sections"):
        spark.parse_flush_state(STATE_OUT.replace("@@health", "@@x"))
    # targeted re-review finding 1: a failed or malformed query is unreadable, never zero
    failed = spark.parse_flush_state(STATE_OUT.replace("@@ours\n0", "@@ours\n!unreadable ps"))
    assert failed["ours"] is None and failed["unreadable"] == ["ps"]
    assert "unreadable state: ps" in spark.flush_refusal(failed, 2)
    bad = spark.parse_flush_state(STATE_OUT.replace("running 0", "running"))
    assert bad["others"] is None and "others (malformed)" in spark.flush_refusal(bad, 2)
    assert "unreadable" in spark.flush_problems(s, failed)[0]
    assert spark.memory_only(["available memory 29.8 GiB < 56.0 GiB"])
    assert not spark.memory_only([])
    both = ["available memory 1 GiB < 40 GiB", "3 GPU compute process(es) running"]
    assert not spark.memory_only(both)


_STUBS = {
    "docker": """#!/bin/bash
for a in "$@"; do last=$a; done
case "$1" in
  ps)
    if [ "$2" = "--filter" ]; then
      [ -n "$FAIL_PS_OURS" ] && { echo "error at host-secret" >&2; exit 1; }
      printf '%s' "$OURS"; exit 0
    fi
    [ -n "$FAIL_PS" ] && { echo "error at host-secret" >&2; exit 1; }
    printf '%s\\n' $ALL;;
  inspect)
    [ -n "$FAIL_INSPECT" ] && { echo "no such container host-secret" >&2; exit 1; }
    case "$last" in our*) echo "trainer|$last running 0";; *) echo "|$last running 0";; esac;;
esac
""",
    "nvidia-smi": """#!/bin/bash
[ -n "$FAIL_SMI" ] && { echo "NVML error host-secret" >&2; exit 9; }
printf '%s' "$PIDS"
""",
    "curl": """#!/bin/bash
[ -n "$FAIL_CURL" ] && { printf 000; exit 7; }
printf 200
""",
}


def _run_state(tmp_path, **env):  # noqa: ANN001, ANN003, ANN202
    """FLUSH_STATE_SCRIPT run by bash with stub `docker`, `nvidia-smi` and `curl` (failing on
    request) and a local meminfo file; returns (parsed state, raw output)."""
    import subprocess

    stubs = tmp_path / "bin"
    if not stubs.exists():
        stubs.mkdir()
        for name, body in _STUBS.items():
            (stubs / name).write_text(body)
            (stubs / name).chmod(0o755)
        (tmp_path / "meminfo").write_text("MemAvailable:   31224148 kB\n")
    meminfo = str(env.pop("meminfo", tmp_path / "meminfo"))
    script = spark.flush_state_script("http://127.0.0.1:1/h", meminfo=meminfo)
    base = {"PATH": f"{stubs}:/usr/bin:/bin", "OURS": "", "ALL": "a1", "PIDS": "4242\n"}
    out = subprocess.run(
        ["/bin/bash", "-s"], input=script, capture_output=True, text=True, env={**base, **env}
    ).stdout
    return spark.parse_flush_state(out), out


def test_flush_state_queries_fail_closed_when_a_command_fails(tmp_path):
    """Targeted re-review finding 1, with the real state script and failing commands: a failed
    query is reported as unreadable and refuses the flush; it is never read as a zero count. A
    real zero stays a readable zero; the commands' own error output never reaches the result."""
    ok, _ = _run_state(tmp_path)
    assert ok == {"ours": 0, "gpu": 1, "available_kb": 31224148,
                  "others": {"a1": ("running", 0)}, "health": "200", "unreadable": []}  # fmt: skip
    assert spark.flush_refusal(ok, 2) is None
    zero, _ = _run_state(tmp_path, PIDS="")
    assert zero["gpu"] == 0 and zero["unreadable"] == []
    ours, _ = _run_state(tmp_path, OURS="our1\n", ALL="a1 our1")
    assert ours["ours"] == 1 and set(ours["others"]) == {"a1"}
    assert "ours" in spark.flush_refusal(ours, 2)
    # the review's fixture: the filtered `docker ps` fails while two GPU processes run
    for flags, query in (
        ({"FAIL_PS_OURS": "1", "PIDS": "1\n2\n"}, "docker-ps-ours"),
        ({"FAIL_SMI": "1"}, "nvidia-smi"),
        ({"FAIL_PS": "1"}, "docker-ps"),
        ({"FAIL_INSPECT": "1"}, "docker-inspect"),
        ({"meminfo": tmp_path / "absent"}, "meminfo"),
    ):  # fmt: skip
        state, out = _run_state(tmp_path, **flags)
        assert query in state["unreadable"] and "host-secret" not in out
        assert f"unreadable state: {query}" in spark.flush_refusal(state, 2)
    down, _ = _run_state(tmp_path, FAIL_CURL="1")
    assert down["health"] == "000" and "health" in spark.flush_refusal(down, 2)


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
        self.flush_raises = flush_raises

    def env_value(self, key):
        return self.url if key == self.config.flush["health_url_env"] else None

    def probe(self):
        return spark.parse_probe(
            PROBE_OUT.replace("119104876", str(self.mem_kb)).replace("@@gpu\n", "@@gpu\n1234\n")
        )

    def run(self, script, **kw):
        self.scripts.append(script)
        if "drop_caches" in script:
            if self.flush_raises is not None:
                raise self.flush_raises
            return spark.RemoteResult(0, "before_kb 31224148\nafter_kb 70079664\n", "")
        return spark.RemoteResult(0, self.states.pop(0), "")


def test_flush_command_runs_only_on_a_memory_shortfall_and_records_counts_only(tmp_path):
    mod = _rss()
    # S3 for MMLU fails on memory alone: flushed, receipt written, exit 0
    acc = _FlushAcc(31_224_148)
    assert mod.flush(acc, "mmlu", tmp_path) == 0
    assert sum("drop_caches" in s for s in acc.scripts) == 1
    (receipt,) = tmp_path.glob("flush-2*.json")  # the outcome; its intent was written first
    (intent,) = tmp_path.glob("flush-intent-*.json")
    text = receipt.read_text() + intent.read_text()
    import json

    r = json.loads(receipt.read_text())
    assert r["for"] == "mmlu" and r["status"] == "ok" and r["problems"] == []
    assert r["other_containers"] == {"before": 1, "after": 1}
    assert "sha256abc" not in text and acc.url not in text  # no container id, no URL
    # S3 passes: nothing runs
    acc = _FlushAcc(70_000_000)
    assert mod.flush(acc, "mmlu", tmp_path / "b") == 1 and acc.scripts == []
    # refused (health not 200): no flush script
    acc = _FlushAcc(31_224_148, before=STATE_OUT.replace("@@health\n200", "@@health\n000"))
    assert mod.flush(acc, "mmlu", tmp_path / "c") == 1
    assert not any("drop_caches" in s for s in acc.scripts)
    # the other server restarted across the flush: exit 3 with the problem recorded
    acc = _FlushAcc(31_224_148, after=STATE_OUT.replace("running 0", "running 1"))
    assert mod.flush(acc, "mmlu", tmp_path / "d") == 3
    (receipt,) = (tmp_path / "d").glob("flush-2*.json")
    assert json.loads(receipt.read_text())["status"] == "problems"
    # no `.env` health URL: refused before anything runs
    acc = _FlushAcc(31_224_148, url=None)
    with pytest.raises(SystemExit, match="lacks"):
        mod.flush(acc, "mmlu", tmp_path / "e")
    assert acc.scripts == []


class _Killed(BaseException):
    """The flushing process dies (a kill, a power loss): nothing after this line runs."""


def test_a_flush_that_does_not_end_ok_blocks_until_the_owner_resolves_it(tmp_path):
    """Targeted re-review finding 2: the intent is written before the flush; a lost connection
    during it, a malformed or an unreadable post-check, or a process killed after the intent
    leaves `unverified`, `problems` or no outcome. Each blocks every later flush (exit 3, no
    remote call) until `flush-resolve` records the owner's decision."""
    import json

    mod = _rss()
    lost = spark.SparkUnreachableError("ssh exit 255")
    unreadable_after = STATE_OUT.replace("sha256abc running 0", "!unreadable docker-ps")
    for name, acc, status in (
        ("lost", _FlushAcc(31_224_148, flush_raises=lost), "unverified"),
        ("malformed", _FlushAcc(31_224_148, after="@@ours\n0\n"), "unverified"),
        ("unreadable", _FlushAcc(31_224_148, after=unreadable_after), "problems"),
    ):  # fmt: skip
        d = tmp_path / name
        assert mod.flush(acc, "mmlu", d) == 3
        (intent,) = d.glob("flush-intent-*.json")
        stamp = intent.name.removeprefix("flush-intent-")
        outcome = json.loads((d / f"flush-{stamp}").read_text())
        assert outcome["status"] == status and outcome["problems"]
        assert json.loads(intent.read_text())["time"] == outcome["time"]
        assert status in spark.unresolved_flush(d)
        again = _FlushAcc(31_224_148)
        assert mod.flush(again, "mmlu", d) == 3 and again.scripts == []
    # killed after the intent: no outcome, which blocks the same way
    d = tmp_path / "killed"
    with pytest.raises(_Killed):
        mod.flush(_FlushAcc(31_224_148, flush_raises=_Killed()), "mmlu", d)
    assert [p.name.startswith("flush-intent-") for p in d.iterdir()] == [True]
    assert "pending verification" in spark.unresolved_flush(d)
    again = _FlushAcc(31_224_148)
    assert mod.flush(again, "mmlu", d) == 3 and again.scripts == []
    # the owner's decision on an earlier flush unblocks the next one; once only
    d = tmp_path / "resolved"
    d.mkdir()
    (d / "flush-intent-2026-01-01T00-00-00Z.json").write_text('{"time": "2026-01-01T00:00:00Z"}')
    assert mod.resolve_flush(d, "2026-01-01T00:00:00Z", "other server checked: unchanged") == 0
    assert mod.resolve_flush(d, "2026-01-01T00:00:00Z", "again") == 1
    assert mod.resolve_flush(d, "2026-01-02T00:00:00Z", "no such flush") == 1
    assert spark.unresolved_flush(d) is None
    assert mod.flush(_FlushAcc(31_224_148), "mmlu", d) == 0
    assert spark.last_flush_time(d) > "2026-01-01T00:00:00Z"
    (d / "flush-2030-01-01T00-00-00Z.json").write_text("{not json")
    assert "unreadable outcome" in spark.unresolved_flush(d)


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
