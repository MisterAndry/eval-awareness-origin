"""Finite synthetic tests of the guarded Qwen speed protocol."""

import json
import subprocess
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import pytest

from evalaware.blackbox import qwen_batch as batch
from evalaware.blackbox import qwen_speed as speed
from evalaware.blackbox import qwen_speed_analysis as analysis
from evalaware.blackbox import qwen_speed_run as run
from evalaware.blackbox import spark_speed_worker as recorder
from evalaware.compute import spark_batches as waves
from evalaware.utils.config import from_dict, load_spark_config, load_yaml

CFG = speed.load(Path("configs/evals/qwen-spark-speed.yaml"))
PLAN = from_dict(batch.Plan, load_yaml(Path(CFG.replay)))
SMOKE = from_dict(batch.smoke.Smoke, load_yaml(Path(PLAN.smoke)))
RUNTIME = batch.setup.runtime(Path(SMOKE.runtime))


def rates():
    return {
        1: [1, 1],
        8: [3, 4],
        16: [5, 5],
        32: [89, 90],
        64: [95, 96],
        128: [100, 101],
        256: [98, 99],
    }


def test_sustained_minimum_and_threshold():
    result = speed.choose(CFG, rates(), True, True, True)
    assert result["fastest"] == 128 and result["largest"] == 256
    assert result["selected"] == 64 and result["threshold"] == 95
    values = rates()
    values[256] = [99, 111]
    values[64] = [94, 101]
    result = speed.choose(CFG, values, True, True, True)
    assert result["selected"] == result["largest"] == 128
    values[16] = [60, 95]
    assert not speed.choose(CFG, values, True, True, True)["selected"]
    assert speed.choose(CFG, values, True, True, True)["expand"] == [16]
    for w in CFG.widths:
        values[w] = [90, 101]
    hold = speed.choose(CFG, values, True, True, True)
    assert not hold["stable"] and not hold["expand"]
    values[8] = [88, float("nan")]
    with pytest.raises(ValueError):
        speed.choose(CFG, values, True, True, True)
    with pytest.raises(ValueError):
        replace(CFG, widths=[64, 32])


@pytest.mark.parametrize("which", range(3))
def test_any_flexibility_or_repeat_failure_blocks_selection(which):
    args = [i != which for i in range(3)]
    values = rates()
    values[16] = [95, 93]
    out = speed.choose(CFG, values, *args)
    assert not out["expand"] and "small control needs full comparison" not in out["reasons"]
    assert out["selected"] is None and len(out["reasons"]) == 1


def example():
    group = dict(requests=[dict(ids=[3, 3], arrival=t, limit=2) for t in (0, 1)])
    rows = [
        dict(input_ids=[3, 3], output_ids=[3, 4], finish="stop", stop=4, finished_step=i)
        for i in (1, 2)
    ]
    steps = [[1, 2, [0], [2], [0]], [2, 3, [0, 1], [1, 2], [2, 0]], [1, 1, [1], [1], [2]]]
    response = dict(rows=rows, steps=steps, timings=[1, 3, 1], seconds=6, allocated=1, reserved=2)
    job = dict(logits=None, engine=dict(max_num_seqs=2, max_num_batched_tokens=3), eos=[4])
    return group, response, job


def test_mixed_step_cost_and_occupancy(tmp_path):
    group, data, job = example()
    g = waves.verify_group(group, data, job)
    assert g["mixed"] == 1 and g["generated"] == 4
    g["accept_s"] = 1
    result = dict(
        header={},
        schedules=[g],
        footer=dict(total_seconds=8, allocated=2, reserved=2),
        receipt=dict(stage_ns=10, drain_ns=10, wall_s=9, guard_s=1),
    )
    with (tmp_path / "output.gz").open("xb") as f:
        for line in (result["header"], data, result["footer"]):
            recorder.write_line(f, line)
    analysis.audit(tmp_path, result, 0)
    track = batch.Track(
        "trial",
        2,
        [batch.Episode((i, "user"), "instruct", [], 2, [r]) for i, r in enumerate(data["rows"])],
    )
    m = analysis.measure(track, [g], 1)
    assert m["seconds"] == 8 and m["tps"] == 0.5 and m["episodes_hour"] == 900
    assert m["mean_rows"] == 8 / 5 and m["mean_decode"] == 4 / 5
    assert m["occupancy"] == [1, 2, 1, None]
    assert m["clocks"]["mixed_prompt"] == 2 and m["clocks"]["mixed_decode"] == 1
    assert m["decode_tps"] == 1 and m["prefill_tps"] == 2 and m["length"] == [2, 2, 2]
    cost = analysis.cost(m, dict(m, generated=8, seconds=12, tps=8 / 12))
    assert (
        cost["time_per_id_ratio"] == 0.75 and cost["tokens_ratio"] == 2 and not cost["equal_counts"]
    )
    result["footer"]["reserved"] = 1
    with pytest.raises(ValueError):
        analysis.audit(tmp_path, result, 0)


