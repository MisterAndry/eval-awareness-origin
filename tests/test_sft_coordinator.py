"""EXP-019 run admission and sequential coordination (evalaware.sft.coordinator; review R1–R3).

Synthetic run directories only. Each case is a plausible wrong input that admission must refuse.
"""

from __future__ import annotations

import hashlib
import json

import numpy as np
import pytest

from evalaware.sft import coordinator as co

IMAGE = "sha256:" + "e" * 64
COMMIT = "c" * 40
CONV = "f" * 64
ACC = {"optimizer_steps": 3, "packed_sha256": "p" * 64}


def _train_dir(tmp_path, *, name="wild-stem-seed0", arm="wild_stem", seed=0, steps=3, **change):
    d = tmp_path / name
    (d / "result" / "adapter").mkdir(parents=True)
    weights = change.pop("weights", b"adapter-weights")
    (d / "result" / "adapter" / "adapter_model.safetensors").write_bytes(weights)
    (d / "exit_code").write_text(change.pop("exit_code", "0") + "\n")
    man = {
        "run": name, "image_id": IMAGE, "git_commit": COMMIT,
        "inputs": {"code_archive": COMMIT, "conversations_sha256": CONV},
    }  # fmt: skip
    rec = {
        "seed": seed,
        "packed_sha256": ACC["packed_sha256"],
        "choices": {"optimizer_steps": 3, "stop_after": None},
        "measurements": {
            "optimizer_steps_run": steps,
            "adapter_sha256": hashlib.sha256(b"adapter-weights").hexdigest(),
            "train_seconds": 10.0,
        },
        "provenance": {"arm": arm, "config": "arms-wildchat-stem",
                       "conversations_sha256": CONV, "git_commit": COMMIT},
    }  # fmt: skip
    for key, value in change.items():
        target, _, field = key.partition("__")
        obj = {"man": man, "rec": rec}[target]
        path = field.split("__")
        for k in path[:-1]:
            obj = obj[k]
        obj[path[-1]] = value
    (d / "manifest.json").write_text(json.dumps(man))
    (d / "result" / "run.json").write_text(json.dumps(rec))
    rows = [{"step": k, "loss": 1.0, "grad_norm": 0.1} for k in range(1, steps + 1)]
    (d / "result" / "steps.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    return d


def _admit(d, name="wild-stem-seed0", arm="wild_stem", seed=0):
    return co.admit_training_run(
        d, run=name, arm=arm, seed=seed, config_id="arms-wildchat-stem",
        conversations_sha256=CONV, accounting=ACC, image_id=IMAGE, commit=COMMIT,
    )  # fmt: skip


def test_a_complete_matching_run_is_admitted(tmp_path):
    out = _admit(_train_dir(tmp_path))
    assert (
        out["optimizer_steps"] == 3
        and out["adapter_sha256"] == hashlib.sha256(b"adapter-weights").hexdigest()
    )


@pytest.mark.parametrize(
    ("change", "msg"),
    [
        ({"rec__provenance__arm": "wild_free"}, "run arm"),  # a swapped arm
        ({"rec__seed": 1}, "run seed"),
        ({"man__inputs__conversations_sha256": "0" * 64}, "manifest conversations"),
        ({"rec__provenance__conversations_sha256": "0" * 64}, "run conversations"),
        ({"man__git_commit": "d" * 40}, "manifest commit"),
        ({"man__image_id": "sha256:" + "0" * 64}, "manifest image"),
        ({"rec__choices__stop_after": 2}, "stop_after"),
        ({"steps": 2, "rec__measurements__optimizer_steps_run": 2}, "steps run"),  # partial run
        ({"rec__packed_sha256": "q" * 64}, "packed rows"),
        ({"weights": b"another adapter"}, "fetched adapter"),
        ({"exit_code": "1"}, "exit code"),
        ({"man__run": "wild-free-seed0"}, "manifest run"),
    ],
)
def test_wrong_or_incomplete_runs_are_refused(tmp_path, change, msg):
    d = _train_dir(tmp_path, **change)
    with pytest.raises(ValueError, match=msg):
        _admit(d)


def test_a_non_finite_or_truncated_step_log_is_refused(tmp_path):
    d = _train_dir(tmp_path)
    rows = [{"step": 1, "loss": 1.0, "grad_norm": 0.1}, {"step": 2, "loss": float("nan"),
            "grad_norm": 0.1}, {"step": 3, "loss": 1.0, "grad_norm": 0.1}]  # fmt: skip
    (d / "result" / "steps.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    with pytest.raises(ValueError, match="non-finite"):
        _admit(d)
    (d / "result" / "steps.jsonl").write_text(json.dumps(rows[0]) + "\n")
    with pytest.raises(ValueError, match="complete run"):
        _admit(d)


def _nll_dir(tmp_path, *, sums, tokens, items, adapter="a" * 64, exit_code="0", run="cap-nll-x"):
    d = tmp_path / run
    (d / "result").mkdir(parents=True)
    (d / "exit_code").write_text(exit_code)
    man = {"run": run, "image_id": IMAGE, "git_commit": COMMIT,
           "inputs": {"heldout_nll_sha256": "h" * 64, "adapter_sha256": adapter}}  # fmt: skip
    (d / "manifest.json").write_text(json.dumps(man))
    (d / "result" / "nll.json").write_text(json.dumps({"items": items, "sum": sums,
                                                       "tokens": tokens}))  # fmt: skip
    return d


def _nll(d, ids=("i1", "i2"), tokens=(10.0, 10.0), adapter="a" * 64, run="cap-nll-x"):
    return co.admit_nll_run(
        d, run=run, adapter_sha256=adapter, image_id=IMAGE, commit=COMMIT,
        heldout_sha256="h" * 64, expected_ids=list(ids), expected_tokens=np.asarray(tokens),
    )  # fmt: skip


def test_nll_admission_binds_the_adapter_and_every_item(tmp_path):
    good = _nll_dir(tmp_path, sums=[4.0, 6.0], tokens=[10, 10], items=["i1", "i2"])
    assert _nll(good) == pytest.approx(0.5)
    # the review's R2 case: two items, one sum -> refused, not 0.2
    short = _nll_dir(tmp_path, sums=[4.0], tokens=[10, 10], items=["i1", "i2"], run="r2")
    with pytest.raises(ValueError, match="aligned|one summed"):
        _nll(short, run="r2")
    nan = _nll_dir(tmp_path, sums=[4.0, float("nan")], tokens=[10, 10], items=["i1", "i2"],
                   run="r3")  # fmt: skip
    with pytest.raises(ValueError, match="finite"):
        _nll(nan, run="r3")
    other = _nll_dir(tmp_path, sums=[4.0, 6.0], tokens=[10, 10], items=["i1", "i2"],
                     adapter="b" * 64, run="r4")  # fmt: skip
    with pytest.raises(ValueError, match="adapter"):
        _nll(other, run="r4")
    order = _nll_dir(tmp_path, sums=[4.0, 6.0], tokens=[10, 10], items=["i2", "i1"], run="r5")
    with pytest.raises(ValueError, match="in order"):
        _nll(order, run="r5")
    counts = _nll_dir(tmp_path, sums=[4.0, 6.0], tokens=[10, 11], items=["i1", "i2"], run="r6")
    with pytest.raises(ValueError, match="token counts"):
        _nll(counts, run="r6")
    failed = _nll_dir(tmp_path, sums=[4.0, 6.0], tokens=[10, 10], items=["i1", "i2"],
                      exit_code="1", run="r7")  # fmt: skip
    with pytest.raises(ValueError, match="exit code"):
        _nll(failed, run="r7")


def _done(job, run, start, end, ok=True):
    job.attempts.append(co.Attempt(run=run, launched=start, ended=end, exit_code=0 if ok else 1,
                                   admitted=ok))  # fmt: skip


def test_next_action_follows_the_fixed_order_and_waits_for_running_jobs():
    led = co.new_ledger(0.5)
    kind, (job, run) = co.next_action(led, "2026-10-10T01:00:00Z", ceiling_hours=60,
                                      defaults={"train": 8, "nll": 0.2})  # fmt: skip
    assert kind == "launch" and job.key == "train:wild_free:0" and run == "wild-free-seed0"
    job.attempts.append(co.Attempt(run=run, launched="2026-10-10T01:00:00Z"))
    kind, (job2, att) = co.next_action(led, "2026-10-10T02:00:00Z", ceiling_hours=60,
                                       defaults={"train": 8, "nll": 0.2})  # fmt: skip
    assert kind == "poll" and job2 is job
    att.ended, att.exit_code, att.admitted = "2026-10-10T09:00:00Z", 0, True
    kind, (job3, run3) = co.next_action(led, "2026-10-10T09:01:00Z", ceiling_hours=60,
                                        defaults={"train": 8, "nll": 0.2})  # fmt: skip
    assert job3.key == "train:wild_stem:0" and run3 == "wild-stem-seed0"
    assert co.used_hours(led, "2026-10-10T09:01:00Z") == pytest.approx(8.5)
    assert co.estimate_hours(led, "train", {"train": 8, "nll": 0.2}) == pytest.approx(8.0)


def test_one_retry_then_stop_and_nll_needs_its_admitted_training_run():
    led = co.new_ledger(0.0)
    first = led.jobs[0]
    _done(first, "wild-free-seed0", "2026-10-10T00:00:00Z", "2026-10-10T01:00:00Z", ok=False)
    kind, (job, run) = co.next_action(led, "2026-10-10T01:00:00Z", ceiling_hours=60,
                                      defaults={"train": 8, "nll": 0.2})  # fmt: skip
    assert kind == "launch" and run == "wild-free-seed0-retry1"
    _done(first, run, "2026-10-10T01:00:00Z", "2026-10-10T02:00:00Z", ok=False)
    kind, reason = co.next_action(led, "2026-10-10T02:00:00Z", ceiling_hours=60,
                                  defaults={"train": 8, "nll": 0.2})  # fmt: skip
    assert kind == "stopped" and "failed 2 times" in reason
    led = co.new_ledger(0.0)
    for job in led.jobs[:6]:
        _done(job, co.run_name_for(job), "2026-10-10T00:00:00Z", "2026-10-10T01:00:00Z")
    kind, (job, run) = co.next_action(led, "2026-10-10T07:00:00Z", ceiling_hours=60,
                                      defaults={"train": 8, "nll": 0.2})  # fmt: skip
    assert job.key == "nll:wild_free:0" and run == "cap-nll-wild-free-seed0-exp019"
    led.jobs[0].attempts[-1].admitted = False  # the training run is no longer admitted
    kind, reason = co.next_action(led, "2026-10-10T07:00:00Z", ceiling_hours=60,
                                  defaults={"train": 8, "nll": 0.2})  # fmt: skip
    assert kind == "launch" and reason[0].key == "train:wild_free:0"


def test_the_time_ceiling_stops_before_a_run_that_would_exceed_it():
    led = co.new_ledger(1.0)
    for job in led.jobs[:5]:
        _done(job, co.run_name_for(job), "2026-10-10T00:00:00Z", "2026-10-10T10:00:00Z")
    # used 1 + 5 x 10 = 51 h; the next training's estimate is the longest finished one, 10 h
    kind, reason = co.next_action(led, "2026-10-12T00:00:00Z", ceiling_hours=60,
                                  defaults={"train": 8, "nll": 0.2})  # fmt: skip
    assert kind == "stopped" and "Spark time" in reason
    led.stopped = "x"
    assert co.next_action(led, "2026-10-12T00:00:00Z", ceiling_hours=60,
                          defaults={"train": 8, "nll": 0.2}) == ("stopped", "x")  # fmt: skip


def test_s3_waits_and_memory_incidents_stop_and_the_ledger_roundtrips():
    led = co.new_ledger(0.0)
    assert co.s3_wait(led, False, "2026-10-10T00:00:00Z") is None
    assert co.s3_wait(led, False, "2026-10-10T23:00:00Z") is None
    assert "24 h" in co.s3_wait(led, False, "2026-10-11T00:30:00Z")
    assert co.s3_wait(led, True, "2026-10-11T00:31:00Z") is None and led.s3_wait_since is None
    assert co.memory_incident(7 * 2**30) and not co.memory_incident(9 * 2**30)
    assert not co.memory_incident(None)
    _done(led.jobs[0], "wild-free-seed0", "2026-10-10T00:00:00Z", "2026-10-10T01:00:00Z")
    again = co.Ledger.from_json(led.to_json())
    assert again.jobs[0].done and again.jobs[0].attempts[0].run == "wild-free-seed0"
    assert co.admitted_run(again, "train", "wild_free", 0) == "wild-free-seed0"
    assert co.nll_tag(again.jobs[6]) == "exp019"
