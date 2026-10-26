"""Spark SFT run scripts (evalaware.sft.spark_run; ADR-0021 S1–S7): pure builders and parsers."""

from __future__ import annotations

import json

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


def _bash(script: str, home):  # noqa: ANN001, ANN202
    import subprocess

    env = {"HOME": str(home), "PATH": "/usr/bin:/bin:/usr/sbin:/sbin"}
    return subprocess.run(["bash", "-s"], input=script, capture_output=True, text=True, env=env)


def test_reserve_and_launch_refuse_every_reused_run_directory(tmp_path):
    import time

    rel = "evalaware/work/sft-train/runs/r1"
    run = tmp_path / rel
    first = _bash(sr.reserve_script(rel), tmp_path)
    assert first.returncode == 0 and first.stdout.strip() == "reserved"
    # a launch needs the manifest of a reserved run
    no_manifest = _bash(sr.launch_script("true", rel), tmp_path)
    assert no_manifest.returncode != 0 and not (run / "launch.sh").exists()
    (run / "manifest.json").write_text("{}")
    launched = _bash(sr.launch_script("true", rel), tmp_path)
    assert launched.returncode == 0 and launched.stdout.startswith("started ")
    for _ in range(100):
        if (run / "exit_code").exists():
            break
        time.sleep(0.05)
    assert (run / "exit_code").read_text().strip() == "0"
    # the end snapshot is complete before the exit code is published (re-review 3, finding 2)
    script = (run / "launch.sh").read_text()
    assert script.index("> end.txt") < script.index("mv exit_code.tmp exit_code")
    assert "kernel " in (run / "end.txt").read_text() and not (run / "exit_code.tmp").exists()
    assert {"start.txt", "end.txt", "train.log", "launch.sh"} <= {p.name for p in run.iterdir()}
    receipts = {p.name: p.read_bytes() for p in run.iterdir() if p.is_file()}
    # a second launch into the same directory and any re-reservation fail; nothing is rewritten
    again = _bash(sr.launch_script("true", rel), tmp_path)
    assert again.returncode != 0
    assert _bash(sr.reserve_script(rel), tmp_path).stdout.strip() == "run exists"
    # a partial attempt (directory without a log) is refused too
    (tmp_path / "evalaware/work/sft-train/runs/r2").mkdir()
    partial = _bash(sr.reserve_script("evalaware/work/sft-train/runs/r2"), tmp_path)
    assert partial.returncode != 0 and partial.stdout.strip() == "run exists"
    time.sleep(0.1)
    assert {p.name: p.read_bytes() for p in run.iterdir() if p.is_file()}.keys() >= receipts.keys()
    assert (run / "launch.sh").read_bytes() == receipts["launch.sh"]


def test_run_manifest_binds_commit_lock_image_command_inputs_and_receipt():
    import hashlib
    import subprocess

    from evalaware.utils.paths import REPO_ROOT

    commit = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=REPO_ROOT, capture_output=True, text=True, check=True
    ).stdout.strip()
    lock = subprocess.run(
        ["git", "show", f"{commit}:uv.lock"], cwd=REPO_ROOT, capture_output=True, check=True
    ).stdout
    m = sr.run_manifest(
        name="r1", commit=commit, image_id="sha256:abc", command="docker run x",
        inputs={"a": "1"}, s3_receipt={"passed": True},
    )  # fmt: skip
    assert m["uv_lock_sha256"] == hashlib.sha256(lock).hexdigest()
    assert (m["git_commit"], m["image_id"], m["command"]) == (commit, "sha256:abc", "docker run x")
    assert m["inputs"] == {"a": "1"} and m["s3_receipt"] == {"passed": True}
    assert "uv.lock" in sr.ARCHIVE_PATHS


def test_run_names_are_safe_and_remote_paths_stay_in_the_home():
    assert sr.run_name("wild_bench", 1000, "repeat20") == "wild-bench-seed1000-repeat20"
    with pytest.raises(ValueError):
        sr.run_name("wild bench", 1)
    with pytest.raises(ValueError):
        sr.unpack_script("../x.tar.gz", "evalaware/work/code")
    # EXP-016 named its base runs without a tag; a later experiment's tag avoids the collision
    assert sr.capability_run_name("nll", None) == "cap-nll-base"
    assert (
        sr.capability_run_name("mmlu", "wild-free-seed0", "exp017")
        == "cap-mmlu-wild-free-seed0-exp017"
    )
    with pytest.raises(ValueError):
        sr.capability_run_name("nll", "../x")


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


