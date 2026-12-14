"""Inert dedicated admission and replay fixtures under docs/methods/compute.md."""

import subprocess
from dataclasses import asdict
from pathlib import Path
from types import SimpleNamespace

import pytest

from evalaware.compute import spark_folder_observation as observation
from evalaware.compute import spark_setup as setup
from evalaware.compute.spark_exclusive import DedicatedRule, Exclusive, Paced, parse_idle
from evalaware.utils.config import from_dict, load_spark_config, load_yaml


@pytest.fixture
def profile(tmp_path):
    original = from_dict(Exclusive, load_yaml(Path("configs/compute/qwen-spark.yaml")))
    cfg = Paced(**dict(asdict(original), local=str(tmp_path)), settle_s=1)
    policy = from_dict(DedicatedRule, load_yaml(Path("configs/compute/spark-b-dedicated.yaml")))
    return policy.apply(cfg)


@pytest.mark.parametrize(
    "series", ["100,0/200/0", "3,77/200/200,199", "0,100/200/501,200,999,400,0"]
)
def test_telemetry(profile, series):
    assert parse_idle(profile, f"idle 120000000 1000000000000 {series}\n") == 120000000


@pytest.mark.parametrize(
    "series",
    [
        "100,101/200/0",
        "0,00/200/0",
        "0/200/0",
        "1,2/200/200",
        "1,2/201/1",
        "1,2/200/199,0",
        "1,2/200/-1",
        "0,0/200/200,200,200,200,200,0",
        "0,99/200/0\n",
    ],
)
def test_bad_telemetry(profile, series):
    with pytest.raises(ValueError):
        profile.require(series)


@pytest.mark.parametrize(
    "gpu,cpu,code",
    [
        ("100,45", "200,201,0", 0),
        ("0,0", "199", 0),
        ("18,29", "200,200,200,200,200,0", 99),
        ("1,2", "-1,0", 99),
        ("pid,0", "0", 107),
        ("98,pid", "0", 107),
        ("0,error", "0", 113),
        ("101,20", "0", 109),
        ("00,2", "0", 109),
        ("2,device", "0", 109),
        ("3,4", "error", 94),
        ("1,2", "200,badwait", 110),
    ],
)
def test_cpu_and_gpu_inert(tmp_path, profile, gpu, cpu, code):
    (tmp_path / "monitor.sha256").write_text("a" * 64 + "\n")
    acc = SimpleNamespace(config=load_spark_config(profile.host), env_value=lambda _: str(tmp_path))
    guard = setup.service_guard(profile, acc)
    assert guard == observation.instrument(guard, "monitor")
    assert guard.count("--query-compute-apps=pid") == 2 and "oom_kill 0" in guard
    a = guard[guard.index("    cpu_series=") : guard.index("    readmem=")]
    b = guard[guard.index("    gpu_series=") : guard.index("    list_services()")]
    assert "docker" not in a + b and "drop_caches" not in a + b
    fake = r"""
set -euo pipefail
ticks=100
capture() { "$@" || return 1; printf '@'; }
sleep() { [[ "$1" != 3 || "$cpu" != *badwait* ]]; }
busy(){
    idx=$(wc -c <counter)
    printf x >>counter
    value=$(printf '%s' "$cpu" | cut -d, -f$((idx/2+1)))
    if [[ $value == error ]]; then return 1; fi
    if (( idx % 2 == 0 )); then echo 100; else echo "$((100+value))"; fi
}
fields=mock
expected="NVIDIA GB10, 12.1, test, 0"
nvidia-smi(){
    idx=$(wc -c <gpu_count)
    value=$(printf '%s' "$gpu" | cut -d, -f$((idx+1)))
    if [[ "$1" == --query-gpu* ]]; then
        printf x >>gpu_count
        if [[ $value == device ]]; then echo wrong
        elif [[ $value == error ]]; then return 1
        else echo "${expected%0}$value"; fi
    elif [[ $value == pid ]]; then echo 42; fi
}
"""
    for name in ["counter", "gpu_count"]:
        (tmp_path / name).touch()
    cmd = f"cpu={cpu}\ngpu={gpu}\n" + fake + a + b + 'echo "$gpu_series/200/$cpu_series"\n'
    res = subprocess.run(
        ["bash", "-s"], input=cmd, cwd=tmp_path, capture_output=True, text=True, timeout=10
    )
    assert res.returncode == code, res.stderr
    if not code:
        assert res.stdout == f"{gpu}/200/{cpu}\n"
        profile.require(res.stdout.strip())
