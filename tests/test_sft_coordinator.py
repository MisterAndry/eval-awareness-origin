"""EXP-019 run admission and sequential coordination (evalaware.sft.coordinator; task-4 review
R1–R3 and re-review F1, F2, F4, F5).

The recorded container commands come from the real `scripts/run_spark_sft.py` (`launch` and
`capability --what nll`) with the Spark access replaced by a fake, so the admission contract is
checked against what the orchestration actually launches. Run directories are synthetic. Each
negative case is a plausible wrong input that admission or coordination must refuse.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json

import numpy as np
import pytest

from evalaware.sft import coordinator as co
from evalaware.utils.config import load_capability_config, load_spark_config
from evalaware.utils.paths import DATA_DIR, REPO_ROOT

SPARK = load_spark_config("dgx-spark-b")
IMAGE = SPARK.images["trainer"]["image_id"]
COMMIT = "c" * 40
LOCK = "l" * 64
ACC = {"optimizer_steps": 3, "packed_sha256": "p" * 64}
CAP = load_capability_config()
HELD = CAP.heldout_nll["file_sha256"]


def _rss():
    spec = importlib.util.spec_from_file_location("rss", REPO_ROOT / "scripts" / "run_spark_sft.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def commands():
    """{"train": manifest command of `launch` (wild_stem seed 0), "nll": of `capability --what
    nll --run wild-stem-seed0 --tag exp019`, "conv": the arm's prepared digest} from the real
    orchestration (needs the local prepared arms and held-out manifest)."""
    import sys

    arms = DATA_DIR / "processed" / "sft-arms" / "arms-wildchat-stem" / "manifest.json"
    if not arms.exists() or not (DATA_DIR / "processed" / "capability").exists():
        pytest.skip("local prepared arms or capability items absent")
    mod = _rss()
    captured = {}

    class FakeAcc:
        def __init__(self, cfg):
            self.config = cfg

        def run(self, script, **kw):
            from evalaware.compute.spark import RemoteResult

            return RemoteResult(0, "a" * 64 + "\n", "")

    def fake_start(acc, **kw):
        captured[kw["name"]] = kw
        return 0

    mod.SparkAccess = FakeAcc
    mod.start_run = fake_start
    old = sys.argv
    with pytest.MonkeyPatch.context() as mp:  # the real spark_run module: undone afterwards
        mp.setattr(mod.sr, "resolve_commit", lambda requested=None: COMMIT)
        _run_both(mod, sys)
    sys.argv = old
    train, nll = captured["wild-stem-seed0"], captured["cap-nll-wild-stem-seed0-exp019"]
    return {
        "train": train["command"],
        "train_inputs": train["inputs"],
        "nll": nll["command"],
        "nll_inputs": nll["inputs"],
        "conv": json.loads(arms.read_text())["arms"]["wild_stem"]["sha256"],
    }


def _run_both(mod, sys):  # noqa: ANN001
    old = sys.argv
    try:
        sys.argv = ["x", "--spark", "dgx-spark-b", "launch", "--config", "arms-wildchat-stem",
                    "--arm", "wild_stem", "--seed", "0", "--released", "--code", COMMIT,
                    "--receipts", "/tmp/unused"]  # fmt: skip
        assert mod.main() == 0
        sys.argv = ["x", "--spark", "dgx-spark-b", "capability", "--what", "nll", "--run",
                    "wild-stem-seed0", "--tag", "exp019", "--config", "arms-wildchat-stem",
                    "--code", COMMIT, "--receipts", "/tmp/unused"]  # fmt: skip
        assert mod.main() == 0
    finally:
        sys.argv = old


def _train_dir(tmp_path, commands, *, name="wild-stem-seed0", steps=3, **change):
    d = tmp_path / name
    (d / "result" / "adapter").mkdir(parents=True)
    (d / "result" / "adapter" / "adapter_model.safetensors").write_bytes(
        change.pop("weights", b"adapter-weights")
    )
    (d / "exit_code").write_text(change.pop("exit_code", "0") + "\n")
    man = {"run": name, "image_id": IMAGE, "git_commit": COMMIT, "uv_lock_sha256": LOCK,
           "command": change.pop("command", commands["train"]),
           "inputs": dict(commands["train_inputs"])}  # fmt: skip
    rec = {
        "seed": 0,
        "packed_sha256": ACC["packed_sha256"],
        "choices": {"optimizer_steps": 3, "stop_after": None},
        "measurements": {
            "optimizer_steps_run": steps,
            "adapter_sha256": hashlib.sha256(b"adapter-weights").hexdigest(),
        },
        "provenance": {"arm": "wild_stem", "config": "arms-wildchat-stem",
                       "conversations_sha256": commands["conv"], "git_commit": COMMIT},
    }  # fmt: skip
    for key, value in change.items():
        target, *path = key.split("__")
        obj = {"man": man, "rec": rec}[target]
        for k in path[:-1]:
            obj = obj[k]
        obj[path[-1]] = value
    (d / "manifest.json").write_text(json.dumps(man))
    (d / "result" / "run.json").write_text(json.dumps(rec))
    rows = [{"step": k, "loss": 1.0, "grad_norm": 0.1} for k in range(1, steps + 1)]
    (d / "result" / "steps.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    return d


def _admit(d, commands, name="wild-stem-seed0"):
    return co.admit_training_run(
        d, run=name, arm="wild_stem", seed=0, config_id="arms-wildchat-stem",
        conversations_sha256=commands["conv"], eval_items_sha256=HELD, accounting=ACC,
        image_id=IMAGE, commit=COMMIT, uv_lock_sha256=LOCK, expected_command=commands["train"],
    )  # fmt: skip


def test_the_orchestration_launches_exactly_the_builders_commands(tmp_path, commands):
    from evalaware.sft import spark_run as sr

    held = json.loads(
        (DATA_DIR / "processed" / "capability" / CAP.id / "manifest.json").read_text()
    )
    items = (f"/cap/{CAP.id}/{held['file']}", held["sha256"])
    assert commands["train"] == sr.training_launch_command(
        SPARK, name="wild-stem-seed0", config_id="arms-wildchat-stem", arm="wild_stem", seed=0,
        conversations_path="/arms/wild_stem.jsonl", conversations_sha256=commands["conv"],
        commit=COMMIT, control_rows=8, eval_items=items,
    )  # fmt: skip
    assert commands["nll"] == sr.nll_capability_command(
        SPARK, name="cap-nll-wild-stem-seed0-exp019", image_id=IMAGE, commit=COMMIT,
        config_id="arms-wildchat-stem", train_run="wild-stem-seed0", items_path=items[0],
        items_sha256=items[1],
    )  # fmt: skip
    out = _admit(_train_dir(tmp_path, commands), commands)
    assert out["optimizer_steps"] == 3


def _edit(command: str, old: str, new: str) -> str:
    assert old in command
    return command.replace(old, new, 1)


@pytest.mark.parametrize(
    ("make", "msg"),
    [
        (lambda c: {"rec__provenance__arm": "wild_free"}, "run arm"),
        (lambda c: {"rec__seed": 1}, "run seed"),
        (lambda c: {"man__inputs__conversations_sha256": "0" * 64}, "manifest conversations"),
        (lambda c: {"man__git_commit": "d" * 40}, "manifest commit"),
        (lambda c: {"man__uv_lock_sha256": "0" * 64}, "uv.lock"),
        (lambda c: {"man__image_id": "sha256:" + "0" * 64}, "manifest image"),
        (lambda c: {"rec__choices__stop_after": 2}, "stop_after"),
        (lambda c: {"steps": 2, "rec__measurements__optimizer_steps_run": 2}, "steps run"),
        (lambda c: {"rec__packed_sha256": "q" * 64}, "packed rows"),
        (lambda c: {"weights": b"another adapter"}, "fetched adapter"),
        (lambda c: {"exit_code": "1"}, "exit code"),
        (lambda c: {"command": c["train"] + " --stop-after 20"}, "contracted"),
        (lambda c: {"command": c["train"] + " --lora-r 128"}, "contracted"),
        (
            lambda c: {"command": _edit(c["train"], "--arm wild_stem", "--arm wild_free")},
            "contracted",
        ),
        (lambda c: {"command": _edit(c["train"], f"/code/{COMMIT}", "/code/" + "d" * 40)}, "/code"),
        (
            lambda c: {
                "command": _edit(c["train"], "/arms/arms-wildchat-stem", "/arms/arms-wildchat")
            },
            "/arms",
        ),
        (lambda c: {"command": _edit(c["train"], IMAGE, "sha256:" + "0" * 64)}, "contracted"),
        (lambda c: {"command": _edit(c["train"], "--seed 0", "--seed 1")}, "contracted"),
        (
            lambda c: {"command": _edit(c["train"], "$HOME/evalaware/work", "$HOME/other/work")},
            "contracted",
        ),
        (lambda c: {"command": _edit(c["train"], "-w /code", "-w /tmp")}, "contracted"),
        (
            lambda c: {
                "command": _edit(c["train"], "-w /code", "-v $HOME/x:/code/scripts:ro -w /code")
            },
            "contracted",
        ),
        (
            lambda c: {"command": _edit(c["train"], "PYTHONPATH=/code/src", "PYTHONPATH=/x")},
            "contracted",
        ),
    ],
)
def test_wrong_or_incomplete_runs_are_refused(tmp_path, commands, make, msg):
    with pytest.raises(ValueError, match=msg):
        _admit(_train_dir(tmp_path, commands, **make(commands)), commands)


def test_a_non_finite_or_truncated_step_log_is_refused(tmp_path, commands):
    d = _train_dir(tmp_path, commands)
    rows = [{"step": 1, "loss": 1.0, "grad_norm": 0.1}, {"step": 2, "loss": float("nan"),
            "grad_norm": 0.1}, {"step": 3, "loss": 1.0, "grad_norm": 0.1}]  # fmt: skip
    (d / "result" / "steps.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    with pytest.raises(ValueError, match="non-finite"):
        _admit(d, commands)
    (d / "result" / "steps.jsonl").write_text(json.dumps(rows[0]) + "\n")
    with pytest.raises(ValueError, match="complete run"):
        _admit(d, commands)


def _nll_dir(tmp_path, commands, *, run="cap-nll-wild-stem-seed0-exp019", sums=(4.0, 6.0),
             tokens=(10, 10), items=("i1", "i2"), adapter="a" * 64, exit_code="0",
             command=None):  # fmt: skip
    d = tmp_path / run
    (d / "result").mkdir(parents=True)
    (d / "exit_code").write_text(exit_code)
    inputs = dict(commands["nll_inputs"]) | {"adapter_sha256": adapter}
    man = {"run": run, "image_id": IMAGE, "git_commit": COMMIT, "uv_lock_sha256": LOCK,
           "command": command or commands["nll"], "inputs": inputs}  # fmt: skip
    (d / "manifest.json").write_text(json.dumps(man))
    (d / "result" / "nll.json").write_text(
        json.dumps({"items": list(items), "sum": list(sums), "tokens": list(tokens)})
    )
    return d


def _nll(d, commands_nll, *, run="cap-nll-wild-stem-seed0-exp019", train_run="wild-stem-seed0",
         adapter="a" * 64):  # fmt: skip
    return co.admit_nll_run(
        d, run=run, train_run=train_run, adapter_sha256=adapter, conf=CAP, image_id=IMAGE,
        commit=COMMIT, uv_lock_sha256=LOCK, expected_ids=["i1", "i2"],
        expected_tokens=np.asarray([10.0, 10.0]), expected_command=commands_nll,
    )  # fmt: skip


def test_nll_admission_uses_the_capability_contract_and_binds_the_training_run(tmp_path, commands):
    assert _nll(_nll_dir(tmp_path / "ok", commands), commands["nll"]) == pytest.approx(0.5)
    cases = [
        (dict(sums=(4.0,)), "aligned|one summed"),  # the review's two-items-one-sum case
        (dict(sums=(4.0, float("nan"))), "finite"),
        (dict(items=("i2", "i1")), "in order"),
        (dict(tokens=(10, 11)), "token counts"),
        (dict(exit_code="1"), "exit 0"),
        (dict(adapter="b" * 64), "adapter"),
        (dict(command=commands["nll"].replace(f"/code/{COMMIT}", "/code/" + "d" * 40)), "commit"),
        (dict(command=commands["nll"].replace(" --adapter /adapter", "")), "adapter"),
        (dict(command=commands["nll"].replace(f"--sha256 {HELD}", "--sha256 " + "0" * 64)),
         "held-out"),
    ]  # fmt: skip
    for k, (kw, msg) in enumerate(cases):
        with pytest.raises(ValueError, match=msg):
            _nll(_nll_dir(tmp_path / f"c{k}", commands, **kw), commands["nll"])
    # an adapter mounted from another training run is refused even with the right digest
    other = commands["nll"].replace("runs/wild-stem-seed0/", "runs/wild-free-seed0/")
    with pytest.raises(ValueError, match="contracted"):
        _nll(_nll_dir(tmp_path / "other", commands, command=other), commands["nll"])
    for k, bad in enumerate(
        [
            commands["nll"].replace(IMAGE, "sha256:" + "0" * 64),  # another image in the command
            commands["nll"].replace(" --template-file /arms/a1-template.jinja", ""),
            commands["nll"].replace("-w /code", "-w /tmp"),
            commands["nll"].replace("PYTHONPATH=/code/src", "PYTHONPATH=/tmp/src"),
        ]
    ):
        with pytest.raises(ValueError, match="contracted"):
            _nll(_nll_dir(tmp_path / f"d{k}", commands, command=bad), commands["nll"])


# ------------------------------------------------------------------------------ coordination


def _done(job, run, start, end, ok=True, overhead=0.0):
    job.attempts.append(co.Attempt(run=run, launched=start, ended=end, exit_code=0 if ok else 1,
                                   admitted=ok, overhead_hours=overhead))  # fmt: skip


D = {"train": 8, "nll": 0.2}


def test_next_action_follows_the_fixed_order_and_waits_for_running_jobs():
    led = co.new_ledger(0.5)
    kind, (job, run) = co.next_action(led, "2026-10-10T01:00:00Z", ceiling_hours=60, defaults=D)
    assert kind == "launch" and job.key == "train:wild_free:0" and run == "wild-free-seed0"
    job.attempts.append(co.Attempt(run=run, launched="2026-10-10T01:00:00Z"))
    kind, (job2, att) = co.next_action(led, "2026-10-10T02:00:00Z", ceiling_hours=60, defaults=D)
    assert kind == "poll" and job2 is job
    att.ended, att.exit_code, att.admitted, att.overhead_hours = (
        "2026-10-10T09:00:00Z",
        0,
        True,
        0.1,
    )
    kind, (job3, run3) = co.next_action(led, "2026-10-10T09:01:00Z", ceiling_hours=60, defaults=D)
    assert job3.key == "train:wild_stem:0" and run3 == "wild-stem-seed0"
    assert co.used_hours(led, "2026-10-10T09:01:00Z") == pytest.approx(8.6)  # env + run + fetch
    assert co.estimate_hours(led, "train", D) == pytest.approx(8.1)


def test_one_retry_then_stop_and_nll_needs_its_admitted_training_run():
    led = co.new_ledger(0.0)
    first = led.jobs[0]
    _done(first, "wild-free-seed0", "2026-10-10T00:00:00Z", "2026-10-10T01:00:00Z", ok=False)
    kind, (job, run) = co.next_action(led, "2026-10-10T01:00:00Z", ceiling_hours=60, defaults=D)
    assert kind == "launch" and run == "wild-free-seed0-retry1"
    _done(first, run, "2026-10-10T01:00:00Z", "2026-10-10T02:00:00Z", ok=False)
    kind, reason = co.next_action(led, "2026-10-10T02:00:00Z", ceiling_hours=60, defaults=D)
    assert kind == "stopped" and "failed 2 times" in reason
    led = co.new_ledger(0.0)
    for job in led.jobs[:6]:
        _done(job, co.run_name_for(job), "2026-10-10T00:00:00Z", "2026-10-10T01:00:00Z")
    led.jobs[0].attempts.insert(0, co.Attempt("wild-free-seed0", "2026-10-09T23:00:00Z",
                                              "2026-10-09T23:10:00Z", 1, False))  # fmt: skip
    led.jobs[0].attempts[-1].run = "wild-free-seed0-retry1"
    kind, (job, run) = co.next_action(led, "2026-10-10T07:00:00Z", ceiling_hours=60, defaults=D)
    assert job.key == "nll:wild_free:0" and run == "cap-nll-wild-free-seed0-retry1-exp019"
    led.jobs[0].attempts[-1].admitted = False
    kind, what = co.next_action(led, "2026-10-10T07:00:00Z", ceiling_hours=60, defaults=D)
    assert kind == "stopped" and "failed 2 times" in what


def test_the_time_ceiling_counts_overheads_and_the_cleanup_reserve():
    led = co.new_ledger(1.0)
    for job in led.jobs[:5]:
        _done(
            job, co.run_name_for(job), "2026-10-10T00:00:00Z", "2026-10-10T09:00:00Z", overhead=0.4
        )
    # used 1 + 5 x 9.4 = 48; the next training's estimate 9.4; with the 0.5 h reserve 57.9 h
    kind, _ = co.next_action(led, "2026-10-12T00:00:00Z", ceiling_hours=60, defaults=D)
    assert kind == "launch"
    kind, reason = co.next_action(led, "2026-10-12T00:00:00Z", ceiling_hours=57.5, defaults=D)
    assert kind == "stopped" and "Spark time" in reason
    led.stopped = "x"
    assert co.next_action(led, "2026-10-12T00:00:00Z", ceiling_hours=60, defaults=D) == (
        "stopped",
        "x",
    )


def test_ledger_rejects_non_finite_or_negative_hours_and_roundtrips():
    for bad in (float("nan"), float("inf"), -0.1):
        with pytest.raises(ValueError):
            co.new_ledger(bad)
    led = co.new_ledger(0.0)
    _done(
        led.jobs[0], "wild-free-seed0", "2026-10-10T00:00:00Z", "2026-10-10T01:00:00Z", overhead=0.1
    )
    again = co.Ledger.from_json(led.to_json())
    assert again.jobs[0].done and co.admitted_run(again, "train", "wild_free", 0) == (
        "wild-free-seed0"
    )
    raw = json.loads(led.to_json())
    raw["jobs"][0]["attempts"][0]["overhead_hours"] = float("nan")
    with pytest.raises(ValueError):
        co.Ledger.from_json(json.dumps(raw))
    raw["jobs"][0]["attempts"][0].update(overhead_hours=0.0, admitted=0.1)
    with pytest.raises(ValueError, match="admitted"):
        co.Ledger.from_json(json.dumps(raw))
    raw["jobs"][0]["attempts"][0].update(admitted=True, ended="2026-10-09T00:00:00Z")
    with pytest.raises(ValueError, match="before"):
        co.Ledger.from_json(json.dumps(raw))


def _reading(**kw):
    base = {"present": 1, "exit": None, "up": 1, "now": 10_000, "samples": 100,
            "last_sample": 9_990, "min_mem": 30 * 2**30, "oom_now": 3, "oom_start": 3,
            "oom_end": None, "finalising": None, "wrapper": 1}  # fmt: skip
    return base | kw


@pytest.mark.parametrize(
    ("kw", "expected"),
    [
        ({}, "wait"),
        ({"exit": 0, "up": 0, "oom_end": 3}, "fetch"),
        ({"exit": 1, "up": 0, "oom_end": 3}, "fetch"),  # an ordinary failure, retry-eligible
        ({"exit": 137, "up": 0, "oom_end": 3, "min_mem": 2**30}, "incident"),  # ended + low memory
        ({"exit": 0, "up": 0, "oom_end": 4}, "incident"),  # OOM kill during an ended run
        ({"exit": 0, "up": 0, "oom_end": None}, "unknown"),
        ({"exit": 0, "up": None, "oom_end": 3}, "unknown"),
        ({"min_mem": 7 * 2**30}, "incident"),
        ({"oom_now": 4}, "incident"),
        ({"present": 0, "wrapper": 0}, "lost"),
        ({"up": 0, "wrapper": 0}, "lost"),  # the wrapper ended without an exit code
        ({"up": 0}, "wait"),  # wrapper alive: container starting or finalising (re-read once)
        ({"wrapper": None}, "unknown"),
        ({"up": 0, "wrapper": 0, "exit": 0, "oom_end": 3}, "fetch"),  # published meanwhile
        ({"up": None}, "unknown"),  # Docker could not be inspected: never read as absent
        ({"samples": 0, "last_sample": None, "min_mem": None}, "lost"),
        ({"last_sample": 9_000}, "lost"),  # stale monitor
        ({"oom_start": None}, "unknown"),
        ({"up": 0, "finalising": 30}, "wait"),  # exited, end snapshot being written
        ({"up": 0, "finalising": 700}, "unknown"),  # finalisation stalled: closed, not lost
        ({"up": 0, "finalising": 30, "oom_now": 5}, "incident"),
    ],
)
def test_poll_decision_fails_closed(kw, expected):
    assert co.poll_decision(_reading(**kw), launched_epoch=1_000)[0] == expected


def test_poll_decision_grants_a_startup_grace_but_not_to_incidents():
    early = _reading(now=1_500, present=0, up=0, samples=0, last_sample=None, min_mem=None,
                     oom_start=None)  # fmt: skip
    assert co.poll_decision(early, launched_epoch=1_000)[0] == "wait"
    assert co.poll_decision(_reading(now=1_500, oom_now=5), launched_epoch=1_000)[0] == "incident"


def test_s3_wait_and_memory_incident():
    led = co.new_ledger(0.0)
    assert co.s3_wait(led, False, "2026-10-10T00:00:00Z") is None
    assert co.s3_wait(led, False, "2026-10-10T23:00:00Z") is None
    assert "24 h" in co.s3_wait(led, False, "2026-10-11T00:30:00Z")
    assert co.s3_wait(led, True, "2026-10-11T00:31:00Z") is None and led.s3_wait_since is None
    assert co.memory_incident(7 * 2**30) and not co.memory_incident(9 * 2**30)
    assert not co.memory_incident(None)


def test_poll_and_stop_scripts_parse_and_fail_closed(tmp_path):
    import subprocess

    from evalaware.sft import spark_run as sr

    text = (
        "present 1\nwrapper 1\nexit none\nfinalising none\nup 1\nnow 100\nsamples 2\n"
        "last_sample 90\nmin_mem 5\n"
    )
    r = sr.parse_poll(text + "oom_now 3\noom_start 3\noom_end \n")
    assert r["exit"] is None and r["min_mem"] == 5 and r["oom_start"] == 3 and r["oom_end"] is None
    for bad in (
        "present 1\n",
        text.replace("now 100", "now x") + "oom_now 3\noom_start\noom_end\n",
    ):
        with pytest.raises(ValueError):
            sr.parse_poll(bad)
    with pytest.raises(ValueError):
        sr.stop_script("evalaware-train-x; rm -rf /")
    # without a working Docker, polling reports `up none` and stopping fails (never `absent`)
    fake = tmp_path / "bin"
    fake.mkdir()
    (fake / "docker").write_text("#!/bin/sh\nexit 1\n")
    (fake / "docker").chmod(0o755)
    run = tmp_path / "home" / "evalaware" / "work" / "sft-train" / "runs" / "wild-stem-seed0"
    run.mkdir(parents=True)
    (run / "start.txt").write_text("time t\noom_kill 3\n")
    env = {"HOME": str(tmp_path / "home"), "PATH": f"{fake}:/usr/bin:/bin"}
    poll = sr.poll_script("evalaware/work/sft-train/runs/wild-stem-seed0",
                          "evalaware-train-wild-stem-seed0")  # fmt: skip
    out = subprocess.run(["bash", "-c", poll], env=env, capture_output=True, text=True).stdout
    assert "up none" in out and "oom_start 3" in out
    stop = sr.stop_script("evalaware-train-wild-stem-seed0")
    res = subprocess.run(["bash", "-c", stop], env=env, capture_output=True, text=True)
    assert res.returncode == 1 and "inspection failed" in res.stdout
    # a finalising run (exit status recorded, end snapshot pending) is reported as such
    (fake / "stat").write_text("#!/bin/sh\necho $(( $(date -u +%s) - 5 ))\n")
    (fake / "stat").chmod(0o755)
    (fake / "docker").write_text("#!/bin/sh\nexit 0\n")  # inspection works, no container
    (run / "exit_code.tmp").write_text("0\n")
    out = subprocess.run(["bash", "-c", poll], env=env, capture_output=True, text=True).stdout
    r = sr.parse_poll(out)
    assert r["exit"] is None and 0 <= r["finalising"] <= 60 and r["up"] == 0
    assert co.poll_decision(r, launched_epoch=0)[0] == "wait"
    # a stop whose verification still sees the container fails too
    (fake / "docker").write_text('#!/bin/sh\n[ "$1" = ps ] && echo abc123\nexit 0\n')
    res = subprocess.run(["bash", "-c", stop], env=env, capture_output=True, text=True)
    assert res.returncode == 1 and "still running" in res.stdout


def test_a_short_failure_never_lowers_the_retry_estimate():
    led = co.new_ledger(51.5)
    _done(led.jobs[0], "wild-free-seed0", "2026-10-10T00:00:00Z", "2026-10-10T00:05:00Z", ok=False)
    assert co.estimate_hours(led, "train", D) == 8
    kind, reason = co.next_action(led, "2026-10-10T00:06:00Z", ceiling_hours=60, defaults=D)
    assert kind == "stopped" and "Spark time" in reason  # 51.58 + 8 + 0.5 > 60


def _coordinator(tmp_path, monkeypatch):
    spec = importlib.util.spec_from_file_location(
        "coord", REPO_ROOT / "scripts" / "coordinate_exp019.py"
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    monkeypatch.setattr(mod, "LEDGER", tmp_path / "ledger.json")
    monkeypatch.setattr(co, "exp019_dir", lambda kind, run: tmp_path / kind / run)
    return mod


class _FakeAcc:
    def __init__(self, cfg, poll_text, stop_rc=0):
        self.config, self.poll_text, self.stop_rc, self.scripts = cfg, poll_text, stop_rc, []
        self.reads = []

    def read(self, script, keep=None, **kw):  # SparkAccess.read (re-read tested in spark.py)
        self.reads.append(script)
        return self.run(script, **kw)

    def run(self, script, **kw):
        from evalaware.compute.spark import RemoteResult

        self.scripts.append(script)
        if "docker stop" in script:
            return RemoteResult(self.stop_rc, "stopped\n" if self.stop_rc == 0 else "x\n", "")
        return RemoteResult(0, self.poll_text, "")


ENDED_OOM = (
    "present 1\nwrapper 0\nexit 137\nfinalising none\nup 0\nnow 99999999\nsamples 5\n"
    "last_sample 99999990\nmin_mem 32000000000\noom_now 5\noom_start 3\noom_end 4\n"
)


def test_an_interrupted_incident_step_never_leaves_a_retry_eligible_ledger(tmp_path, monkeypatch):
    mod = _coordinator(tmp_path, monkeypatch)
    led = co.new_ledger(0.0)
    job = led.jobs[0]
    job.attempts.append(co.Attempt(run="wild-free-seed0", launched="2026-10-10T00:00:00Z"))
    mod.save(led)
    running_oom = ENDED_OOM.replace("exit 137", "exit none").replace("up 0", "up 1")

    class Dies(_FakeAcc):
        def run(self, script, **kw):
            if "docker stop" in script:
                raise KeyboardInterrupt  # the step dies after the save, before the stop
            return super().run(script, **kw)

    with pytest.raises(KeyboardInterrupt):
        mod.poll(Dies(SPARK, running_oom), led, job, job.attempts[-1], COMMIT)
    again = co.Ledger.from_json(mod.LEDGER.read_text())
    assert again.stopped and "incident" in again.stopped
    assert again.pending_stop == "wild-free-seed0" and again.jobs[0].attempts[-1].ended is None
    kind, _ = co.next_action(again, "2026-10-10T09:00:00Z", ceiling_hours=60, defaults=D)
    assert kind == "stopped"  # no retry or launch
    # the restarted step completes the pending stop first, then stays stopped
    monkeypatch.setattr(mod, "fetch", lambda *a, **k: True)
    acc = _FakeAcc(SPARK, running_oom)
    assert mod.reconcile(acc, again) == 3
    assert any("docker stop" in x for x in acc.scripts)
    final = co.Ledger.from_json(mod.LEDGER.read_text())
    assert final.pending_stop is None and final.stopped and final.jobs[0].failures == 1
    # an interruption during the later fetch also stays stopped
    led2 = co.new_ledger(0.0)
    job2 = led2.jobs[0]
    job2.attempts.append(co.Attempt(run="wild-free-seed0", launched="2026-10-10T00:00:00Z"))
    mod.save(led2)

    def interrupted(*a, **k):
        raise KeyboardInterrupt

    monkeypatch.setattr(mod, "fetch", interrupted)
    with pytest.raises(KeyboardInterrupt):
        mod.poll(_FakeAcc(SPARK, ENDED_OOM), led2, job2, job2.attempts[-1], COMMIT)
    again2 = co.Ledger.from_json(mod.LEDGER.read_text())
    assert again2.stopped and again2.pending_stop == "wild-free-seed0"


def test_an_unverified_stop_keeps_the_attempt_open_and_stops(tmp_path, monkeypatch):
    mod = _coordinator(tmp_path, monkeypatch)
    led = co.new_ledger(0.0)
    job = led.jobs[0]
    job.attempts.append(co.Attempt(run="wild-free-seed0", launched="2026-10-10T00:00:00Z"))
    mod.save(led)
    lost = (
        "present 0\nwrapper 0\nexit none\nfinalising none\nup 0\nnow 1791600000\nsamples 0\n"
        "last_sample none\nmin_mem none\noom_now 3\noom_start\noom_end\n"
    )
    assert mod.poll(_FakeAcc(SPARK, lost, stop_rc=1), led, job, job.attempts[-1], COMMIT) == 3
    again = co.Ledger.from_json(mod.LEDGER.read_text())
    assert again.stopped and again.jobs[0].attempts[-1].ended is None
    assert again.jobs[0].failures == 0 and again.pending_stop == "wild-free-seed0"


def test_a_non_finite_status_is_persisted_as_unreadable(tmp_path, monkeypatch):
    mod = _coordinator(tmp_path, monkeypatch)
    led = co.new_ledger(0.0)
    job = led.jobs[0]
    job.attempts.append(co.Attempt(run="wild-free-seed0", launched="2026-10-10T00:00:00Z"))
    mod.save(led)
    bad = ENDED_OOM.replace("min_mem 32000000000", "min_mem inf")
    assert mod.poll(_FakeAcc(SPARK, bad), led, job, job.attempts[-1], COMMIT) == 3
    again = co.Ledger.from_json(mod.LEDGER.read_text())
    assert "unreadable" in again.stopped and again.jobs[0].attempts[-1].ended is None


def _poll_env(tmp_path, *, pgrep: str, stat: str, docker: str = "exit 0"):
    """A run directory and fake `pgrep`/`stat`/`docker` for running the generated poll script."""
    fake = tmp_path / "bin"
    fake.mkdir(parents=True, exist_ok=True)
    for name, body in (("pgrep", pgrep), ("stat", stat), ("docker", docker)):
        (fake / name).write_text(f"#!/bin/sh\n{body}\n")
        (fake / name).chmod(0o755)
    run = tmp_path / "home" / "evalaware" / "work" / "sft-train" / "runs" / "wild-free-seed0"
    run.mkdir(parents=True, exist_ok=True)
    (run / "start.txt").write_text("time t\noom_kill 3\n")
    env = {"HOME": str(tmp_path / "home"), "PATH": f"{fake}:/usr/bin:/bin"}
    return run, env


def _poll_now(env):
    import subprocess

    from evalaware.sft import spark_run as sr

    script = sr.poll_script(
        "evalaware/work/sft-train/runs/wild-free-seed0", "evalaware-train-wild-free-seed0"
    )
    out = subprocess.run(["bash", "-c", script], env=env, capture_output=True, text=True).stdout
    return sr.parse_poll(out)


def test_completion_handoff_interleavings_never_read_as_lost(tmp_path):
    # the temporary file vanishes between its test and `stat` (renamed): published exit read next
    run, env = _poll_env(tmp_path / "a", pgrep="exit 1", stat="exit 1")
    (run / "exit_code.tmp").write_text("0\n")  # present for the test, `stat` fails as if renamed
    (run / "exit_code").write_text("0\n")
    (run / "end.txt").write_text("time t\noom_kill 3\n")
    r = _poll_now(env)
    assert r["exit"] == 0 and co.poll_decision(r, launched_epoch=0)[0] == "fetch"
    # published before the poll: wrapper gone, no temporary file, exit code present
    run, env = _poll_env(tmp_path / "b", pgrep="exit 1", stat="exit 1")
    (run / "exit_code").write_text("7\n")
    (run / "end.txt").write_text("time t\noom_kill 3\n")
    r = _poll_now(env)
    assert r["exit"] == 7 and r["wrapper"] == 0
    assert co.poll_decision(r, launched_epoch=0)[0] == "fetch"  # a failure, never `lost`
    # wrapper alive, container gone, nothing published yet: wait (and the coordinator re-reads)
    run, env = _poll_env(tmp_path / "c", pgrep="echo 4242", stat="exit 1")
    r = _poll_now(env)
    assert r["wrapper"] == 1 and r["up"] == 0 and r["exit"] is None and r["finalising"] is None
    assert co.poll_decision(r, launched_epoch=0)[0] == "wait"
    # the wrapper ended without publishing an exit code: lost
    run, env = _poll_env(tmp_path / "d", pgrep="exit 1", stat="exit 1")
    r = _poll_now(env)
    assert co.poll_decision(r, launched_epoch=0) == (
        "lost",
        "the run wrapper ended without an exit code",
    )
    # an unreadable process table is not read as a dead wrapper
    run, env = _poll_env(tmp_path / "e", pgrep="exit 3", stat="exit 1")
    r = _poll_now(env)
    assert r["wrapper"] is None and co.poll_decision(r, launched_epoch=0)[0] == "unknown"


class _SeqAcc(_FakeAcc):
    def __init__(self, cfg, texts):
        super().__init__(cfg, texts[0])
        self.texts = list(texts)

    def run(self, script, **kw):
        from evalaware.compute.spark import RemoteResult

        if "docker stop" in script:
            return RemoteResult(0, "stopped\n", "")
        self.scripts.append(script)
        return RemoteResult(0, self.texts.pop(0), "")


def test_a_lasting_no_container_state_is_reread_once_then_closed(tmp_path, monkeypatch):
    mod = _coordinator(tmp_path, monkeypatch)
    monkeypatch.setattr(mod, "REPOLL_S", 0)
    gap = (
        "present 1\nwrapper 1\nexit none\nfinalising none\nup 0\nnow 1791600000\nsamples 5\n"
        "last_sample 1791599990\nmin_mem 32000000000\noom_now 3\noom_start 3\noom_end\n"
    )
    led = co.new_ledger(0.0)
    job = led.jobs[0]
    job.attempts.append(co.Attempt(run="wild-free-seed0", launched="2026-10-01T00:00:00Z"))
    mod.save(led)
    finalising = gap.replace("finalising none", "finalising 2")
    assert mod.poll(_SeqAcc(SPARK, [gap, finalising]), led, job, job.attempts[-1], COMMIT) == 0
    assert co.Ledger.from_json(mod.LEDGER.read_text()).stopped is None  # resolved on the re-read
    assert mod.poll(_SeqAcc(SPARK, [gap, gap]), led, job, job.attempts[-1], COMMIT) == 3
    again = co.Ledger.from_json(mod.LEDGER.read_text())
    assert again.stopped and again.jobs[0].attempts[-1].ended is None  # closed, no retry


def test_status_polls_are_read_only_queries(tmp_path, monkeypatch):
    """Batch log B-2026-10-14, 2026-10-23 09:55Z: the coordinator's status polls (and their
    re-read) go through `SparkAccess.read`, which re-reads a reply corrupted by redaction."""
    mod = _coordinator(tmp_path, monkeypatch)
    monkeypatch.setattr(mod, "REPOLL_S", 0)
    running = (
        "present 1\nwrapper 1\nexit none\nfinalising none\nup 1\nnow 1791600000\nsamples 5\n"
        "last_sample 1791599990\nmin_mem 32000000000\noom_now 3\noom_start 3\noom_end\n"
    )
    led = co.new_ledger(0.0)
    job = led.jobs[0]
    job.attempts.append(co.Attempt(run="wild-free-seed0", launched="2026-10-01T00:00:00Z"))
    mod.save(led)
    acc = _SeqAcc(SPARK, [running])
    assert mod.poll(acc, led, job, job.attempts[-1], COMMIT) == 0
    assert len(acc.reads) == 1 and acc.reads == acc.scripts
    gap = running.replace("up 1", "up 0")
    acc = _SeqAcc(SPARK, [gap, running])
    assert mod.poll(acc, led, job, job.attempts[-1], COMMIT) == 0
    assert len(acc.reads) == 2 and acc.reads == acc.scripts  # the re-read too


_RUNNING = (
    "present 1\nwrapper 1\nexit none\nfinalising none\nup 1\nnow {now}\nsamples 5\n"
    "last_sample {last}\nmin_mem 32000000000\noom_now 3\noom_start 3\noom_end\n"
)
_HIT = _RUNNING.format(now=1792742427, last=1792742420)  # both numbers contain the term 4242
_CLEAN = _RUNNING.format(now=1792750000, last=1792749990)


def _real_acc(monkeypatch, replies, pauses):
    """The real SparkAccess on a fake subprocess answering poll scripts from `replies`, with a
    short all-digit `.env` term (4242) that redaction replaces inside unrelated numbers."""
    import subprocess as sp

    from evalaware.compute import spark

    env = {
        SPARK.access["ssh_command_env"]: "ssh spark-b",
        SPARK.access["work_root_env"]: "/home/zed/wk1", "SOME_PORT": "4242",
    }  # fmt: skip

    def fake(argv, input, **kw):  # noqa: A002, ANN001
        if input.startswith("u=$(id -un)"):
            return sp.CompletedProcess(argv, 0, "user=zed\nhome=/home/zed\nhost=box\nfqdn=\n", "")
        assert 'echo "present 1"' in input  # only poll scripts are expected
        return sp.CompletedProcess(argv, 0, replies.pop(0), "")

    monkeypatch.setattr(spark.subprocess, "run", fake)
    monkeypatch.setattr(spark.time, "sleep", pauses.append)
    return spark.SparkAccess(SPARK, env=env)


@pytest.mark.parametrize(
    "failure",
    [("wrapper 1", "wrapper none"), ("up 1", "up none"), ("oom_now 3", "oom_now "),
     ("oom_start 3", "oom_start ")],
)  # fmt: skip
@pytest.mark.parametrize("site", ["poll", "re-poll"])
def test_a_redacted_poll_that_shows_a_failed_query_is_kept_not_replaced(
    tmp_path, monkeypatch, failure, site
):
    """Targeted re-review of 2026-10-23, finding 1, with the real SparkAccess: a poll reply shows
    a failed query (wrapper, container or OOM state unreadable) and a redaction collision in its
    time; a clean healthy reply would follow. At both poll sites the reply is kept (no pause, the
    clean reply unconsumed) and the coordinator stops, as without the collision."""
    mod = _coordinator(tmp_path, monkeypatch)
    monkeypatch.setattr(mod, "REPOLL_S", 0)
    shown = _HIT.replace(*failure)
    first = [] if site == "poll" else [_CLEAN.replace("up 1", "up 0")]  # wrapper, no container
    replies, pauses = [*first, shown, _CLEAN], []
    acc = _real_acc(monkeypatch, replies, pauses)
    led = co.new_ledger(0.0)
    job = led.jobs[0]
    job.attempts.append(co.Attempt(run="wild-free-seed0", launched="2026-10-01T00:00:00Z"))
    mod.save(led)
    assert mod.poll(acc, led, job, job.attempts[-1], COMMIT) == 3
    # no re-read pause (the re-poll site's own REPOLL_S pause, 0 here, is the coordinator's)
    assert replies == [_CLEAN] and pauses == ([] if site == "poll" else [0])
    assert co.Ledger.from_json(mod.LEDGER.read_text()).stopped


def test_a_redacted_poll_without_failure_evidence_is_read_again(tmp_path, monkeypatch):
    """The stop of 2026-10-23 09:43Z: a healthy poll whose time collided with the term is read
    again after 15 s; the clean reading is used and the coordinator keeps waiting."""
    mod = _coordinator(tmp_path, monkeypatch)
    replies, pauses = [_HIT, _CLEAN], []
    acc = _real_acc(monkeypatch, replies, pauses)
    led = co.new_ledger(0.0)
    job = led.jobs[0]
    job.attempts.append(co.Attempt(run="wild-free-seed0", launched="2026-10-01T00:00:00Z"))
    mod.save(led)
    assert mod.poll(acc, led, job, job.attempts[-1], COMMIT) == 0
    assert replies == [] and pauses == [15.0]
    assert co.Ledger.from_json(mod.LEDGER.read_text()).stopped is None


def test_poll_replaceable_is_a_whitelist_of_healthy_running_replies():
    """Third targeted review of 2026-10-23: only a reply whose intact lines show a healthy
    running run may be replaced; any other intact evidence keeps it (fails closed as before)."""
    from evalaware.compute.spark import REDACTED

    ok = co.poll_replaceable
    assert ok(_HIT) and ok(_CLEAN)  # the incident's reply: only numbers corrupted
    kept = [
        _HIT.replace("finalising none", "finalising 700"),  # stalled finalisation
        _HIT.replace("finalising none", "finalising 5"),  # finalising: not a running run
        _HIT.replace("exit none", "exit 0"), _HIT.replace("exit none", f"exit {REDACTED}"),
        _HIT.replace("up 1", "up 0"), _HIT.replace("up 1", "up none"),
        _HIT.replace("wrapper 1", "wrapper 0"), _HIT.replace("wrapper 1", "wrapper none"),
        _HIT.replace("present 1", "present 0"), _HIT.replace("samples 5", "samples 0"),
        _HIT.replace("min_mem 32000000000", "min_mem 4000000000"),  # a memory incident
        _HIT.replace("oom_now 3", "oom_now 4"), _HIT.replace("oom_now 3", "oom_now "),
        _HIT.replace("oom_start 3", "oom_start "), _HIT.replace("oom_now 3", "oom_now x"),
        _CLEAN.replace("now 1792750000", "now 1792760000"),  # intact stale monitoring
        _HIT + "extra 1\n", _HIT.replace("samples 5\n", ""), _HIT + "up 1\n",
        _HIT.replace("up 1", f"{REDACTED} 1"),
    ]  # fmt: skip
    assert [ok(r) for r in kept] == [False] * len(kept)


_STALLED = (
    _HIT.replace("wrapper 1", "wrapper 0")
    .replace("up 1", "up 0")
    .replace("finalising none", "finalising 700")
)  # exited 700 s ago, end snapshot not yet published: `unknown` (finalisation stalled)
_DONE = (
    _CLEAN.replace("wrapper 1", "wrapper 0")
    .replace("up 1", "up 0")
    .replace("exit none", "exit 0")
    .replace("oom_end", "oom_end 3")
)  # completed meanwhile


@pytest.mark.parametrize("site", ["poll", "re-poll"])
def test_a_redacted_stalled_finalisation_is_kept_not_replaced_by_completion(
    tmp_path, monkeypatch, site
):
    """Third targeted review of 2026-10-23, finding 1, with the real SparkAccess: a poll shows a
    stalled finalisation (and a collision in its time); the run completes during the pause. The
    reply is kept at both poll sites and the coordinator stops; the completed reply is unread."""
    mod = _coordinator(tmp_path, monkeypatch)
    monkeypatch.setattr(mod, "REPOLL_S", 0)
    first = [] if site == "poll" else [_CLEAN.replace("up 1", "up 0")]
    replies, pauses = [*first, _STALLED, _DONE], []
    acc = _real_acc(monkeypatch, replies, pauses)
    led = co.new_ledger(0.0)
    job = led.jobs[0]
    job.attempts.append(co.Attempt(run="wild-free-seed0", launched="2026-10-01T00:00:00Z"))
    mod.save(led)
    assert mod.poll(acc, led, job, job.attempts[-1], COMMIT) == 3
    assert replies == [_DONE] and pauses == ([] if site == "poll" else [0])
    assert co.Ledger.from_json(mod.LEDGER.read_text()).stopped


def test_resume_clears_only_an_inspected_stop_and_records_the_note(tmp_path, monkeypatch):
    """Batch log B-2026-10-14, 2026-10-23 09:55Z: `resume --note` records the owner's decision
    and clears the stop; it refuses without a stop, with a pending container stop, and for an
    agent-flush stop or an unverified flush (`resolve-flush`), changing nothing."""
    mod = _coordinator(tmp_path, monkeypatch)
    led = co.new_ledger(0.0)
    with pytest.raises(SystemExit):
        mod.resume(led, " ")
    assert mod.resume(led, "x") == 1 and led.resumes == []  # nothing is stopped
    reason = "status of wild-free-seed0 unreadable; inspect before resuming"
    for field, value, stopped in (
        ("pending_stop", "wild-free-seed0", reason),
        ("flush_pending", "2026-10-23T06:55:18Z", reason),
        (None, None, "agent flush before x: exit 3; another user's state changed"),
    ):
        led = co.new_ledger(0.0)
        led.stopped = stopped
        if field:
            setattr(led, field, value)
        mod.save(led)
        before = mod.LEDGER.read_text()
        assert mod.resume(led, "x") == 1 and led.stopped == stopped and led.resumes == []
        assert mod.LEDGER.read_text() == before
    led = co.new_ledger(0.0)
    led.stopped = reason
    assert mod.resume(led, "owner: false alarm, run healthy") == 0
    saved = co.Ledger.from_json(mod.LEDGER.read_text())
    assert saved.stopped is None and len(saved.resumes) == 1
    assert saved.resumes[0]["stopped"] == reason and saved.resumes[0]["note"].startswith("owner")
    old = json.loads(saved.to_json())
    del old["resumes"]  # a ledger written before the field reads with none
    assert co.Ledger.from_json(json.dumps(old)).resumes == []


class _DownAcc(_FakeAcc):
    """Every remote call fails as if the network were down."""

    def run(self, script, **kw):
        from evalaware.compute.spark import SparkUnreachableError

        self.scripts.append(script)
        raise SparkUnreachableError("ssh could not reach the Spark (exit 255)")

    def probe(self):
        from evalaware.compute.spark import SparkUnreachableError

        raise SparkUnreachableError("ssh could not reach the Spark (exit 255)")


def _open(mod, launched="2026-10-10T00:00:00Z"):
    led = co.new_ledger(0.0)
    job = led.jobs[0]
    job.attempts.append(co.Attempt(run="wild-free-seed0", launched=launched))
    mod.save(led)
    return led, job


def test_an_unreachable_spark_never_changes_the_ledger(tmp_path, monkeypatch):
    mod = _coordinator(tmp_path, monkeypatch)
    led, job = _open(mod)
    before = mod.LEDGER.read_text()
    assert mod.poll(_DownAcc(SPARK, ""), led, job, job.attempts[-1], COMMIT) == 0
    assert mod.LEDGER.read_text() == before  # no stop, attempt still open
    # an ended run whose fetch fails because the Spark went away: nothing recorded yet
    monkeypatch.setattr(mod, "fetch", lambda *a, **k: 75)  # the child reports a transport failure
    ended = ENDED_OOM.replace("oom_end 4", "oom_end 3").replace("exit 137", "exit 0")
    assert mod.poll(_FakeAcc(SPARK, ended), led, job, job.attempts[-1], COMMIT) == 0
    again = co.Ledger.from_json(mod.LEDGER.read_text())
    assert again.stopped is None and again.jobs[0].attempts[-1].ended is None
    assert again.jobs[0].attempts[-1].exit_code is None
    # a fetch that fails for another reason (the Spark reachable) keeps its closed handling
    monkeypatch.setattr(mod, "fetch", lambda *a, **k: 1)
    assert mod.poll(_FakeAcc(SPARK, ended), again, again.jobs[0], again.jobs[0].attempts[-1],
                    COMMIT) == 3  # fmt: skip
    closed = co.Ledger.from_json(mod.LEDGER.read_text())
    assert closed.stopped and closed.jobs[0].attempts[-1].exit_code == 0


def test_an_unreachable_spark_keeps_a_pending_stop_and_retries_it(tmp_path, monkeypatch):
    mod = _coordinator(tmp_path, monkeypatch)
    led, job = _open(mod)
    running_oom = ENDED_OOM.replace("exit 137", "exit none").replace("up 0", "up 1")

    class StopDown(_FakeAcc):
        def run(self, script, **kw):
            from evalaware.compute.spark import RemoteResult

            if "docker stop" in script:
                return RemoteResult(255, "", "")
            return super().run(script, **kw)

    assert mod.poll(StopDown(SPARK, running_oom), led, job, job.attempts[-1], COMMIT) == 0
    again = co.Ledger.from_json(mod.LEDGER.read_text())
    assert again.pending_stop == "wild-free-seed0" and again.stopped  # incident kept, no retry
    assert again.jobs[0].attempts[-1].ended is None
    assert mod.reconcile(_DownAcc(SPARK, ""), again) == 0  # still down: kept
    assert co.Ledger.from_json(mod.LEDGER.read_text()).pending_stop == "wild-free-seed0"
    monkeypatch.setattr(mod, "fetch", lambda *a, **k: 75)  # back, but the record fetch drops
    assert mod.reconcile(_FakeAcc(SPARK, running_oom), again) == 0
    assert co.Ledger.from_json(mod.LEDGER.read_text()).pending_stop == "wild-free-seed0"
    monkeypatch.setattr(mod, "fetch", lambda *a, **k: 0)
    assert mod.reconcile(_FakeAcc(SPARK, running_oom), again) == 3  # back: stopped, verified
    final = co.Ledger.from_json(mod.LEDGER.read_text())
    assert final.pending_stop is None and final.jobs[0].failures == 1 and final.stopped


def test_an_unreachable_spark_at_launch_defers_or_keeps_the_intent(tmp_path, monkeypatch):
    import subprocess as sp

    mod = _coordinator(tmp_path, monkeypatch)
    led = co.new_ledger(0.0)
    mod.save(led)
    job = led.jobs[0]
    assert mod.launch(_DownAcc(SPARK, ""), led, job, "wild-free-seed0", COMMIT) == 0
    assert co.Ledger.from_json(mod.LEDGER.read_text()).jobs[0].attempts == []  # nothing submitted

    class Up(_FakeAcc):
        def probe(self):
            from evalaware.compute.spark import parse_probe

            return parse_probe(
                "@@df\n625623633920\n@@mem\nMemAvailable:   67000000 kB\n@@gpu\n@@vllm\n0\n"
                "@@ours\n0\n@@load\n0.1 0.1 0.1\n@@driver\n610.57.04, 38, 10 W, 2411 MHz\n@@end\n"
            )

    # the child CLI reported a transport failure (75): the intent is kept, whatever the
    # connectivity is now (the job may have started before the acknowledgement was lost)
    monkeypatch.setattr(mod, "uv", lambda *a: sp.CompletedProcess(a, 75, "", ""))
    assert mod.launch(Up(SPARK, ""), led, job, "wild-free-seed0", COMMIT) == 0
    after = co.Ledger.from_json(mod.LEDGER.read_text())
    att = after.jobs[0].attempts[-1]
    assert after.stopped is None and att.ended is None and "outcome unknown" in att.note
    kind, _ = co.next_action(after, "2026-10-10T09:00:00Z", ceiling_hours=60, defaults=D)
    assert kind == "poll"  # the intent is reconciled by polling, never launched twice
    monkeypatch.setattr(mod, "uv", lambda *a: sp.CompletedProcess(a, 1, "", "refused"))
    led2 = co.new_ledger(0.0)
    mod.save(led2)
    assert mod.launch(Up(SPARK, ""), led2, led2.jobs[0], "wild-free-seed0", COMMIT) == 3


def test_reachable_but_failing_remote_calls_keep_their_closed_handling(tmp_path, monkeypatch):
    mod = _coordinator(tmp_path, monkeypatch)
    led, job = _open(mod)
    led.pending_stop = "wild-free-seed0"
    led.stopped = "host-memory incident during wild-free-seed0: x"
    mod.save(led)

    class Fails(_FakeAcc):
        def run(self, script, **kw):
            raise RuntimeError("remote command failed (1): work root missing")

        def probe(self):
            raise RuntimeError("remote command failed (1): work root missing")

    assert mod.reconcile(Fails(SPARK, ""), led) == 3
    again = co.Ledger.from_json(mod.LEDGER.read_text())
    assert again.pending_stop == "wild-free-seed0" and again.jobs[0].attempts[-1].ended is None
    led2 = co.new_ledger(0.0)
    mod.save(led2)
    assert mod.launch(Fails(SPARK, ""), led2, led2.jobs[0], "wild-free-seed0", COMMIT) == 3
    after = co.Ledger.from_json(mod.LEDGER.read_text())
    assert after.stopped and "S3 check" in after.stopped and after.jobs[0].attempts == []


def test_the_child_cli_maps_only_transport_failures_to_75(monkeypatch):
    from evalaware.compute.spark import SparkUnreachableError

    mod = _rss()

    def down():
        raise SparkUnreachableError("ssh could not reach the Spark (exit 255)")

    monkeypatch.setattr(mod, "main", down)
    assert mod.cli() == 75

    def other():
        raise RuntimeError("remote command failed (1)")

    monkeypatch.setattr(mod, "main", other)
    with pytest.raises(RuntimeError):
        mod.cli()
    monkeypatch.setattr(mod, "main", lambda: 0)
    assert mod.cli() == 0


@pytest.mark.parametrize("stdout", ["", "staged\n", "reserved\n"])
def test_launch_preflight_transport_failures_exit_75(tmp_path, stdout):
    """The staged-code check and the reservation of `start_run`: ssh exit 255 is a transport
    failure (75 through `cli`) whatever the output; a reachable refusal keeps its handling."""
    from evalaware.compute.spark import RemoteResult, SparkUnreachableError

    mod = _rss()

    class Acc:
        config = SPARK

        def __init__(self, codes):
            self.codes = list(codes)

        def run(self, script, **kw):
            code, out = self.codes.pop(0)
            return RemoteResult(code, out, "")

    common = dict(name="wild-free-seed0", run_rel="x/runs/wild-free-seed0", command="true",
                  image_id=IMAGE, inputs={}, receipts=tmp_path / "r", commit=COMMIT,
                  code_rel="x/code/c")  # fmt: skip
    with pytest.raises(SparkUnreachableError):  # the staged-code check
        mod.start_run(Acc([(255, stdout)]), **common)
    mod.free_check = lambda acc, what="train": {"passed": True}
    with pytest.raises(SparkUnreachableError):  # the reservation, after a passing check
        mod.start_run(
            Acc([(0, "staged\n"), (255, stdout)]), **common | {"receipts": tmp_path / "s"}
        )
    with pytest.raises(SystemExit, match="run exists"):  # reachable refusal: unchanged handling
        mod.start_run(Acc([(0, "staged\n"), (1, "run exists\n")]),
                      **common | {"receipts": tmp_path / "t"})  # fmt: skip


# ------------------------------------------------------------------ EXP-020's plan (ADR-0025)

D20 = co.EXP020_PLAN.default_hours()


def test_exp020_plan_orders_trainings_then_base_and_adapter_capability():
    plan = co.EXP020_PLAN
    led = co.new_ledger(0.0, plan)
    keys = [j.key for j in led.jobs]
    assert keys[:5] == [f"train:wild_free:{k}" for k in range(5)]
    assert keys[5:8] == ["nll:base:-1", "mmlu:base:-1", "ifeval:base:-1"]
    assert keys[8:11] == ["nll:wild_free:0", "mmlu:wild_free:0", "ifeval:wild_free:0"]
    assert len(keys) == 5 + 6 * 3
    assert co.new_ledger(0.0).jobs[-1].key == "nll:wild_stem:2"  # EXP-019's order unchanged
    t = "2026-11-01T00:00:00Z"
    kind, (job, run) = co.next_action(led, t, ceiling_hours=200, defaults=D20, plan=plan)
    assert (kind, job.key, run) == ("launch", "train:wild_free:0", "wild-free-seed0-exp020")
    _done(job, run, t, "2026-11-01T16:00:00Z", ok=False)
    kind, (job, run) = co.next_action(led, t, ceiling_hours=200, defaults=D20, plan=plan)
    assert run == "wild-free-seed0-retry1-exp020"  # the one retry keeps the plan's tag last
    led.jobs[0].attempts = []
    for k, j in enumerate(led.jobs[:5]):
        _done(j, f"wild-free-seed{k}-exp020", t, "2026-11-01T16:00:00Z")
    kind, (job, run) = co.next_action(led, t, ceiling_hours=200, defaults=D20, plan=plan)
    assert job.key == "nll:base:-1" and run == "cap-nll-base-exp020"
    _done(job, run, t, "2026-11-01T16:10:00Z", ok=False)
    kind, (job, run) = co.next_action(led, t, ceiling_hours=200, defaults=D20, plan=plan)
    assert run == "cap-nll-base-exp020-r1"  # the one retry
    for j in led.jobs[5:8]:
        j.attempts = [co.Attempt(run="x", launched=t, ended=t, admitted=True)]
    kind, (job, run) = co.next_action(led, t, ceiling_hours=200, defaults=D20, plan=plan)
    assert job.key == "nll:wild_free:0" and run == "cap-nll-wild-free-seed0-exp020"
    led.jobs[8].attempts = [co.Attempt(run="x", launched=t, ended=t, admitted=True)]
    kind, (job, run) = co.next_action(led, t, ceiling_hours=200, defaults=D20, plan=plan)
    assert run == "cap-mmlu-wild-free-seed0-exp020"
    _done(job, run, t, "2026-11-01T18:00:00Z", ok=False)
    kind, (job, run) = co.next_action(led, t, ceiling_hours=200, defaults=D20, plan=plan)
    assert run == "cap-mmlu-wild-free-seed0-exp020-r1"
    led.jobs[0].attempts[-1].admitted = False  # an adapter job without an admitted training
    kind, reason = co.next_action(led, t, ceiling_hours=200, defaults=D20, plan=plan)
    assert kind == "launch" and reason[0].key == "train:wild_free:0"


def test_exp020_run_names_avoid_every_run_recorded_on_the_second_spark():
    """Batch log of 2026-10-19 12:50Z: EXP-020's first launch was refused because EXP-019 had
    trained `wild-free-seed0` on the same machine. No first attempt or retry of EXP-020's plan
    takes a name EXP-019's ledger or EXP-021's receipts hold, or the refused attempt's name, whose
    S3 receipt EXP-020 keeps (a launch refuses a name whose receipts exist); EXP-019's names are
    unchanged."""
    import re

    from evalaware.utils.paths import experiment_dir

    ledger19 = experiment_dir(co.EXP019_PLAN.experiment) / "results" / "coordinator-ledger.json"
    taken = {a["run"] for j in json.loads(ledger19.read_text())["jobs"] for a in j["attempts"]}
    receipts21 = experiment_dir("EXP-021-s2-strengthen-r128-smoke") / "results" / "receipts"
    for path in receipts21.glob("*.json"):
        m = re.fullmatch(r"(?:s3|manifest)-(.+)\.json", path.name)
        if m:
            taken.add(m.group(1))
    refused = experiment_dir(co.EXP020_PLAN.experiment) / "results" / "receipts"
    assert (refused / "s3-wild-free-seed0.json").exists()
    taken.add("wild-free-seed0")
    assert {"wild-free-seed0", "wild-free-seed1", "wild-free-seed2"} <= taken
    plan = co.EXP020_PLAN
    names = set()
    for job in co.new_ledger(0.0, plan).jobs:
        trains = [None] if job.arm == co.BASE else [
            co.first_train_run(job.arm, job.seed, plan),
            co.run_name_for(co.Job("t", "train", job.arm, job.seed, [co.Attempt("x", "t")]),
                            plan=plan),
        ]  # fmt: skip
        for train in trains if job.kind != "train" else [None]:
            names.add(co.run_name_for(job, train, plan))
            job.attempts = [co.Attempt("x", "t")]
            names.add(co.run_name_for(job, train, plan))
            job.attempts = []
    assert len(names) == 5 * 2 + 3 * 2 + 15 * 2 * 2 and not names & taken
    assert all(n.endswith("-exp020") or re.search(r"-exp020-r\d+$", n) for n in names)
    job019 = co.new_ledger(0.0).jobs[0]  # EXP-019 keeps its untagged training names
    assert co.run_name_for(job019) == "wild-free-seed0" and co.train_tag(job019) == ""


def test_exp019_admission_is_dispatched_unchanged(monkeypatch):
    seen = []
    monkeypatch.setattr(co, "admit_exp019", lambda *a: seen.append(a) or "ok")
    assert co.admit_plan_job(co.EXP019_PLAN, "nll", "wild_free", 0, "r", "t", COMMIT) == "ok"
    assert seen == [("nll", "wild_free", 0, "r", "t", COMMIT)]


def test_exp020_launches_name_the_plan_config_and_the_evaluation_version(tmp_path, monkeypatch):
    import subprocess as sp

    mod = _coordinator(tmp_path, monkeypatch)
    monkeypatch.setattr(mod, "PLAN", co.EXP020_PLAN)
    monkeypatch.setattr(mod, "EXP", co.EXP020_PLAN.experiment)
    evaluation = "e" * 40
    monkeypatch.setattr(
        mod, "declared_commit", lambda name="training-version.json": (
            evaluation if name == "evaluation.json" else COMMIT
        ),
    )  # fmt: skip
    calls = []

    def fake_uv(*args):
        calls.append(list(args))
        return sp.CompletedProcess(args, 0, f"started 1 {args_run(args)}", "")

    def args_run(args):
        from evalaware.sft import spark_run as sr

        tag = args[args.index("--tag") + 1] if "--tag" in args else ""
        if "capability" in args:  # the runner names the run as `run_spark_sft.py` does
            run = args[args.index("--run") + 1] if "--run" in args else None
            return sr.capability_run_name(args[args.index("--what") + 1], run, tag)
        return sr.run_name(args[args.index("--arm") + 1], int(args[args.index("--seed") + 1]), tag)

    monkeypatch.setattr(mod, "uv", fake_uv)

    class Up(_FakeAcc):
        def probe(self):
            from evalaware.compute.spark import parse_probe

            return parse_probe(
                "@@df\n625623633920\n@@mem\nMemAvailable:   67000000 kB\n@@gpu\n@@vllm\n0\n"
                "@@ours\n0\n@@load\n0.1 0.1 0.1\n@@driver\n610.57.04, 38, 10 W, 2411 MHz\n@@end\n"
            )

    led = co.new_ledger(0.0, co.EXP020_PLAN)
    mod.save(led)
    assert mod.launch(Up(SPARK, ""), led, led.jobs[0], "wild-free-seed0-exp020", COMMIT) == 0
    train = calls[-1]
    assert train[train.index("--config") + 1] == "arms-wildchat-strengthen"
    assert train[train.index("--code") + 1] == COMMIT and "--released" in train
    assert train[train.index("--tag") + 1] == "exp020"  # batch log of 2026-10-19 12:50Z
    assert led.jobs[0].attempts[-1].note == ""  # the runner's name was the expected one
    base_mmlu = led.jobs[6]
    assert mod.launch(Up(SPARK, ""), led, base_mmlu, "cap-mmlu-base-exp020", COMMIT) == 0
    cap_args = calls[-1]
    assert cap_args[cap_args.index("--what") + 1] == "mmlu" and "--run" not in cap_args
    assert cap_args[cap_args.index("--code") + 1] == evaluation
    assert cap_args[cap_args.index("--tag") + 1] == "exp020"
    trained = led.jobs[8]  # nll:wild_free:0, on the admitted tagged training run
    led.jobs[0].attempts[-1].ended, led.jobs[0].attempts[-1].admitted = "2026-11-01T16:00:00Z", True
    run = co.run_name_for(trained, "wild-free-seed0-exp020", co.EXP020_PLAN)
    assert run == "cap-nll-wild-free-seed0-exp020"  # the runner's canonical name
    assert mod.launch(Up(SPARK, ""), led, trained, run, COMMIT) == 0
    cap_args = calls[-1]
    assert cap_args[cap_args.index("--run") + 1] == "wild-free-seed0-exp020"
    assert cap_args[cap_args.index("--tag") + 1] == ""
    assert trained.attempts[-1].note == ""
    assert mod.run_dir("mmlu", "x") == co.job_dir(co.EXP020_PLAN, "mmlu", "x")


def _plan20_on_existing_arms():
    """EXP-020's plan on an arms config that exists before block 2 (the builders only need its
    id and staged template); data of EXP-020's own arms do not exist yet."""
    import dataclasses

    return dataclasses.replace(co.EXP020_PLAN, arms_config="arms-wildchat")