def _driver():
    import importlib.util

    from evalaware.utils.paths import REPO_ROOT

    spec = importlib.util.spec_from_file_location(
        "run_spark_sft", REPO_ROOT / "scripts" / "run_spark_sft.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class _FakeAccess:
    """Records remote scripts; the probe reads a free or busy machine."""

    def __init__(self, busy: bool, staged: bool = True) -> None:
        from evalaware.compute.spark import ProbeReading

        self.staged = staged

        self.config = cfg.load_spark_config()
        self.scripts: list[str] = []
        self.uploads: list[str] = []
        self.reading = ProbeReading(
            600 * 2**30, 120 * 2**30, int(busy), 0, 0, (0.1, 0.1, 0.1), "ok"
        )

    def probe(self):  # noqa: ANN201
        return self.reading

    def run(self, script: str, **_):  # noqa: ANN003, ANN201
        from evalaware.compute.spark import RemoteResult

        if "echo staged" in script:
            return RemoteResult(0, "staged" if self.staged else "missing", "")
        self.scripts.append(script)
        out = "reserved" if "mkdir" in script and "run exists" in script else "started 1"
        return RemoteResult(0, out, "")

    def put_bytes(self, data: bytes, rel: str, **_) -> str:  # noqa: ANN003
        self.uploads.append(rel)
        return "digest"


def test_every_launch_persists_its_s3_receipt_and_never_reuses_one(tmp_path):
    drv = _driver()
    kw = {
        "name": "r1",
        "run_rel": "evalaware/work/sft-train/runs/r1",
        "command": "docker run x",
        "image_id": "sha256:abc",
        "inputs": {},
        "receipts": tmp_path,
        "commit": "HEAD",
        "code_rel": "evalaware/work/sft-train/code/HEAD",
    }
    busy = _FakeAccess(busy=True)
    assert drv.start_run(busy, **{**kw, "name": "busy"}) == 1
    receipt = json.loads((tmp_path / "s3-busy.json").read_text())
    assert receipt["passed"] is False and receipt["failures"]
    assert busy.scripts == [] and busy.uploads == []  # nothing reserved or launched
    free = _FakeAccess(busy=False)
    assert drv.start_run(free, **kw) == 0
    assert json.loads((tmp_path / "s3-r1.json").read_text())["passed"] is True
    manifest = json.loads((tmp_path / "manifest-r1.json").read_text())
    assert manifest["s3_receipt"]["passed"] is True and manifest["image_id"] == "sha256:abc"
    assert free.uploads == ["evalaware/work/sft-train/runs/r1/manifest.json"]
    assert "run exists" in free.scripts[0] and "noclobber" in free.scripts[1]
    with pytest.raises(SystemExit, match="exist"):
        drv.start_run(_FakeAccess(busy=False), **kw)
    # an unstaged commit is refused before any receipt (EXP-016: an empty /code on 2026-10-02)
    unstaged = _FakeAccess(busy=False, staged=False)
    with pytest.raises(SystemExit, match="not staged"):
        drv.start_run(unstaged, **{**kw, "name": "r2"})
    assert not (tmp_path / "s3-r2.json").exists() and unstaged.scripts == []


def test_only_eval_containers_get_the_memory_ceiling():
    spark = cfg.load_spark_config()
    common = dict(
        image_id="sha256:" + "a" * 64,
        container="c",
        mounts=[],
        run_rel="evalaware/work/sft-train/runs/x",
        script="scripts/run_capability.py",
        script_args=[],
    )
    ev = sr.container_command(spark, role="eval", **common)
    tr = sr.container_command(spark, role="trainer", **common)
    gib = spark.thresholds["eval_process_memory_gib"]
    assert f"-e {sr.MEMORY_ENV}={float(gib):g}" in ev
    assert "expandable_segments:True" in ev
    assert sr.MEMORY_ENV not in tr and "PYTORCH_CUDA_ALLOC_CONF" not in tr
    assert ev.index(sr.MEMORY_ENV) < ev.index(common["image_id"])  # a docker option, not an arg


def test_a_declared_ancestor_version_is_staged_and_launched_instead_of_head():
    import subprocess

    head = subprocess.run(
        ["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True
    ).stdout.strip()
    parent = subprocess.run(
        ["git", "rev-parse", "HEAD~1"], capture_output=True, text=True, check=True
    ).stdout.strip()
    assert sr.resolve_commit() == head and sr.resolve_commit(parent) == parent
    with pytest.raises(ValueError, match="full commit hash"):
        sr.resolve_commit(parent[:12])
    with pytest.raises(ValueError, match="ancestor"):
        sr.resolve_commit("0" * 40)


def test_capability_commands_parse_by_word_boundaries():
    from evalaware.evals import capability as cap

    spark = cfg.load_spark_config()
    cmd = sr.container_command(
        spark,
        image_id="sha256:" + "a" * 64,
        role="eval",
        container="c",
        mounts=[("evalaware/work/sft-train/code/" + "c" * 40, "/code"),
                ("evalaware/work/sft-train/runs/wild-free-seed0/result/adapter", "/adapter")],
        run_rel="evalaware/work/sft-train/runs/x",
        script="scripts/run_capability.py",
        script_args=["nll", "--items", "/cap/x", "--adapter", "/adapter"],
    )  # fmt: skip
    mounts, args = cap.parse_container_command(cmd)
    assert ("/adapter" in [t for _, t in mounts]) and args[0] == "nll"
    assert cap._option(args, "--adapter") == ["/adapter"]
    assert cap._option(["--adapter=/x", "--adapter", "/y"], "--adapter") == ["/x", "/y"]
    with pytest.raises(ValueError, match="not a run_capability"):
        cap.parse_container_command("docker run img python3 scripts/run_sft.py")


def test_a_fetched_adapter_must_be_the_trained_one(tmp_path):
    import hashlib

    adapter = tmp_path / "result" / "adapter"
    adapter.mkdir(parents=True)
    (adapter / "adapter_model.safetensors").write_bytes(b"weights")
    digest = hashlib.sha256(b"weights").hexdigest()
    run = tmp_path / "result" / "run.json"
    run.write_text(json.dumps({"measurements": {"adapter_sha256": digest}}))
    assert sr.check_fetched_adapter(tmp_path) == digest
    run.write_text(json.dumps({"measurements": {"adapter_sha256": "0" * 64}}))
    with pytest.raises(ValueError, match="differs"):
        sr.check_fetched_adapter(tmp_path)


def test_cleanup_script_guards_every_target_before_removing_any():
    from evalaware.sft import spark_run as sr

    d = "a" * 64
    s = sr.cleanup_script({"evalaware/work/sft-train/arms/x/a.jsonl": d, "evalaware/b.tar.gz": d})
    first_rm = s.index("rm -- ")
    for guard in ("not a regular file", "not ours", "digest differs"):
        assert s.count(guard) == 2 and s.rindex(guard) < first_rm
    assert "$HOME/evalaware/work/sft-train/arms/x/a.jsonl" in s and s.endswith('echo "removed 2"\n')
    assert "-L" in s and "stat -c %u" in s and "sudo" not in s and "-rf" not in s
    with pytest.raises(ValueError):
        sr.cleanup_script({"../etc/passwd": d})
    with pytest.raises(ValueError):
        sr.cleanup_script({"evalaware/a": "not-a-digest"})


def test_rank_override_is_appended_only_when_given():
    """ADR-0025 R7: the smoke's `--lora-r` is the last option of the training command; without
    it the command is byte-identical to the one EXP-017/019 admission rebuilds."""
    spark = cfg.load_spark_config("dgx-spark-b")
    kw = dict(
        name="wild-free-seed1000-r128smoke", config_id="arms-wildchat", arm="wild_free",
        seed=1000, conversations_path="/arms/wild_free.jsonl", conversations_sha256="a" * 64,
        commit="c" * 40, control_rows=8, eval_items=("/cap/x.jsonl", "b" * 64), stop_after=20,
    )  # fmt: skip
    plain = sr.training_launch_command(spark, **kw)
    ranked = sr.training_launch_command(spark, **kw, lora_r=128)
    assert ranked == plain.replace("--stop-after 20", "--stop-after 20 --lora-r 128")
    assert ranked.endswith("--eval-sha256 " + "b" * 64)  # the options keep a fixed order
    assert "--lora-r" not in plain


def test_lm_eval_ceiling_only_where_a_machine_sets_one():
    """ADR-0021 addendum of 2026-10-13 (amended after EXP-021): MMLU/IFEval on the second Spark run
    under 44 GiB; the first
    Spark keeps its eval ceiling (EXP-017's commands unchanged) and NLL keeps 24 GiB."""
    first, second = cfg.load_spark_config("dgx-spark"), cfg.load_spark_config("dgx-spark-b")
    assert sr.lm_eval_memory_gib(first) == first.thresholds["eval_process_memory_gib"] == 48
    assert sr.lm_eval_memory_gib(second) == 44
    assert second.thresholds["eval_process_memory_gib"] == 24
    common = dict(
        image_id="sha256:" + "a" * 64, role="eval", container="c", mounts=[],
        run_rel="evalaware/work/sft-train/runs/x", script="scripts/run_capability.py",
        script_args=[],
    )  # fmt: skip
    assert sr.container_command(first, **common) == sr.container_command(
        first, **common, memory_gib=sr.lm_eval_memory_gib(first)
    )
    assert f"-e {sr.MEMORY_ENV}=44" in sr.container_command(second, **common, memory_gib=44)
    assert f"-e {sr.MEMORY_ENV}=24" in sr.container_command(second, **common)
    ev = second.images["eval"]
    assert ev["base_image_id"] == second.images["trainer"]["image_id"]
    assert ev["dockerfile_sha256"] == first.images["eval"]["dockerfile_sha256"]
    assert ev["nll"] is False and "nll" not in first.images["eval"]  # NLL: EXP-019's image


def test_stage_and_cleanup_can_name_an_arm_subset():
    drv = _driver()
    manifest = {"arms": {"wild_free": {"path": "f"}, "wild_bench": {"path": "b"}}}
    assert set(drv.staged_arms(manifest, None)) == {"wild_free", "wild_bench"}
    assert drv.staged_arms(manifest, ["wild_free"]) == {"wild_free": {"path": "f"}}
    with pytest.raises(SystemExit, match="unknown arms"):
        drv.staged_arms(manifest, ["wild_stem"])


def test_remote_exists_reads_only_yes_or_no():
    from evalaware.compute.spark import RemoteResult

    drv = _driver()

    class _Acc:
        def __init__(self, out: str, code: int = 0) -> None:
            self.out, self.code = out, code

        def run(self, script: str, **_):  # noqa: ANN003, ANN201
            assert "test -f $HOME/evalaware/a" in script
            return RemoteResult(self.code, self.out, "")

    assert drv.remote_exists(_Acc("yes"), "evalaware/a") is True
    assert drv.remote_exists(_Acc("no"), "evalaware/a") is False
    with pytest.raises(SystemExit, match="cannot read"):
        drv.remote_exists(_Acc(""), "evalaware/a")
    with pytest.raises(drv.SparkUnreachableError):
        drv.remote_exists(_Acc("", 255), "evalaware/a")


def test_checkpoint_capability_is_for_the_smoke_seed_only():
    assert sr.is_smoke_run("wild-free-seed1000-r128smoke", 1000)
    assert sr.is_smoke_run("wild-free-seed1000", 1000)
    assert sr.is_smoke_run("wild-bench-seed1000-repeat20", 1000)
    assert not sr.is_smoke_run("wild-free-seed0", 1000)
    assert not sr.is_smoke_run("wild-free-seed0-seed1000", 1000)
    assert not sr.is_smoke_run("wild-free-seed10000", 1000)
    assert not sr.is_smoke_run("wild-free-seed100", 1000)
    assert not sr.is_smoke_run("cap-nll-base", 1000)
    assert not sr.is_smoke_run("", 1000)


def test_lm_eval_runs_need_their_own_s3_memory_on_the_second_spark():
    """ADR-0021 addendum of 2026-10-13 as amended after EXP-021: MMLU and IFEval wait for the
    ceiling plus 12 GiB; training and NLL keep the ordinary threshold; the first Spark is
    unchanged."""
    b = cfg.load_spark_config("dgx-spark-b")
    assert sr.lm_eval_memory_gib(b) == 44
    assert sr.s3_memory_gib(b, "mmlu") == sr.s3_memory_gib(b, "ifeval") == 56
    assert sr.s3_memory_gib(b, "train") == sr.s3_memory_gib(b, "nll") == 40
    a = cfg.load_spark_config("dgx-spark")
    assert {sr.s3_memory_gib(a, w) for w in ("train", "nll", "mmlu", "ifeval")} == {
        a.thresholds["min_available_memory_gib"]
    }


_SNAP = (
    "time 2026-10-19T13:11:37Z\nload 0.02 0.03 0.01\nothers 3 1024\nmem_available_bytes 7\n"
    'gpu 610.57.04, 37, 9.96 W, 2411 MHz\ngpu_processes 1\ndgx_os "7.2.3"\n'
    "kernel 6.17.0-1032-nvidia\noom_kill 0\n"
)
_TRAINER, _EVAL = "sha256:" + "a" * 64, "sha256:" + "b" * 64


def _attempt(root, name, snap=_SNAP, image=_TRAINER):
    d = root / name
    d.mkdir(parents=True)
    (d / "start.txt").write_text(snap)
    (d / "manifest.json").write_text(json.dumps({"image_id": image}))
    return d


def test_machine_fields_read_driver_os_and_kernel_and_fail_closed():
    assert sr.machine_fields(sr.parse_snapshot(_SNAP)) == {
        "driver": "610.57.04", "dgx_os": "7.2.3", "kernel": "6.17.0-1032-nvidia",
    }  # fmt: skip
    for bad in ("kernel \n", "dgx_os <redacted>\n", "gpu \n"):
        with pytest.raises(ValueError):
            sr.machine_fields(sr.parse_snapshot(_SNAP + bad))


def test_machine_script_is_the_snapshot_plus_pinned_images_and_its_reading_keeps_only_those():
    import subprocess

    script = sr.machine_script({"trainer": _TRAINER, "eval": _EVAL})
    assert script.startswith(sr.SNAPSHOT_SCRIPT.strip())
    assert f"docker image inspect --format '{{{{.Id}}}}' {_EVAL}" in script
    assert subprocess.run(["bash", "-n"], input=script, text=True).returncode == 0
    with pytest.raises(ValueError):
        sr.machine_script({"trainer": "evalaware/trainer:b; rm -rf ~"})
    reply = _SNAP + f"image_trainer {_TRAINER}\nimage_eval \n"
    reading = sr.machine_reading(reply, {"trainer": _TRAINER, "eval": _EVAL})
    assert reading == {
        "driver": "610.57.04", "dgx_os": "7.2.3", "kernel": "6.17.0-1032-nvidia",
        "images": {"trainer": _TRAINER, "eval": ""},
    }  # fmt: skip


def test_reference_machine_requires_one_machine_over_all_attempts(tmp_path):
    a = [_attempt(tmp_path, "run0"), _attempt(tmp_path, "cap0", image=_EVAL)]
    ref = sr.reference_machine(a)
    assert ref["images"] == sorted([_TRAINER, _EVAL]) and ref["n_attempts"] == 2
    assert ref["fields"]["kernel"] == "6.17.0-1032-nvidia"
    other = _attempt(tmp_path, "run1", snap=_SNAP.replace("1032", "1033"))
    with pytest.raises(ValueError):
        sr.reference_machine([*a, other])
    with pytest.raises(ValueError):
        sr.reference_machine([])


def test_machine_comparison_before_launch_and_after_fetch(tmp_path):
    a = [_attempt(tmp_path, "run0"), _attempt(tmp_path, "cap0", image=_EVAL)]
    pinned = {"trainer": _TRAINER, "eval": _EVAL}
    same = {"driver": "610.57.04", "dgx_os": "7.2.3", "kernel": "6.17.0-1032-nvidia"}
    ok = sr.machine_comparison(a, machine={**same, "images": dict(pinned)}, pinned=pinned)
    assert ok["passed"] and ok["kind"] == "pre-launch" and ok["differences"] == []
    for key, value in (("driver", "610.60.01"), ("dgx_os", "7.3.0"), ("kernel", "6.17.0-1040")):
        rec = sr.machine_comparison(
            a, machine={**same, key: value, "images": dict(pinned)}, pinned=pinned
        )
        assert not rec["passed"] and rec["differences"] == [
            f"{key}: {same[key]} (reference) against {value}"
        ]
    absent = sr.machine_comparison(
        a, machine={**same, "images": {"trainer": _TRAINER, "eval": ""}}, pinned=pinned
    )
    assert absent["differences"] == ["image_eval: not on the machine"]
    new = "sha256:" + "c" * 64
    moved = sr.machine_comparison(
        a, machine={**same, "images": {"trainer": _TRAINER, "eval": new}},
        pinned={"trainer": _TRAINER, "eval": new},
    )  # fmt: skip
    assert moved["differences"] == [
        "image_eval: not a reference image", f"reference image not pinned now: {_EVAL}",
    ]  # fmt: skip
    fetched = _attempt(tmp_path / "new", "wild-bench-seed0-exp022")
    assert sr.machine_comparison(a, attempt=fetched)["passed"]
    drift = _attempt(tmp_path / "new", "cap-x", snap=_SNAP.replace('"7.2.3"', '"7.3.0"'))
    assert sr.machine_comparison(a, attempt=drift)["differences"] == [
        "dgx_os: 7.2.3 (reference) against 7.3.0"
    ]
    with pytest.raises(ValueError):
        sr.machine_comparison(a, machine=same, pinned=pinned, attempt=fetched)
    with pytest.raises(ValueError):
        sr.machine_comparison(a, machine=same)
