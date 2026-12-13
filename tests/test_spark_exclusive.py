"""No SSH. Exercise exclusive admission and irreversible boundary failures."""

import subprocess
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import pytest

from evalaware.compute import spark_exclusive as ex
from evalaware.utils.config import from_dict, load_spark_config, load_yaml

PATH = Path("configs/compute/qwen-spark.yaml")
LOW = "idle 37000000 1000000000000\n"
HIGH = "idle 110000000 1000000000000\n"
PAIR = "before_kb 37000000\nafter_kb 110000000\n"


class Fake:
    def __init__(self, *receipts):
        self.commands = []
        self.receipts = iter(receipts)
        self.config = load_spark_config("dgx-spark-b")

    def run(self, command, **kwargs):
        self.commands.append(command)
        return SimpleNamespace(stdout=next(self.receipts), stderr="", returncode=0)


@pytest.fixture
def profile(tmp_path):
    return replace(from_dict(ex.Exclusive, load_yaml(PATH), where=str(PATH)), local=str(tmp_path))


@pytest.mark.parametrize("before,pair", [(LOW, PAIR), (HIGH, "")])
def test_one_boundary(profile, before, pair):
    access = Fake(before, before + pair + HIGH, HIGH)
    receipt = ex.prepare_memory(profile, access)
    assert receipt["flush"] == bool(pair)
    assert ("drop_caches" in access.commands[-1]) == bool(pair)
    assert ex.admit(profile, access) == 110000000
    with pytest.raises(RuntimeError):
        ex.prepare_memory(profile, access)


@pytest.mark.parametrize("bad", ["", "!", LOW + LOW, LOW.strip(), "idle 1 3\n", "idle 0 1\n"])
def test_unreadable(profile, bad):
    access = Fake(bad)
    with pytest.raises(ValueError):
        ex.prepare_memory(profile, access)
    assert len(access.commands) == 1
    assert "drop_caches" not in access.commands[0]


@pytest.mark.parametrize("after", ["", LOW + PAIR + LOW, HIGH + PAIR + HIGH, LOW + HIGH])
def test_unconfirmed_is_terminal(profile, after):
    access = Fake(LOW, after)
    with pytest.raises(ValueError):
        ex.prepare_memory(profile, access)
    with pytest.raises(RuntimeError):
        ex.prepare_memory(profile, access)
    with pytest.raises(FileNotFoundError):
        ex.admit(profile, access)
    assert len(access.commands) == 2


@pytest.mark.parametrize(
    "change",
    [
        "docker(){ return 1; }",
        "docker(){ echo active; }",
        "nvidia-smi(){ return 1; }",
        "nvidia-smi(){ echo 'NVIDIA GB10, 12.1, 610.57.04, 1'; }",
        "grep(){ echo 'oom_kill 1'; }",
        "df(){ echo 'Avail'; echo 12; }",
        "awk(){ echo broken; }",
        "",
    ],
)
def test_remote_guard_precedes_action(profile, change):
    # Never execute the mutation script, even in a stubbed shell.
    mocks = r"""
uname(){ echo aarch64; }
sleep(){ :; }
getconf(){ echo 100; }
awk(){ if [[ "$2" == /proc/meminfo ]]; then
    echo 'MemTotal: 127600748'
    echo 'MemAvailable: 37000000'
else echo 101; fi; }
df(){ echo Avail; echo 1000000000000; }
grep(){ echo 'oom_kill 0'; }
nvidia-smi(){ if [[ "$1" == --query-gpu* ]]; then echo 'NVIDIA GB10, 12.1, 610.57.04, 0'; fi; }
docker(){ :; }
"""
    command = mocks + change + "\n" + ex.idle_script(profile, Fake()) + "echo admitted\n"
    run = subprocess.run(["bash", "-s"], input=command, capture_output=True, text=True)
    assert (run.returncode == 0) == (not change), run.stderr
    assert ("admitted" in run.stdout) == (not change)
