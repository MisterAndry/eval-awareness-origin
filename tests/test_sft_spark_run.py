"""Spark SFT run scripts (evalaware.sft.spark_run; ADR-0021 S1–S7): pure builders and parsers."""

from __future__ import annotations

import pytest

from evalaware.sft import spark_run as sr
from evalaware.utils import config as cfg


def test_trainer_command_runs_the_pinned_image_offline_as_the_user_with_read_only_inputs():
    spark = cfg.load_spark_config()
    cmd = sr.trainer_command(
        spark,
        code_rel="evalaware/work/sft-train/code/abc",
        arms_rel="evalaware/work/sft-train/arms/arms-wildchat",
        run_rel="evalaware/work/sft-train/runs/wild-bench-seed1000",
        container="evalaware-train-wild-bench-seed1000",
        script_args=["--arm", "wild_bench", "--seed", "1000"],
    )
    assert spark.images["trainer"]["image_id"] in cmd
    assert "--network none" in cmd and '--user "$(id -u):$(id -g)"' in cmd
    assert "--label evalaware.role=trainer" in cmd  # seen by the free-machine check (S3)
    for mount in ("/hf:ro", "/code:ro", "/arms:ro", "runs/wild-bench-seed1000:/out"):
        assert mount in cmd
    assert "HF_HUB_OFFLINE=1" in cmd and cmd.endswith("--arm wild_bench --seed 1000")


def test_launch_script_is_detached_write_once_and_records_both_snapshots():
    script = sr.launch_script("docker run x", "evalaware/work/sft-train/runs/r1")
    assert script.startswith("set -e\numask 077\n")
    assert "if [ -e $HOME/evalaware/work/sft-train/runs/r1/train.log ]; then" in script
    assert "nohup bash" in script and "> start.txt" in script and "> end.txt" in script
    assert "echo $? > exit_code" in script and "monitor.tsv" in script


def test_run_names_are_safe_and_remote_paths_stay_in_the_home():
    assert sr.run_name("wild_bench", 1000, "repeat20") == "wild-bench-seed1000-repeat20"
    with pytest.raises(ValueError):
        sr.run_name("wild bench", 1)
    with pytest.raises(ValueError):
        sr.unpack_script("../x.tar.gz", "evalaware/work/code")


def test_parsers_read_progress_snapshots_and_the_monitor():
    assert sr.parse_progress("done 0\nlast line\n1\t2\t3") == {
        "state": "done",
        "code": 0,
        "rest": "last line\n1\t2\t3",
    }
    assert sr.parse_progress("running 1\n")["state"] == "running"
    with pytest.raises(ValueError):
        sr.parse_progress("garbage")
    snap = sr.parse_snapshot(
        "time 2026-10-02T00:00:00Z\nload 0.10 0.20 0.30\nothers 12 3072\n"
        "mem_available_bytes 1024\ngpu 580.126.09, 41, 4.52 W, 208 MHz\ngpu_processes 0\n"
        "dgx_os 7.2.3\nkernel 6.17.0\n"
    )
    assert snap["load"] == [0.1, 0.2, 0.3] and snap["other_processes"] == 12
    assert snap["other_rss_bytes"] == 3072 and snap["mem_available_bytes"] == 1024
    mon = sr.parse_monitor("1\t500\t41, 30.1 W, 2400 MHz\n2\t300\t55, 90 W, 2400 MHz\nbad\n")
    assert mon == {"samples": 2, "min_mem_available_bytes": 300, "max_gpu_temperature_c": 55.0}