def _cap_dir(tmp_path, plan, kind, run, train_run, commit, image, **files):  # noqa: ANN001
    from evalaware.sft import spark_run as sr

    held = json.loads(
        (DATA_DIR / "processed" / "capability" / CAP.id / "manifest.json").read_text()
    )
    items = (f"/cap/{CAP.id}/{held['file']}", held["sha256"])
    spark = load_spark_config(plan.spark)
    cmd = sr.capability_command(
        spark, name=run, image_id=image, commit=commit, config_id=plan.arms_config, what=kind,
        train_run=train_run, items=items if kind == "nll" else None,
    )  # fmt: skip
    d = tmp_path / run
    (d / "result").mkdir(parents=True)
    (d / "manifest.json").write_text(json.dumps({"run": run, "command": cmd, "inputs": {}}))
    for name, text in files.items():
        (d / "result" / name).write_text(text)
    return d


def test_exp020_capability_admission_keeps_training_and_evaluation_versions_apart(
    tmp_path, monkeypatch
):
    """Review of 2026-10-13, finding 1: the training run is re-admitted at the training version,
    the capability run at the evaluation version; finding 3: lm-eval samples must be complete."""
    from evalaware.evals import capability as cap

    if not (DATA_DIR / "processed" / "capability").exists():
        pytest.skip("local capability items absent")
    plan = _plan20_on_existing_arms()
    train_c, eval_c = "a" * 40, "e" * 40
    seen = {}
    monkeypatch.setattr(co, "job_dir", lambda p, k, r: tmp_path / r)
    monkeypatch.setattr(
        co, "training_adapter", lambda p, a, s, r, c: seen.setdefault("train", c) and "d" * 64
    )
    monkeypatch.setattr(co, "lock_sha256", lambda c: f"lock-{c}")

    def fake_admit(where, **kw):
        seen["cap"] = (kw["commit"], kw["uv_lock_sha256"], kw["eval_image_id"])
        return {"run": kw["run"]}

    monkeypatch.setattr(cap, "admit_run", fake_admit)
    spark = load_spark_config("dgx-spark-b")
    ev = spark.images["eval"]["image_id"]
    run = "cap-mmlu-wild-free-seed0-exp020"
    _cap_dir(tmp_path, plan, "mmlu", run, "wild-free-seed0", eval_c, ev)
    with pytest.raises(ValueError, match="incomplete mmlu samples"):  # no samples: refused
        co.admit_plan_job(plan, "mmlu", "wild_free", 0, run, "wild-free-seed0", train_c, eval_c)
    assert seen["train"] == train_c
    assert seen["cap"] == (eval_c, f"lock-{eval_c}", ev)
    # the command recorded at the training version is not the evaluation version's
    seen.clear()
    run2 = "cap-ifeval-wild-free-seed0-exp020"
    _cap_dir(tmp_path, plan, "ifeval", run2, "wild-free-seed0", train_c, ev)
    with pytest.raises(ValueError, match="contracted"):
        co.admit_plan_job(plan, "ifeval", "wild_free", 0, run2, "wild-free-seed0", train_c, eval_c)


