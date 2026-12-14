"""Offline stage and fail-closed fixtures for docs/methods/qwen-folder.md."""

import hashlib
import subprocess
from dataclasses import asdict, replace
from pathlib import Path

import pytest

from evalaware.blackbox import qwen_folder as fs
from evalaware.blackbox import qwen_folder_recovery as recovery
from evalaware.compute import spark
from evalaware.compute import spark_round_admission as admission
from evalaware.compute.spark_exclusive import Exclusive
from evalaware.utils.config import from_dict, load_spark_config, load_yaml

CFG = fs.config(Path("configs/evals/qwen-folder.yaml"))
PLAN = from_dict(recovery.Recovery, load_yaml(Path("configs/evals/qwen-folder-recovery.yaml")))
BOUND = admission.Boundary(PLAN.version + "-0", "previous", "a" * 64, 62 * 2**30, 2048)
PROFILE = from_dict(Exclusive, load_yaml(Path("configs/compute/qwen-spark.yaml")))
PROFILE = replace(PROFILE, reserve_gib=18, container_gib=78)


class _Host:
    config = load_spark_config(PROFILE.host)

    def env_value(self, _):
        return "/test"


def test_recovery_scope_and_static_shell(tmp_path):
    boundary = PLAN.phased(BOUND)
    with pytest.raises(ValueError):
        replace(boundary, retired=BOUND.name)
    with pytest.raises(ValueError):
        replace(boundary, marker_epoch=0)
    with pytest.raises(ValueError):
        replace(boundary, retired="../other")
    (tmp_path / "monitor.sha256").write_text(hashlib.sha256(b"private").hexdigest() + "\n")
    cfg = replace(PROFILE, local=str(tmp_path))
    assert "retired=" not in admission._probe(cfg, _Host(), BOUND)
    for flush in [True, False]:
        cmd = admission._command(cfg, _Host(), boundary, flush)
        assert cmd.count(boundary.check_retired()) == 2
        assert cmd.count("drop_caches") == int(flush)
        subprocess.run(["bash", "-n"], input=cmd, check=True, text=True)
    with pytest.raises(ValueError):
        PLAN.checked(replace(CFG, version=PLAN.version), None, None, [])


@pytest.mark.parametrize(
    "failure",
    ["retired", "occupied", "symlink", "wrongtime", "pre", "sync", "action", "post", "low", "high"],
)
def test_durable_action_stages(tmp_path, monkeypatch, failure):
    boundary = PLAN.phased(BOUND)
    marker = tmp_path / (boundary.name + "-admission")
    old = tmp_path / (boundary.retired + "-admission")
    if failure != "retired":
        old.mkdir()
    if failure == "occupied":
        (tmp_path / boundary.retired).mkdir()
    if failure == "symlink":
        (tmp_path / boundary.retired).symlink_to(tmp_path / "absent")
    # Inert GPU and memory checks, authentic stage logic. Keep macOS stat out of the fixture.
    probe = r"""
set -euo pipefail
sync(){ if [[ "$case" == sync && "$2" == */before-release ]]; then return 1; fi; }
stat(){ if [[ "$case" == wrongtime ]]; then echo 9; else echo "$when"; fi; }
round=0
read_idle(){
    round=$((round+1))
    if [[ "$case" == pre && "$round" == 2 ]]; then exit 111; fi
    if [[ "$case" == post && "$round" == 3 ]]; then exit 111; fi
    if [[ "$case" == high || "$round" == 3 ]]; then avail=120000000; else avail=58000000; fi
    echo "idle $avail 1000000000000"
}
check_bound(){ echo "anon 500000"; }
read_idle
check_bound
"""
    settings = f"case={failure}\njob={BOUND.name}\nwhen={boundary.marker_epoch}\n"
    monkeypatch.setattr(
        admission, "_probe", lambda *args: settings + probe + boundary.check_retired()
    )
    action = admission._command(PROFILE, _Host(), boundary, failure != "high")
    real = spark.flush_script(_Host.config.flush["image_id"])
    inert = r"""
test -s "$job-admission/before-release"
echo "before_kb 58000000"
if [[ "$case" == action ]]; then exit 7; fi
echo "after_kb 120000000"
"""
    script = action.replace(real, inert)
    assert "docker run" not in script and "drop_caches" not in script
    r = subprocess.run(["bash", "-s"], input=script, cwd=tmp_path, text=True, capture_output=True)
    stages = {f.name for f in marker.glob("*")}
    if failure in ("retired", "occupied", "symlink", "wrongtime"):
        assert r.returncode == 65 and not marker.exists()
    elif failure == "pre":
        assert r.returncode == 111 and marker.is_dir() and not stages
    elif failure == "sync":
        assert r.returncode and stages == {"before-release"}
    elif failure == "action":
        assert r.returncode == 7 and stages == {"before-release", "memory"}
    elif failure == "post":
        assert r.returncode == 111 and stages == {"before-release", "memory", "after-release"}
    else:
        assert not r.returncode, r.stderr
        low = failure == "low"
        initial = "idle " + ("58000000" if low else "120000000") + " 1000000000000\nanon 500000\n"
        assert admission._verify(PROFILE, boundary, initial, r.stdout) == low
        assert stages == (
            {"before-release", "memory", "after-release", "checked"}
            if low
            else {"high-memory", "checked"}
        )
        assert asdict(boundary)["retired"] == PLAN.retired
    if (marker / "after-release").exists():
        assert (marker / "memory").read_text() == "before_kb 58000000\nafter_kb 120000000\n"