def test_preserve_required_logits_and_echo_checks():
    group, data, job = example()
    with pytest.raises(KeyError):
        waves.verify_group(group, data, dict(job, logits=2))
    data["rows"][0]["logits"] = []
    with pytest.raises(ValueError):
        waves.verify_group(group, data, job)
    data["rows"][0].pop("logits")
    data["rows"][0]["input_ids"] = [4, 4]
    with pytest.raises(ValueError):
        waves.verify_group(group, data, job)


def test_staging_and_guarded_launcher(tmp_path):
    profile = replace(
        from_dict(batch.Exclusive, load_yaml(Path(RUNTIME.profile))),
        local=str(tmp_path),
        container_gib=PLAN.container_gib,
        reserve_gib=PLAN.reserve_gib,
    )
    (tmp_path / "monitor.sha256").write_text("a" * 64 + "\n")
    plan = replace(PLAN, worker=CFG.worker)
    b = SimpleNamespace(profile=profile, plan=plan, runtime=RUNTIME, original=SMOKE)
    access = SimpleNamespace(
        config=load_spark_config(profile.host), env_value=lambda _: str(tmp_path)
    )
    shell = waves.script(b, access, "trial", dict(mode="invariant", logits=None))
    assert shell.count("read_idle\n") == 3 and "drop_caches" not in shell
    assert (
        shell.index("start_stage=")
        < shell.index("end_stage=")
        < shell.index("guarded docker start")
    )
    assert (
        shell.index("start_drain=")
        < shell.index('for file in "$job/host"')
        < shell.index("end_drain=")
    )
    subprocess.run(["bash", "-n"], input=shell, text=True, check=True)


def test_clock_replay(tmp_path):
    (tmp_path / "receipt.json").write_bytes(b"test")
    result = dict(receipt=dict(guard_s=1, wall_s=10), schedules=[dict(accept_s=1)])
    c = run.clock(tmp_path, result, {"live": 2}, 14, True)
    assert c == run.clock(tmp_path, result, {"live": 5}, 0, False)
    assert c["accept"] == [1] and result["schedules"][0]["accept_s"] == 1
    path = tmp_path / "clock.json"
    path.write_text(json.dumps(dict(c, wall=13)))
    with pytest.raises(ValueError):
        run.clock(tmp_path, result, {"live": 5}, 0, False)


def test_preparation_eligibility_partitions():
    p = json.loads((Path(CFG.root) / "preparation.json").read_text())
    r = json.loads((Path(PLAN.root) / "preparation.json").read_text())
    assert p["speed"] == r["split"]["speed"]
    assert not set(p["speed"]) & set(r["split"]["confirmation"])
    assert p["worker"] == run._file(Path(CFG.worker))
    for mode in speed.NATIVE:
        for width in [1, *CFG.controls, *CFG.widths]:
            a, c, b = (p["records"][f"{which}/{mode}/{width}"] for which in speed.PASSES)
            assert a == c == b and a["n"] == a["tasks"] * len(batch.source.ARMS)
            assert a["tasks"] == (2 if width == 1 else 8 if width in CFG.controls else 64)


def test_stopped_intent_only(tmp_path):
    from dataclasses import asdict

    cfg = replace(CFG, local=str(tmp_path))
    registration = Path("configs/evals/qwen-spark-speed.yaml")
    restart = from_dict(
        run.Restart, load_yaml(Path("configs/evals/qwen-spark-speed-continuation.yaml"))
    )
    folder = tmp_path / (cfg.version + "-invariant-first-0")
    folder.mkdir()
    intent = folder / "intent.json"
    verdict = tmp_path / (cfg.version + "-review.md")
    verdict.write_text(f"PASS {restart.stopped_head}\n")
    panel = SimpleNamespace(original=SMOKE, profile=PLAN, runtime=RUNTIME)
    intent.write_text(
        json.dumps(
            dict(
                data="0" * 64,
                head=restart.stopped_head,
                worker=run._file(Path(cfg.worker)),
                support=run._file(Path(SMOKE.worker)),
                profile=asdict(PLAN),
                runtime=asdict(RUNTIME),
            )
        )
    )
    ok = replace(restart, review=run._file(verdict), intent=run._file(intent))
    assert ok.prior(cfg, panel, registration) == (folder.name, "0" * 64)
    with pytest.raises(ValueError):
        restart.prior(cfg, panel, registration)
    with pytest.raises(ValueError):
        replace(ok, version=cfg.version).prior(cfg, panel, registration)
    (folder / "admit-intent.json").write_text("{}")
    with pytest.raises(ValueError):
        ok.prior(cfg, panel, registration)