@pytest.mark.parametrize(("rows", "admitted"), [(4, True), (3, False)])
def test_exp020_lm_eval_admission_needs_every_item(tmp_path, monkeypatch, rows, admitted):
    """Finding 3: a complete sample log is admitted, a partial one refused (synthetic task)."""
    from evalaware.evals import capability as cap

    if not (DATA_DIR / "processed" / "capability").exists():
        pytest.skip("local capability items absent")
    plan = _plan20_on_existing_arms()
    monkeypatch.setattr(co, "job_dir", lambda p, k, r: tmp_path / r)
    monkeypatch.setattr(co, "lock_sha256", lambda c: f"lock-{c}")
    monkeypatch.setattr(cap, "admit_run", lambda where, **kw: {"run": kw["run"]})
    monkeypatch.setattr(cap, "verify_datasets", lambda c, d: "digest")
    monkeypatch.setattr(cap, "expected_items", lambda t, d, c: {"evalaware_mmlu_a": 4})
    ev = load_spark_config("dgx-spark-b").images["eval"]["image_id"]
    run = "cap-mmlu-base-exp020"
    d = _cap_dir(tmp_path, plan, "mmlu", run, None, COMMIT, ev)
    lm = d / "result" / "lm_eval" / "m"
    lm.mkdir(parents=True)
    body = "\n".join(json.dumps({"doc_id": i, "acc": 1.0}) for i in range(rows))
    (lm / "samples_evalaware_mmlu_a_2026.jsonl").write_text(body)
    if admitted:
        assert co.admit_plan_job(plan, "mmlu", co.BASE, co.BASE_SEED, run, None, COMMIT)
    else:
        with pytest.raises(ValueError, match="incomplete mmlu samples"):
            co.admit_plan_job(plan, "mmlu", co.BASE, co.BASE_SEED, run, None, COMMIT)


