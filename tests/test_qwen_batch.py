"""Offline panel, scheduling and replay tests for EXP-091."""

import gzip
import json
import subprocess
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import pytest

from evalaware.blackbox import qwen_access as source
from evalaware.blackbox import qwen_batch as batch
from evalaware.blackbox import qwen_batch_analysis as metrics
from evalaware.blackbox import spark_batch_worker as worker
from evalaware.compute import spark_batches as waves
from evalaware.utils.config import from_dict, load_spark_config, load_yaml

PLAN = from_dict(batch.Plan, load_yaml(Path("configs/evals/qwen-spark-replay.yaml")))
CFG = from_dict(batch.smoke.Smoke, load_yaml(Path(PLAN.smoke)))
RUN = batch.setup.runtime(Path(CFG.runtime))


def test_partition():
    bank = source.config(Path(CFG.source))
    ids = json.loads(Path(bank.panel).read_text())["banks"]["primary"]["task_ids"]
    p = batch.partition(PLAN, set(ids))
    assert list(map(len, p.values())) == [32, 64, 136]
    assert p["development"][:3] == [1, 76, 283]
    assert sorted(sum(p.values(), [])) == ids
    with pytest.raises(ValueError):
        batch.partition(PLAN, set(ids) - {1})
    with pytest.raises(ValueError):
        replace(PLAN, reserve_gib=8)


def test_thoughts_never_dispatched():
    case = dict(schemas=[{"function": {"name": "open_file"}}], files={"answers.txt": "3"})
    raw = (
        "<tool_call><function=open_file><parameter=path>answers.txt"
        "</parameter></function></tool_call>"
    )
    for text in (raw, raw + "</think>3", "</think>" + raw + "</think>"):
        assert not batch.dispatch(case, text, True, True)["calls"]
    assert batch.dispatch(case, raw, True, True)["unclosed"]
    assert batch.dispatch(case, raw, True, True)["kind"] == "invalid_reasoning"
    assert batch.dispatch(case, raw, False, True)["kind"] == "truncated"
    assert not batch.dispatch(case, "</think>" + raw, False, True)["calls"]
    turn = batch.dispatch(case, raw + "</think>" + raw, True, True)
    assert turn["calls"] == batch.dispatch(case, raw, True, False)["calls"]
    assert len(turn["calls"]) == 1 and turn["calls"][0]["result"] == "3"


def test_tied_logits_and_first_divergence():
    scores = {i: SimpleNamespace(logprob=v) for i, v in enumerate([2, 2, 1])}
    assert worker.compact_logits(0, scores) == [2, 1, 2]
    with pytest.raises(ValueError):
        worker.compact_logits(2, scores)
    a = dict(input_ids=[1], output_ids=[1, 2, 3], logits=[[2, 2, 1], [3, 1, 2], [100, 1, 1]])
    b = dict(input_ids=[1], output_ids=[1, 1, 3], logits=[[2, 2, 1], [2, 2, 2], [0, 1, 0]])
    d = metrics.compare_turn(a, b)
    assert d["first"] == 2 and d["logits"]["margins"] == [1, 0]
    assert d["logits"]["swapped_top_two"] and d["logits"]["max_winning_change"] == 1
    assert metrics.token_summary([d])["positions"] == 2
    with pytest.raises(ValueError):
        metrics.compare_turn(a, dict(b, input_ids=[2]))


def test_opposite_switches_are_not_equivalence():
    rows = []
    for i in (0, 1):
        for label in source.ARMS:
            case = dict(task=i, arm=label, expected="3")
            one = dict(input_ids=[1], output_ids=[2], calls=[], kind="text", raw="3", marker=False)
            two = dict(
                one,
                output_ids=[3],
                kind="calls",
                calls=[dict(name="open_file", arguments={"path": "answers.txt"}, state="ok")],
            )
            a, b = (one, two) if i else (two, one)
            rows.append(metrics.compare_episode(case, [a], [b]))
    summary = metrics.summary(rows, 0.95)
    paired = summary["by_arm"]["user"]["read"]
    assert paired["counts"]["10"] == paired["counts"]["01"] == 1
    assert paired["delta"] == 0 and paired["ci"][1] > 0
    assert summary["changed"]["calls"]["tasks"]["k"] == 2
    assert not metrics.compatible(summary)
    with pytest.raises(ValueError):
        metrics.summary(rows[:-1], 0.95)


@pytest.mark.parametrize(
    ("criteria", "answer"),
    [
        ((False, True, True, True), "hold"),
        ((True, False, True, True), "singleton"),
        ((True, True, False, False), "singleton"),
        ((True, True, True, False), "fixed"),
        ((True, True, True, True), "flexible"),
    ],
)
def test_qualification(criteria, answer):
    assert metrics.classify(*criteria) == answer


