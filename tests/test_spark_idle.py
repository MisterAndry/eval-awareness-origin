"""Prospective Spark-B GPU window, inert shell fixtures under docs/methods/compute.md."""

import json
import subprocess
from dataclasses import asdict
from pathlib import Path
from types import SimpleNamespace

import pytest

from evalaware.compute import spark_folder_observation as observation
from evalaware.compute import spark_setup
from evalaware.compute.spark_exclusive import Exclusive, IdleRule, Paced, Window, parse_idle
from evalaware.utils.config import from_dict, load_spark_config, load_yaml


@pytest.fixture
def profile(tmp_path):
    cfg = from_dict(Exclusive, load_yaml(Path("configs/compute/qwen-spark.yaml")))
    old = Window(**asdict(cfg), settle_s=5, zeros=3, pulse_pct=2, gap_s=1)
    rule = from_dict(IdleRule, load_yaml(Path("configs/compute/spark-b-idle.yaml")))
    assert asdict(rule) == dict(samples=10, zeros=2, pulse_pct=20, gap_s=3)
    return rule.apply(old)


@pytest.mark.parametrize(
    "series,code,n",
    [
        ("0,0,20", 0, 2),
        ("20,20,0,1,0,0", 0, 6),
        ("0,1,2,3,4,5,6,7,0,0", 0, 10),
        ("20,20,20,20,20,20,20,20,20,20,0,0", 112, 10),
        ("20,0,20,0,20,0,20,0,20,0,0", 112, 10),
        ("0,21,0,0", 111, 2),
        ("100,0,0", 111, 1),
        ("00,0,0", 109, 1),
        ("101,0,0", 109, 1),
        ("7x,0,0", 109, 1),
        ("0,device,0,0", 109, 2),
        ("0,read-error,0,0", 113, 2),
        ("0,pid,0,0", 107, 1),
        ("0,no-pids,0,0", 106, 1),
        ("0,pause", 110, 1),
    ],
)
def test_observation_and_diagnostic(tmp_path, profile, series, code, n):
    from dataclasses import replace

    (tmp_path / "monitor.sha256").write_text("a" * 64 + "\n")
    cfg = replace(profile, local=str(tmp_path))
    access = SimpleNamespace(config=load_spark_config(cfg.host), env_value=lambda _: str(tmp_path))
    script = spark_setup.service_guard(cfg, access)
    wrapped = observation.instrument(script, "initial")
    shell = wrapped[wrapped.index("    gpu_series=") : wrapped.index("    list_services()")]
    assert "docker" not in shell and "drop_caches" not in shell
    fake = r"""
set -euo pipefail
observation_phase=initial
fields=mock
expected="NVIDIA GB10, 12.1, test, 0"
capture() { "$@" || return 1; printf '@'; }
sleep() { printf '%s\n' "$1" >> delays; [[ $series != 0,pause ]]; }
nvidia-smi(){
    idx=$(wc -c <count)
    value=$(printf '%s' "$series" | cut -d, -f$((idx+1)))
    if [[ "$1" == --query-gpu* ]]; then
        printf x >> count
        if [[ $value == device ]]; then echo wrong
        elif [[ $value == read-error ]]; then return 1
        else echo "${expected%0}$value"; fi
    else
        if [[ $value == pid ]]; then echo 42; elif [[ $value == no-pids ]]; then return 1; fi
    fi
}
"""
    count = tmp_path / "count"
    count.touch()
    delays = tmp_path / "delays"
    delays.touch()
    command = f"series={series}\n" + fake + shell + 'echo "$gpu_series"\n'
    res = subprocess.run(
        ["bash", "-s"], input=command, cwd=tmp_path, capture_output=True, text=True, timeout=10
    )
    assert res.returncode == code, res.stderr
    assert count.stat().st_size == n
    expected = ",".join(series.split(",")[:n])
    assert delays.read_text().splitlines() == ["3"] * (n if code in (106, 107, 110) else n - 1)
    if code == 0:
        assert res.stdout == expected + "\n"
        assert parse_idle(cfg, f"idle 120000000 1000000000000 {expected}\n") == 120000000
    elif code in (111, 112):
        observation.save(tmp_path, res.stdout, "initial", code)
        receipt = json.loads((tmp_path / "gpu-stop.json").read_text())
        assert receipt["phase"] == "initial" and receipt["compute_pids"] == 0
        if code == 112:
            assert receipt["window"] == expected
        else:
            assert receipt["gpu_pct"] == int(expected.split(",")[-1])


@pytest.mark.parametrize(
    "series",
    [
        "0,0,0",
        "000",
        "0,00",
        "1,2,0",
        "1,0,0,2,0,0",
        "21,0,0",
        "20,0,0\n",
        "1,2,3,4,5,6,7,8,9,0,0",
        "0,0,",
        "-1,0,0",
    ],
)
def test_unreachable_replay(profile, series):
    with pytest.raises(ValueError):
        profile.require(series)


def test_archived_telemetry_unchanged(profile):
    cfg = from_dict(Exclusive, load_yaml(Path("configs/compute/qwen-spark.yaml")))
    old = Window(**asdict(cfg), settle_s=5, zeros=3, pulse_pct=2, gap_s=1)
    old.require("002000")
    with pytest.raises(ValueError):
        old.require("20,0,0")
    assert isinstance(profile, Paced)
    profile.require("20,0,0")