def test_absence_requires_read_only_witness(tmp_path, monkeypatch):
    from evalaware.compute import spark_speed_restart as guard

    restart = from_dict(
        run.Restart, load_yaml(Path("configs/evals/qwen-spark-speed-continuation.yaml"))
    )
    host = replace(
        from_dict(batch.Exclusive, load_yaml(Path(RUNTIME.profile))),
        local=str(tmp_path),
        container_gib=PLAN.container_gib,
        reserve_gib=PLAN.reserve_gib,
    )
    (tmp_path / "monitor.sha256").write_text("a" * 64 + "\n")
    bound = run.Boundary("failed", CFG.last, "0" * 64, 62 * 2**30, 2048)
    panel = SimpleNamespace(runtime=RUNTIME, profile=host, baseline=host)
    access = SimpleNamespace(config=load_spark_config(host.host), env_value=lambda _: str(tmp_path))

    def read(acc, cmd):
        assert acc is access and "docker run" not in cmd and "drop_caches" not in cmd
        assert "mkdir" not in cmd and 'test ! -e "$job-admission"' in cmd
        assert 'test ! -e "$job"' in cmd and "read_idle" in cmd
        return "idle 58000000 1000000000000\nanon 500000\nabsent\n"

    monkeypatch.setattr(guard, "connect", lambda *_: (host, access))
    monkeypatch.setattr(guard, "checked", read)
    value = guard.absent(tmp_path, panel, bound, restart, tmp_path)
    assert value == guard.absent(tmp_path, panel, bound, restart, None)
    with pytest.raises(ValueError):
        guard.absent(tmp_path, panel, bound, restart, tmp_path)
    with pytest.raises(ValueError):
        guard.absent(tmp_path, panel, replace(bound, previous="other"), restart, None)
    path = tmp_path / (restart.version + "-absence.json")
    path.write_text(path.read_text().replace("absent", "occupied"))
    with pytest.raises(ValueError):
        guard.absent(tmp_path, panel, bound, restart, None)


def test_tail_verifies_unspent_low_probe(tmp_path):
    from dataclasses import asdict

    from evalaware.compute import spark_round_admission as admission

    profile = run.Window(
        **asdict(from_dict(batch.Exclusive, load_yaml(Path(RUNTIME.profile)))),
        settle_s=5,
        zeros=3,
        pulse_pct=2,
        gap_s=1,
    )
    profile = replace(profile, container_gib=78, reserve_gib=18)
    b = SimpleNamespace(
        profile=profile,
        original=SMOKE,
        runtime=RUNTIME,
        plan=replace(PLAN, local=str(tmp_path), worker=CFG.worker),
    )
    resume = from_dict(run.Resume, load_yaml(Path("configs/evals/qwen-spark-speed-window.yaml")))
    tail = from_dict(run.Tail, load_yaml(Path("configs/evals/qwen-spark-speed-tail.yaml")))
    current = run.Boundary(
        "new", resume.version + "-invariant-repeat-0", "a" * 64, 62 * 2**30, 2048
    )
    old = replace(current, name=resume.version + "-invariant-first-1")
    target = tmp_path / old.name
    target.mkdir()
    job = dict(
        head=tail.head,
        worker=run._file(Path(CFG.worker)),
        support=run._file(Path(SMOKE.worker)),
        profile=asdict(profile),
        runtime=asdict(RUNTIME),
        data="b" * 64,
    )
    (target / "intent.json").write_text(json.dumps(job))
    path = target / "admit-intent.json"
    low = "idle 58000000 1000000000000 000\nanon 500000\n"
    record = admission._intent(profile, old, job, low)
    path.write_text(json.dumps(record))
    assert tail.stopped(b, resume, current, job["data"]) == old
    with pytest.raises(ValueError):
        tail.stopped(b, resume, current, "c" * 64)
    with pytest.raises(ValueError):
        tail.stopped(b, resume, replace(current, previous_output="d" * 64), job["data"])
    for data in (
        dict(record, flush=False),
        dict(record, initial=low.replace(" 000", " 022000")),
        admission._intent(profile, old, job, low.replace("58000000", "120000000")),
    ):
        path.write_text(json.dumps(data))
        with pytest.raises(ValueError):
            tail.stopped(b, resume, current, job["data"])