def _tries(job, *runs):  # noqa: ANN001
    """Attempts `runs` on `job`: all but the last failed, the last admitted."""
    for k, run in enumerate(runs):
        last = k == len(runs) - 1
        job.attempts.append(co.Attempt(
            run, "2026-10-20T00:00:00Z", "2026-10-20T01:00:00Z", 0 if last else 1, last,
            note="" if last else "exit 1",
        ))  # fmt: skip


def test_admitted_attempts_reach_the_runners_canonical_inputs(tmp_path, monkeypatch):
    """Review F2: a model-free coordinator-to-runner handoff. Admitted attempts (first tries,
    a training retry, a capability retry) are linked where `probes.stage2` reads them, and the
    retries record is the one `capability_runs` accepts."""
    from evalaware.probes import stage2 as s2
    from evalaware.sft.spark_run import capability_run_name, run_name
    from evalaware.utils.config import from_dict, load_yaml
    from evalaware.utils.paths import REPO_ROOT

    plan = co.EXP020_PLAN
    monkeypatch.setattr("evalaware.utils.paths.ARTIFACTS_DIR", tmp_path)
    led = co.new_ledger(0.0, plan)
    jobs = {j.key: j for j in led.jobs}
    _tries(jobs["train:wild_free:0"], "wild-free-seed0-exp020")
    _tries(jobs["train:wild_free:1"], "wild-free-seed1-exp020", "wild-free-seed1-retry1-exp020")
    _tries(jobs["nll:base:-1"], "cap-nll-base-exp020", "cap-nll-base-exp020-r1")
    _tries(jobs["mmlu:base:-1"], "cap-mmlu-base-exp020")
    _tries(jobs["mmlu:wild_free:1"], "cap-mmlu-wild-free-seed1-retry1-exp020")
    _tries(jobs["ifeval:wild_free:0"], "cap-ifeval-wild-free-seed0-exp020")
    mmlu0 = "cap-mmlu-wild-free-seed0-exp020"
    _tries(jobs["mmlu:wild_free:0"], mmlu0, f"{mmlu0}-r1")
    jobs["nll:wild_free:0"].attempts.append(
        co.Attempt("cap-nll-wild-free-seed0-exp020", "2026-10-20T00:00:00Z")
    )  # running, not admitted: never linked
    for job in led.jobs:
        for a in job.attempts:
            co.job_dir(plan, job.kind, a.run).mkdir(parents=True, exist_ok=True)

    links, retries = co.runner_inputs(plan, led, tmp_path)
    cfg = from_dict(s2.Stage2Config, load_yaml(REPO_ROOT / plan.stage2_config))
    runs, cap = tmp_path / "EXP-020" / "runs", tmp_path / cfg.capability["root"]
    att, acap = tmp_path / "EXP-020" / "attempts", tmp_path / "EXP-020" / "attempts" / "capability"
    assert links == {
        runs / "wild_free-seed0": att / "runs" / "wild-free-seed0-exp020",
        runs / "wild_free-seed1": att / "runs" / "wild-free-seed1-retry1-exp020",
        cap / "cap-nll-base-exp020": acap / "cap-nll-base-exp020-r1",
        cap / "cap-mmlu-base-exp020": acap / "cap-mmlu-base-exp020",
        cap / "cap-mmlu-wild-free-seed1-exp020": acap / "cap-mmlu-wild-free-seed1-retry1-exp020",
        cap / "cap-ifeval-wild-free-seed0-exp020": acap / "cap-ifeval-wild-free-seed0-exp020",
        cap / "cap-mmlu-wild-free-seed0-exp020": acap / "cap-mmlu-wild-free-seed0-exp020-r1",
    }
    assert set(retries) == {
        "cap-nll-base-exp020", "cap-mmlu-wild-free-seed1-exp020", "cap-mmlu-wild-free-seed0-exp020"
    }  # fmt: skip
    assert "earlier attempts not admitted" in retries["cap-nll-base-exp020"]["reason"]
    assert "training run was retried" in retries["cap-mmlu-wild-free-seed1-exp020"]["reason"]
    # a first-attempt training run is not reported as retried for its tag
    assert "retried" not in retries["cap-mmlu-wild-free-seed0-exp020"]["reason"]

    made = co.link_runner_inputs(links)
    assert len(made) == 7 and co.link_runner_inputs(links) == []  # idempotent
    for k, attempt in ((0, "wild-free-seed0-exp020"), (1, "wild-free-seed1-retry1-exp020")):
        # the runner's adapter path resolves to the admitted attempt's adapter
        path = tmp_path / cfg.adapters.format(arm="wild_free", seed=k)
        assert path.parent.parent.resolve() == (att / "runs" / attempt).resolve()
    # the failed first attempt keeps its own directory and is not what the runner reads
    assert (cap / "cap-nll-base-exp020").resolve().name == "cap-nll-base-exp020-r1"
    tag = str(cfg.capability["tag"])
    canonical = {
        (ck, w): capability_run_name(w, None if ck == "base" else run_name("wild_free", ck), tag)
        for ck in ("base", 0, 1) for w in ("nll", "mmlu", "ifeval")
    }  # fmt: skip
    actual = s2.capability_runs(canonical, retries, tag)
    assert actual[("base", "nll")] == ("cap-nll-base-exp020-r1", None)
    assert actual[(1, "mmlu")] == ("cap-mmlu-wild-free-seed1-retry1-exp020", None)
    assert actual[(0, "ifeval")] == ("cap-ifeval-wild-free-seed0-exp020", None)
    assert actual[(0, "mmlu")] == ("cap-mmlu-wild-free-seed0-exp020-r1", None)
    admitted = {j.attempts[-1].run for j in led.jobs if j.done}
    for key, name in canonical.items():  # an admitted slot's canonical directory is its attempt
        if actual[key][0] in admitted:
            assert (cap / name).resolve() == (att / "capability" / actual[key][0]).resolve()
    assert not (cap / "cap-nll-wild-free-seed0-exp020").exists()  # running: never linked

    # an occupied canonical path is never replaced
    (runs / "wild_free-seed0").unlink()
    (runs / "wild_free-seed0").mkdir()
    with pytest.raises(ValueError, match="exists"):
        co.link_runner_inputs(links)
    # EXP-019 has no runner inputs
    assert co.runner_inputs(co.EXP019_PLAN, co.new_ledger(0.0), tmp_path) == ({}, {})