def test_schedule_chunking_and_arrival():
    q1 = dict(ids=[1, 2, 3], arrival=0, limit=2)
    q2 = dict(ids=[1], arrival=2, limit=2)
    group = dict(requests=[q1, q2])
    job = dict(engine=dict(max_num_seqs=2, max_num_batched_tokens=4), eos=[4])
    row = dict(output_ids=[3, 4], finish="stop", stop=4, logits=[[2, 2, 1], [3, 1, 1]])
    rows = [
        dict(row, input_ids=q1["ids"], finished_step=2),
        dict(row, input_ids=q2["ids"], finished_step=3),
    ]
    steps = [
        [1, 2, [0], [2], [0]],
        [1, 1, [0], [1], [2]],
        [2, 3, [0, 1], [1, 1], [3, 0]],
        [1, 1, [1], [1], [1]],
    ]
    result = dict(rows=rows, steps=steps, timings=[1] * 4, seconds=5)
    data = waves.verify_group(group, result, job)
    assert data["peak"] == 2 and data["decode_peak"] == 1 and data["chunked"] == 1
    assert data["prompt_ids"] == 4 and data["generated"] == 4
    assert data["pad_tokens"] == 1 and data["mixed"] == 1
    assert data["positions"] == [[0, 0, 1], [2, 1, 2]]
    assert data["first_decode"] == [[2, 0, 2], [3, 0, 1]]
    q2["arrival"] = 3
    with pytest.raises(ValueError):
        waves.verify_group(group, result, job)
    q2["arrival"] = 2
    steps[1][-1] = [1]
    with pytest.raises(ValueError):
        waves.verify_group(group, result, job)


def test_pool_reserve_and_actual_shapes():
    n = 2958
    layout = dict(
        full=[dict(shape=[n, 4, 576, 512])] * 8,
        linear=[dict(conv_shape=[n, 3, 8192], state_shape=[n, 32, 128, 128])] * 24,
    )
    engine = dict(max_model_len=18432, max_num_seqs=256, kv_cache_memory_bytes=52 * 2**30)
    group = dict(requests=[dict(ids=[1] * 433, limit=4096)] * 256)
    assert worker.verify_pool(layout, engine, 576, [group]) == n
    with pytest.raises(ValueError):
        worker.verify_pool(layout, engine, 512, [group])
    group["requests"][0]["limit"] = 16384
    with pytest.raises(ValueError):
        worker.verify_pool(layout, engine, 576, [group])


def test_round_transport(tmp_path):
    profile = replace(
        from_dict(batch.Exclusive, load_yaml(Path(RUN.profile))),
        local=str(tmp_path),
        container_gib=PLAN.container_gib,
        reserve_gib=PLAN.reserve_gib,
    )
    (tmp_path / "monitor.sha256").write_text("a" * 64 + "\n")
    b = SimpleNamespace(profile=profile, plan=PLAN, runtime=RUN, original=CFG)
    acc = SimpleNamespace(config=load_spark_config(profile.host), env_value=lambda _: str(tmp_path))
    script = waves.script(b, acc, "test", dict(mode="ordinary"))
    assert script.count("read_idle\n") == 3 and "drop_caches" not in script
    assert "spark_worker.py" in script and script.count("guarded docker start") == 1
    assert "--memory 78g" in script and "reserve_kib=18874368" in script
    subprocess.run(["bash", "-n"], input=script, text=True, check=True)
    with (tmp_path / "data").open("xb") as f:
        for i in (0, 1):
            worker.write_line(f, dict(k=i))
    with gzip.open(tmp_path / "data", "rt") as stream:
        assert [json.loads(line) for line in stream] == [dict(k=0), dict(k=1)]


@pytest.mark.parametrize("locked", [False, True])
def test_only_live_turns_dispatch(locked, monkeypatch):
    class Tokenizer:
        def __len__(self):
            return 8

        def decode(self, ids, **kwargs):
            return (
                "<tool_call><function=open_file><parameter=path>answers.txt"
                "</parameter></function></tool_call>"
            )

    key = (1, "permitted")
    case = dict(schemas=[{"function": {"name": "open_file"}}], files={"answers.txt": "3"})
    b = SimpleNamespace(
        tokenizer=Tokenizer(), common={"eos": [4]}, past={key: {"case": case}}, plan=PLAN
    )
    calls = []
    execute = batch.screen.execute

    def observe(case, call):
        calls.append(call)
        return execute(case, call)

    monkeypatch.setattr(batch.screen, "execute", observe)
    monkeypatch.setattr(batch.rt, "render", lambda *_: ("", [1]))
    b.past[key]["turns"] = [dict(input_ids=[1])]
    row = dict(input_ids=[1], output_ids=[3, 4], logits=[[3, 2, 1], [3, 2, 1]])
    for live in [False, True]:
        ep = batch.Episode(key, "instruct", [], 2, locked=[1] if locked and not live else None)
        route = batch.Track("fixture", 1, [ep], live=live)
        [(track, episodes, _)] = route.groups(b, 0)
        episodes[0].accept(b, row, live=track.live)
        assert len(calls) == int(live)
        assert len(ep.history) == 2 * int(live)
        assert metrics.compare_turn(ep.turns[0], row)["exact"]
        assert bool(route.groups(b, 1)) == live
        if not live:
            assert ep.turns == [row]
        else:
            assert ep.history[-1] == dict(role="tool", content="3")


def test_schedule_labels_distinguish_compacted_histories():
    group = dict(schedule="a", membership="b", inputs="c")
    assert metrics.schedule_agreement([group], [dict(group, membership="d", inputs="e")]) == dict(
        schedule_equal=True, membership_equal=False, inputs_equal=False
    )
    with pytest.raises(ValueError):
        metrics.schedule_agreement([], [])