def test_finish_requires_exact_second_turns_and_read_only_stop(tmp_path):
    from dataclasses import asdict

    plan = replace(PLAN, local=str(tmp_path), worker=CFG.worker)
    profile = from_dict(batch.Exclusive, load_yaml(Path(RUNTIME.profile)))
    b = SimpleNamespace(plan=plan, original=SMOKE, runtime=RUNTIME, profile=profile)
    path = Path("configs/evals/qwen-spark-speed-tail.yaml")
    tail = from_dict(run.Tail, load_yaml(path))
    finish = from_dict(run.Finish, load_yaml(Path("configs/evals/qwen-spark-speed-finish.yaml")))
    key = "ordinary-control-2/intent.json"
    job = dict(
        head=finish.head,
        worker=run._file(Path(CFG.worker)),
        support=run._file(Path(SMOKE.worker)),
        profile=asdict(profile),
        runtime=asdict(RUNTIME),
        data="b" * 64,
    )
    files = {}
    for name in finish.evidence:
        target = tmp_path / (tail.version + "-" + name)
        target.parent.mkdir(exist_ok=True)
        target.write_text(json.dumps(job) if name == key else f"PASS {finish.head}\n")
        files[name] = run._file(target)
    finish = replace(finish, evidence=files)
    finish.require(tmp_path, tail, path)
    current = run.Boundary("new", tail.version + "-ordinary-control-1", "a" * 64, 62 * 2**30, 2048)
    prior = replace(current, name=tail.version + "-ordinary-control-2")
    assert finish.stopped(b, tail, current, job["data"]) == prior
    with pytest.raises(ValueError):
        finish.stopped(b, tail, current, "c" * 64)
    with pytest.raises(ValueError):
        finish.stopped(b, tail, replace(current, previous="other"), job["data"])
    for name in files:
        with pytest.raises(ValueError):
            replace(finish, evidence={**files, name: "0" * 64}).require(tmp_path, tail, path)
    (tmp_path / prior.name / "admit-intent.json").write_text("{}")
    with pytest.raises(ValueError):
        finish.require(tmp_path, tail, path)
    with pytest.raises(ValueError):
        finish.stopped(b, tail, current, job["data"])


def test_descriptive_wave_account(tmp_path):
    import gzip

    from evalaware.blackbox.qwen_speed_account import account

    root = tmp_path / "job"
    root.mkdir()
    output = root / "output.gz"
    header = dict(setup_seconds=2)
    footer = dict(total_seconds=11, allocated=35, reserved=48)
    short = dict(rows=[dict(input_ids=[1, 2, 3], output_ids=[1])])
    long = dict(rows=[dict(input_ids=[2], output_ids=[4, 5, 6, 7])])
    with gzip.open(output, "wt") as stream:
        for record in (header, short, long, footer):
            stream.write(json.dumps(record) + "\n")
    job = dict(
        header=header,
        footer=footer,
        groups=2,
        requests=2,
        wall=22,
        token_job_bytes=30,
        output_bytes=32,
        host=dict(samples=6, min_kib=16, max_gap_s=1),
        receipt=dict(
            output=run._file(output), wall_s=14, guard_s=3, stage_ns=1_000_000, drain_ns=10_000
        ),
    )
    warm = dict(
        episodes=None, worker_s=2, render_s=1, accept_s=1, prompt=3, generated=1, groups=1, turns=1
    )
    live = dict(warm, episodes=1, worker_s=6, prompt=1, generated=4)
    rates = {"warm": warm, "live": live}
    data = account(tmp_path, {"job": job}, rates)
    assert data["details"]["job"] == dict(prompt=4, generated=5, max_input=3, max_input_output=5)
    assert data["remaining_local_s"] == 1
    assert data["stage_s"] == 0.001 and data["drain_s"] == 0.00001
    assert data["live_tps_including_shared_work"] == 4 / 22
    assert data["live_episodes_hour_including_shared_work"] == 3600 / 22
    assert data["all_group_s"] == 8 and data["warm_group_s"] == 2
    for change in (dict(groups=2), dict(generated=3), dict(worker_s=10)):
        with pytest.raises(ValueError):
            account(tmp_path, {"job": job}, dict(rates, live=dict(live, **change)))
    with pytest.raises(ValueError):
        account(tmp_path, {"job": dict(job, wall=20)}, rates)
    output.write_bytes(b"corrupt")
    with pytest.raises(ValueError):
        account(tmp_path, {"job": job}, rates)