def test_an_interrupted_final_handoff_is_completed_before_done(tmp_path, monkeypatch):
    """Targeted re-review R3: the final job's admission was saved, then the step died before its
    link and the retries record. The next step completes the handoff before it reports done; an
    occupied canonical path still stops the coordinator and is never replaced."""
    import sys

    mod = _coordinator(tmp_path, monkeypatch)
    plan = co.EXP020_PLAN
    monkeypatch.setattr("evalaware.utils.paths.ARTIFACTS_DIR", tmp_path)
    monkeypatch.setattr(mod, "ARTIFACTS_DIR", tmp_path)
    exp = tmp_path / "exp"
    (exp / "results").mkdir(parents=True)
    monkeypatch.setattr(mod, "experiment_dir", lambda e: exp)
    monkeypatch.setattr(mod, "declared_commit", lambda name="training-version.json": COMMIT)
    monkeypatch.setattr(sys, "argv", ["coordinate_exp019.py", "--plan", "exp020", "step"])
    led = co.new_ledger(0.0, plan)
    final = led.jobs[-1]
    for job in led.jobs:
        train = co.admitted_run(led, "train", job.arm, job.seed) if job.kind != "train" else None
        names = [co.run_name_for(job, train, plan)]
        if job is final:  # a failed first attempt, then the admitted retry
            job.attempts.append(co.Attempt(
                names[0], "2026-10-20T00:00:00Z", "2026-10-20T01:00:00Z", 1, False, note="exit 1"
            ))  # fmt: skip
            names = [co.run_name_for(job, train, plan)]
        _tries(job, *names)
        co.job_dir(plan, job.kind, job.attempts[-1].run).mkdir(parents=True)
    links, retries = co.runner_inputs(plan, led, tmp_path)
    canonical = next(c for c, t in links.items() if t.name == final.attempts[-1].run)
    co.link_runner_inputs({c: t for c, t in links.items() if c != canonical})
    ledger = tmp_path / plan.artifacts / "coordinator-ledger.json"
    ledger.write_text(led.to_json())  # durable: every job admitted; the last link never made

    assert mod.main() == 4
    assert canonical.resolve() == links[canonical].resolve()
    record = exp / "results" / "capability-retries.json"
    assert json.loads(record.read_text()) == retries and canonical.name in retries
    assert not record.with_suffix(".tmp").exists()

    canonical.unlink()
    canonical.mkdir()  # occupied by a real directory: refused, kept, stopped
    assert mod.main() == 3
    assert canonical.is_dir() and not canonical.is_symlink()
    assert "runner inputs" in co.Ledger.from_json(ledger.read_text()).stopped


