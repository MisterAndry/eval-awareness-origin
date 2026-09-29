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
