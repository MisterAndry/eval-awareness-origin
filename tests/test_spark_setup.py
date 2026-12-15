"""Offline checks for the Spark-B setup and external host monitor."""

import subprocess
from pathlib import Path

import pytest

from evalaware.compute import spark_setup as setup
from evalaware.utils.config import load_yaml


def test_runtime_uses_complete_snapshot():
    run = setup.runtime(Path("configs/compute/qwen-spark-runtime.yaml"))
    pin = load_yaml(Path(run.weights))
    script = setup.weights_script(pin, run.bytes, True)
    assert script.count("guarded curl") == len(pin["sha256"]) == 14
    assert script.count(pin["revision"]) == 14
    assert script.count("sha256sum -c") == 14
    assert "curl" not in setup.weights_script(pin, run.bytes, False)
    assert run.image_id in setup.image_script(run)
    assert run.manifest in setup.image_script(run)
    assert run.revision in setup.image_script(run)
    for name in ("../out", "a b", "--url", ".."):
        with pytest.raises(ValueError):
            setup.weights_script({**pin, "sha256": {name: "a" * 64}}, 1, True)


@pytest.mark.parametrize(
    "available,oom,ok",
    [("2", 0, True), ("1", 0, False), ("9", 1, False), ("unknown", 0, False), ("11", 0, False)],
)
def test_monitor_refusals(tmp_path, available, oom, ok):
    synthetic = f"""
set -euo pipefail
capture(){{ "$@" || return 1; printf @; }}
samples=host
expected_total=10
reserve_kib=2
awk(){{ echo {available}; }}
grep(){{ echo oom_kill {oom}; }}
sleep(){{ :; }}
"""
    out = subprocess.run(
        ["bash", "-s"],
        cwd=tmp_path,
        input=synthetic + setup.WATCH + "guarded echo success\n",
        text=True,
        capture_output=True,
    )
    assert (out.returncode == 0) == ok
    assert ("success" in out.stdout) == ok


@pytest.mark.parametrize("deviation", ["", "extra", "missing", "changed", "failed", "duplicate"])
def test_only_unchanged_exporters(tmp_path, deviation):
    import hashlib
    from dataclasses import replace
    from types import SimpleNamespace

    from evalaware.utils.config import from_dict, load_spark_config

    cfg_path = Path("configs/compute/qwen-spark.yaml")
    cfg = replace(
        from_dict(setup.Exclusive, load_yaml(cfg_path), where=str(cfg_path)), local=str(tmp_path)
    )
    acc = SimpleNamespace(config=load_spark_config(cfg.host), env_value=lambda _: str(tmp_path))
    digest = hashlib.sha256(b"snapshot\n").hexdigest()
    (tmp_path / "monitor.sha256").write_text(digest + "\n")
    source = setup.service_guard(cfg, acc)
    assert "drop_caches" not in source
    part = source[source.index("    list_services") : source.index("    query=")]
    ids = ["1" * 64, "2" * 64]
    if deviation == "extra":
        ids.append("3" * 64)
    elif deviation == "missing":
        ids.pop()
    elif deviation == "duplicate":
        ids[1] = ids[0]
    script = """
set -euo pipefail
capture(){ "$@" || return 1; printf @; }
# macOS may lack GNU sha256sum
sha256sum(){ shasum -a 256; }
docker(){
  if [[ "$1" == ps ]]; then
    printf '%s\\n' IDS
    RETURN
  else echo SNAPSHOT; fi
}
"""
    script = (
        script.replace("IDS", " ".join(ids))
        .replace("RETURN", "return 1" if deviation == "failed" else ":")
        .replace("SNAPSHOT", "changed" if deviation == "changed" else "snapshot")
    )
    result = subprocess.run(
        ["bash", "-s"], input=script + part + "echo done\n", text=True, capture_output=True
    )
    assert (result.stdout == "done\n") == (not deviation)