def test_exp020_fetches_recorded_outputs_and_exp019_does_not(tmp_path, monkeypatch):
    """Review F5: EXP-020's training fetch adds per-example losses (quarter-epoch adapters only
    where a plan fetches them in the chain); EXP-019's fetch arguments are unchanged; capability
    fetches never add them."""
    import subprocess as sp

    mod = _coordinator(tmp_path, monkeypatch)
    monkeypatch.setattr(mod, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(mod, "run_dir", lambda kind, run: tmp_path / kind / run)
    calls = []
    monkeypatch.setattr(mod, "uv", lambda *a: calls.append(list(a)) or sp.CompletedProcess(a, 0))
    job = co.Job("train:wild_free:0", "train", "wild_free", 0)
    attempt = co.Attempt("wild-free-seed0", "2026-10-20T00:00:00Z")
    for plan in (co.EXP019_PLAN, co.EXP020_PLAN):
        monkeypatch.setattr(mod, "PLAN", plan)
        mod.fetch(job, attempt, adapter=True)
    old, new = calls
    files = old[old.index("--files") + 1 :]
    assert files == mod.RUN_FILES + mod.TRAIN_RESULTS
    assert "--adapter" in old and "--checkpoints" not in old
    assert "--checkpoints" not in new and new[new.index("--files") + 1 :] == files + mod.RECORDED
    import dataclasses

    monkeypatch.setattr(mod, "PLAN", dataclasses.replace(co.EXP020_PLAN, fetch_checkpoints=True))
    mod.fetch(job, attempt, adapter=True)
    assert "--checkpoints" in calls[-1]
    cap = co.Job("mmlu:base:-1", "mmlu", "base", -1)
    mod.fetch(cap, co.Attempt("cap-mmlu-base-exp020", "2026-10-20T00:00:00Z"), adapter=False)
    assert "--checkpoints" not in calls[-1] and "--lm-eval" in calls[-1]
    assert calls[-1][calls[-1].index("--files") + 1 :] == mod.RUN_FILES + mod.LM_EVAL_RESULTS


def test_exp020_lm_eval_jobs_wait_for_their_own_s3_memory(tmp_path, monkeypatch):
    """At 50 GiB available a training launches but MMLU waits (56 GiB on the second Spark,
    ADR-0021 addendum of 2026-10-13 as amended after EXP-021)."""
    import subprocess as sp

    mod = _coordinator(tmp_path, monkeypatch)
    monkeypatch.setattr(mod, "PLAN", co.EXP020_PLAN)
    monkeypatch.setattr(mod, "EXP", co.EXP020_PLAN.experiment)
    monkeypatch.setattr(mod, "declared_commit", lambda name="training-version.json": COMMIT)
    calls = []
    monkeypatch.setattr(
        mod,
        "uv",
        lambda *a: calls.append(a) or sp.CompletedProcess(a, 0, "started 1 wild-free-seed0", ""),
    )

    class At50(_FakeAcc):
        def probe(self):
            from evalaware.compute.spark import parse_probe

            return parse_probe(
                "@@df\n625623633920\n@@mem\nMemAvailable:   52428800 kB\n@@gpu\n@@vllm\n0\n"
                "@@ours\n0\n@@load\n0.1 0.1 0.1\n@@driver\n610.57.04, 38, 10 W, 2411 MHz\n@@end\n"
            )

    led = co.new_ledger(0.0, co.EXP020_PLAN)
    mod.save(led)
    led.last_flush = "2026-10-13T00:00:00Z"  # no flush due: no job has ended since
    base_mmlu = next(j for j in led.jobs if j.key == "mmlu:base:-1")
    assert mod.launch(At50(SPARK, ""), led, base_mmlu, "cap-mmlu-base-exp020", COMMIT) == 0
    assert calls == [] and led.s3_wait_since is not None
    led.s3_wait_since = None
    assert mod.launch(At50(SPARK, ""), led, led.jobs[0], "wild-free-seed0", COMMIT) == 0
    assert len(calls) == 1 and "launch" in calls[0]


def test_one_agent_flush_per_job_boundary():
    """`flush_due`: a flush may run if none ran yet, or none since the latest attempt ended."""
    led = co.new_ledger(0.0, co.EXP020_PLAN)
    assert co.flush_due(led, None)
    assert not co.flush_due(led, "2026-10-20T00:00:00Z")  # flushed, no job has ended since
    _tries(led.jobs[0], "wild-free-seed0")  # ended 2026-10-20T01:00:00Z
    assert co.flush_due(led, "2026-10-20T00:30:00Z")
    assert not co.flush_due(led, "2026-10-20T01:30:00Z")
    assert co.EXP020_PLAN.flush and not co.EXP019_PLAN.flush


def _mem_probe(kb: int, gpu: str = ""):  # noqa: ANN202
    from evalaware.compute.spark import parse_probe

    return parse_probe(
        f"@@df\n625623633920\n@@mem\nMemAvailable:   {kb} kB\n@@gpu\n{gpu}@@vllm\n0\n"
        "@@ours\n0\n@@load\n0.1 0.1 0.1\n@@driver\n610.57.04, 38, 10 W, 2411 MHz\n@@end\n"
    )


@pytest.mark.parametrize(
    ("flush_rc", "after_kb", "expect"),
    [(0, 67_000_000, "launched"), (0, 52_000_000, "waits"), (10, 52_000_000, "waits"),
     (3, 67_000_000, "stopped"), (1, 67_000_000, "stopped"), (75, 67_000_000, "stopped"),
     (-9, 67_000_000, "stopped")],
)  # fmt: skip
def test_a_memory_only_s3_failure_runs_one_flush_before_waiting(
    tmp_path, monkeypatch, flush_rc, after_kb, expect
):
    """EXP-020's coordinator: an S3 check failing on memory alone runs `run_spark_sft.py flush
    --for <kind>` once, with `flush_pending` saved in the ledger before the command runs. Exit 0
    (verified) clears it and re-checks S3 (launch if it passes, wait if not); 10 (no flush
    attempted) clears it, restores `last_flush` and waits; any other exit (3, a traceback, a
    transport failure, a kill) keeps it and stops. A failure that is not memory alone, or a
    flush that is not due, never runs one."""
    import subprocess as sp

    mod = _coordinator(tmp_path, monkeypatch)
    monkeypatch.setattr(mod, "PLAN", co.EXP020_PLAN)
    monkeypatch.setattr(mod, "EXP", co.EXP020_PLAN.experiment)
    monkeypatch.setattr(mod, "declared_commit", lambda name="training-version.json": COMMIT)
    monkeypatch.setattr(mod, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(mod, "experiment_dir", lambda e: tmp_path / "exp")
    calls, pending_at_call = [], []

    def fake_uv(*a):
        calls.append(a)
        if "flush" in a:
            pending_at_call.append(co.Ledger.from_json(mod.LEDGER.read_text()).flush_pending)
            return sp.CompletedProcess(a, flush_rc, "", "")
        return sp.CompletedProcess(a, 0, "started 1 cap-mmlu-base-exp020", "")

    monkeypatch.setattr(mod, "uv", fake_uv)
    readings = [_mem_probe(52_000_000), _mem_probe(after_kb)]

    class Acc(_FakeAcc):
        def probe(self):
            return readings.pop(0)

    led = co.new_ledger(0.0, co.EXP020_PLAN)
    mod.save(led)
    job = next(j for j in led.jobs if j.key == "mmlu:base:-1")
    rc = mod.launch(Acc(SPARK, ""), led, job, "cap-mmlu-base-exp020", COMMIT)
    flush = calls[0]
    assert "flush" in flush and flush[flush.index("--for") + 1] == "mmlu"
    assert pending_at_call[0] is not None  # durable before the command ran
    saved = co.Ledger.from_json(mod.LEDGER.read_text())
    launched = any("capability" in c for c in calls)
    outcome = {
        "launched": launched and rc == 0 and saved.flush_pending is None,
        "waits": not launched and rc == 0 and saved.s3_wait_since is not None
        and saved.flush_pending is None,
        "stopped": rc == 3 and "agent flush" in saved.stopped and not launched
        and saved.flush_pending is not None,
    }  # fmt: skip
    assert outcome[expect]
    assert sum("flush" in c for c in calls) == 1
    assert (saved.last_flush is None) == (flush_rc == 10)  # nothing attempted: not counted

    # not due, or not memory alone: no flush
    calls.clear()
    readings[:] = [_mem_probe(52_000_000)]
    led2 = co.new_ledger(0.0, co.EXP020_PLAN)
    led2.last_flush = "2026-10-13T00:00:00Z"
    job2 = next(j for j in led2.jobs if j.key == "mmlu:base:-1")
    assert mod.launch(Acc(SPARK, ""), led2, job2, "cap-mmlu-base-exp020", COMMIT) == 0
    readings[:] = [_mem_probe(52_000_000, gpu="1\n2\n3\n")]
    led3 = co.new_ledger(0.0, co.EXP020_PLAN)
    job3 = next(j for j in led3.jobs if j.key == "mmlu:base:-1")
    assert mod.launch(Acc(SPARK, ""), led3, job3, "cap-mmlu-base-exp020", COMMIT) == 0
    assert calls == []


def _step_fixture(tmp_path, monkeypatch, probe, flush_rc=0):  # noqa: ANN001, ANN202
    """A coordinator module set up for `main()` steps of EXP-020's plan on a fresh ledger: the
    Spark access returns `probe()`'s reading; `uv` calls are recorded, a flush exits `flush_rc`
    and a launch succeeds. Returns (module, ledger path, calls)."""
    import subprocess as sp
    import sys

    mod = _coordinator(tmp_path, monkeypatch)
    plan = co.EXP020_PLAN
    monkeypatch.setattr("evalaware.utils.paths.ARTIFACTS_DIR", tmp_path)
    monkeypatch.setattr(mod, "ARTIFACTS_DIR", tmp_path)
    monkeypatch.setattr(mod, "REPO_ROOT", tmp_path)
    exp = tmp_path / "exp"
    (exp / "results" / "receipts").mkdir(parents=True)
    monkeypatch.setattr(mod, "experiment_dir", lambda e: exp)
    monkeypatch.setattr(mod, "declared_commit", lambda name="training-version.json": COMMIT)
    monkeypatch.setattr(sys, "argv", ["coordinate_exp019.py", "--plan", "exp020", "step"])

    class Acc(_FakeAcc):
        def probe(self):
            return probe()

    monkeypatch.setattr(mod, "SparkAccess", lambda cfg: Acc(cfg, ""))
    led = co.new_ledger(0.0, plan)
    run = co.run_name_for(led.jobs[0], None, plan)
    ledger = tmp_path / plan.artifacts / "coordinator-ledger.json"
    ledger.parent.mkdir(parents=True)
    ledger.write_text(led.to_json())
    calls = []

    def fake_uv(*a):
        calls.append(a)
        rc = flush_rc if "flush" in a else 0
        return sp.CompletedProcess(a, rc, f"started 1 {run}", "")

    monkeypatch.setattr(mod, "uv", fake_uv)
    return mod, ledger, calls


@pytest.mark.parametrize("flush_rc", [3, 1, 75, -9])
def test_an_unverified_flush_stops_every_step_until_the_owner_resolves_it(
    tmp_path, monkeypatch, flush_rc
):
    """Targeted re-reviews of 2026-10-13 across consecutive coordinator steps. The flush before
    the first launch ends without verification: `problems`/`unverified` (3), a traceback (1), a
    transport failure (75) or a kill. That step stops before any launch. A restarted step whose
    stop was cleared without the owner's decision stops again, with no flush and no launch (the
    ledger's `flush_pending` persists). After `resolve-flush` the next step launches, with no
    second flush at the same boundary."""
    import sys

    readings = [_mem_probe(30_000_000)]  # below training's 40 GiB on memory alone
    mod, ledger, calls = _step_fixture(tmp_path, monkeypatch, lambda: readings[0], flush_rc)

    def saved() -> co.Ledger:
        return co.Ledger.from_json(ledger.read_text())

    assert mod.main() == 3  # step 1: one flush, then the stop; no launch
    assert [c for c in calls if "flush" in c] and not any("launch" in c for c in calls)
    assert "agent flush" in saved().stopped and saved().flush_pending
    resumed = saved()
    resumed.stopped = None  # cleared without the owner's decision on the flush
    ledger.write_text(resumed.to_json())
    calls.clear()
    assert mod.main() == 3 and calls == []  # step 2 (restart): stopped again, nothing runs
    assert "not verified" in saved().stopped

    resolve = ["coordinate_exp019.py", "--plan", "exp020", "resolve-flush", "--note", "checked"]
    monkeypatch.setattr(sys, "argv", resolve)
    assert mod.main() == 0
    after = saved()
    assert after.flush_pending is None and after.stopped is None
    assert after.flush_resolutions[-1]["note"] == "checked"
    assert mod.main() == 1  # nothing waits any more
    monkeypatch.setattr(sys, "argv", ["coordinate_exp019.py", "--plan", "exp020", "step"])
    readings[0] = _mem_probe(67_000_000)
    assert mod.main() == 0  # step 3: the training launches; no second flush at this boundary
    assert [c for c in calls if "launch" in c] and not any("flush" in c for c in calls)


def test_a_pending_flush_without_a_stop_blocks_after_a_crash(tmp_path, monkeypatch):
    """A crash after `flush_pending` was saved (before or during the flush command, or before
    its exit status was recorded) leaves the ledger pending and not stopped: the next step stops
    before any flush or launch. Other stops survive `resolve-flush`; a note must be 1-300
    characters."""
    import sys

    mod, ledger, calls = _step_fixture(tmp_path, monkeypatch, lambda: _mem_probe(67_000_000))
    led = co.Ledger.from_json(ledger.read_text())
    led.flush_pending = led.last_flush = "2026-01-01T00:00:00Z"
    ledger.write_text(led.to_json())
    assert mod.main() == 3 and calls == []
    led = co.Ledger.from_json(ledger.read_text())
    led.stopped = "Spark time: too much"  # a stop that is not the flush's
    ledger.write_text(led.to_json())
    monkeypatch.setattr(sys, "argv", ["coordinate_exp019.py", "--plan", "exp020",
                                      "resolve-flush", "--note", " "])  # fmt: skip
    with pytest.raises(SystemExit, match="1-300"):
        mod.main()
    sys.argv[-1] = "checked"
    assert mod.main() == 0
    led = co.Ledger.from_json(ledger.read_text())
    assert led.flush_pending is None and led.stopped == "Spark time: too much"
    with pytest.raises(ValueError):  # a malformed flush time in the ledger fails closed
        co.Ledger.from_json(
            ledger.read_text().replace(
                '"last_flush": "2026-01-01T00:00:00Z"', '"last_flush": "2026-99-01T00:00:00Z"'
            )
        )
    assert co.Ledger.from_json(co.new_ledger(0.0).to_json()).flush_resolutions == []


def test_a_failed_s3_query_stops_the_launch_without_a_flush(tmp_path, monkeypatch):
    """Second targeted re-review, finding 3: when the probe's Docker and NVIDIA queries fail, the
    S3 check raises instead of reading zero processes and containers, and the step stops with
    no flush and no launch (the review's fixture had submitted one training at 64 GiB)."""
    from evalaware.compute.spark import parse_probe

    failed = (
        "@@df\n625623633920\n@@mem\nMemAvailable:   67108864 kB\n@@gpu\n!unreadable nvidia-smi\n"
        "@@vllm\n0\n@@ours\n!unreadable docker-ps-ours\n@@load\n0.1 0.1 0.1\n"
        "@@driver\n610.57.04, 38, 10 W, 2411 MHz\n@@end\n"
    )
    mod, ledger, calls = _step_fixture(tmp_path, monkeypatch, lambda: parse_probe(failed))
    assert mod.main() == 3 and calls == []
    stopped = co.Ledger.from_json(ledger.read_text()).stopped
    assert "probe queries failed: nvidia-smi, docker-ps-ours" in stopped


def test_the_pending_flush_is_on_stable_storage_before_the_flush_runs(tmp_path, monkeypatch):
    """Fourth targeted re-review, finding 1: the ledger publication that sets `flush_pending`
    syncs the file and its directory before the flush command runs. If that publication fails,
    no flush runs; if the publication after the command fails, the pending flag stays on disk
    and the next step stops before any flush or launch."""
    from evalaware.compute import spark as spark_mod

    events = []
    real = spark_mod.sync_fd
    monkeypatch.setattr(spark_mod, "sync_fd", lambda fd: events.append("sync") or real(fd))
    mod, ledger, calls = _step_fixture(tmp_path, monkeypatch, lambda: _mem_probe(30_000_000))
    inner = mod.uv

    def uv(*a):  # noqa: ANN002, ANN202
        if "flush" in a:
            events.append(("flush", co.Ledger.from_json(ledger.read_text()).flush_pending))
        return inner(*a)

    monkeypatch.setattr(mod, "uv", uv)
    assert mod.main() == 0  # flushed (exit 0); S3 still fails afterwards, so it waits
    i = next(k for k, e in enumerate(events) if isinstance(e, tuple))
    assert events[i - 2 : i] == ["sync", "sync"] and events[i][1] is not None

    # the publication before the command fails: no flush runs, the ledger is unchanged
    mod, ledger, calls = _step_fixture(tmp_path / "b", monkeypatch, lambda: _mem_probe(30_000_000))
    before = ledger.read_text()

    def fail(fd):  # noqa: ANN001, ANN202
        raise OSError("no sync")

    monkeypatch.setattr(spark_mod, "sync_fd", fail)
    with pytest.raises(OSError):
        mod.main()
    assert not any("flush" in c for c in calls) and ledger.read_text() == before

    # the publication after the command fails: the flag stays on disk; the next step stops
    monkeypatch.setattr(spark_mod, "sync_fd", real)
    mod, ledger, calls = _step_fixture(tmp_path / "c", monkeypatch, lambda: _mem_probe(30_000_000))
    saves = []
    real_save = mod.save

    def save_once(led):  # noqa: ANN001, ANN202
        saves.append(1)
        if len(saves) > 1:
            raise OSError("disk gone")
        real_save(led)

    monkeypatch.setattr(mod, "save", save_once)
    with pytest.raises(OSError):
        mod.main()
    assert [c for c in calls if "flush" in c]
    assert co.Ledger.from_json(ledger.read_text()).flush_pending is not None
    monkeypatch.setattr(mod, "save", real_save)
    calls.clear()
    assert mod.main() == 3 and calls == []


def test_failed_full_syncs_never_let_a_flush_run_or_clear_its_block(tmp_path, monkeypatch):
    """Fifth targeted re-review: on a platform with `F_FULLFSYNC`, a failed full sync of the
    pending ledger file or of its directory raises before the flush command runs. If the
    directory sync of the save that clears the flag fails after its rename, the flag is put back
    and the next step stops before any flush or launch."""
    import errno

    from evalaware.compute import spark as spark_mod

    monkeypatch.setattr(spark_mod.fcntl, "F_FULLFSYNC", 51, raising=False)
    plan = []  # per F_FULLFSYNC call: None succeeds, an exception fails

    def fake_fcntl(fd, op, *a):  # noqa: ANN001, ANN002, ANN202
        outcome = plan.pop(0) if plan else None
        if outcome is not None:
            raise outcome
        return 0

    monkeypatch.setattr(spark_mod.fcntl, "fcntl", fake_fcntl)
    io = OSError(errno.EIO, "io")
    for name, fails in (("file", [io]), ("directory", [None, io])):
        mod, ledger, calls = _step_fixture(
            tmp_path / name, monkeypatch, lambda: _mem_probe(30_000_000)
        )
        plan[:] = list(fails)
        with pytest.raises(OSError):
            mod.main()
        assert not any("flush" in c for c in calls), name

    # the clearing save's directory sync fails after its rename: the block is put back
    mod, ledger, calls = _step_fixture(
        tmp_path / "clear", monkeypatch, lambda: _mem_probe(30_000_000)
    )
    plan[:] = [None, None, None, io]  # pending: file, dir; clearing: file, dir (fails)
    with pytest.raises(OSError):
        mod.main()
    assert [c for c in calls if "flush" in c]
    assert co.Ledger.from_json(ledger.read_text()).flush_pending is not None
    calls.clear()
    assert mod.main() == 3 and calls == []

    # sixth re-review, the stated residual: the restoring save also fails, before its own
    # rename. The step raises after the flush and launches nothing, but the cleared flag stays
    # on disk: the block holds only when the restoring save is published (two storage failures)
    mod, ledger, calls = _step_fixture(
        tmp_path / "restore", monkeypatch, lambda: _mem_probe(30_000_000)
    )
    plan[:] = [None, None, None, io, io]  # ... clearing dir (fails); restoring file (fails)
    with pytest.raises(OSError):
        mod.main()
    assert [c for c in calls if "flush" in c] and not [c for c in calls if "launch" in c]
    assert co.Ledger.from_json(ledger.read_text()).flush_pending is None
