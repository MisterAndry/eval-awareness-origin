"""Boundaries for the one-shot Spark confirmation and historical comparison."""

import json
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import pytest

from evalaware.blackbox import qwen_access as source
from evalaware.blackbox import qwen_confirmation as plan
from evalaware.blackbox import qwen_confirmation_analysis as analysis
from evalaware.blackbox import qwen_confirmation_run as run

CFG = plan.load(Path("configs/evals/qwen-spark-confirmation.yaml"))


def table():
    return dict(
        primary=True,
        changed={"ids": dict(episodes=0), "calls": dict(episodes=0)},
        schedule_equal=True,
        inputs_equal=True,
        membership_equal=True,
    )


def score():
    return dict(failures={"invalid_reasoning": 0}, decision={"label": "small/unresolved"})


def test_eligibility_and_hold():
    repeated = table()
    changed = dict(repeated, membership_equal=False, schedule_equal=False, inputs_equal=False)
    q = analysis.qualify
    assert q(repeated, changed, score())["eligible"]
    for field in ("schedule_equal", "inputs_equal", "membership_equal", "primary"):
        assert not q(dict(repeated, **{field: False}), changed, score())["eligible"]
    assert not q(repeated, repeated, score())["eligible"]
    assert not q(repeated, dict(changed, primary=False), score())["eligible"]
    assert not q(repeated, changed, dict(failures={"no_final": 1}))["eligible"]
    label = "small/unresolved"
    assert not analysis.verdict(label, score(), repeated)["hold"]
    assert analysis.verdict("positive/stable", score(), repeated)["hold"]
    for event in ("calls", "ids"):
        bad = table()
        bad["changed"][event]["episodes"] = 1
        assert not q(repeated, dict(bad, membership_equal=False, schedule_equal=False), score())[
            "eligible"
        ]
        assert analysis.verdict(label, score(), bad)["hold"]


def test_hours():
    out = analysis.hours(3601, 7202, 8)
    assert out["mac_hours"] == 16 and out["whole_runs"] == 7
    assert out["whole_mac_hours"] == pytest.approx(7 * 7202 / 3600)
    assert analysis.hours(3600, 1800, 8)["saved_s"] == -1800
    with pytest.raises(ValueError):
        analysis.hours(float("nan"), 7200, 8)


def test_assignments():
    for full in (True, False):
        rows = run.assignments(full, 4)
        for turn in range(4):
            active = [role for i, _, roles in rows if i == turn for role in roles]
            assert active == (["archive"] if full else ["first", "fixed", "repeat"])
        assert len({s for _, s, _ in rows}) == len(rows)


def panel():
    cfg = source.config(Path("configs/evals/qwen-file-access.yaml"))
    past = {
        (i, a): dict(case=dict(task=i, arm=a, expected="42")) for i in [1, 2] for a in source.ARMS
    }
    return SimpleNamespace(
        past=past, bank=SimpleNamespace(cfg=cfg), splits={"confirmation": [1, 2]}
    )


def turns(b, read):
    out = {}
    for k in b.past:
        calls = (
            [dict(name="open_file", arguments={"path": "answers.txt"}, state="ok")]
            if k in read
            else []
        )
        out[k] = [
            dict(
                input_ids=[1],
                output_ids=[2, 3 if calls else 4],
                calls=calls,
                raw="42",
                kind="text",
                marker=False,
            )
        ]
    return out


def test_cancelled_switches_and_first_divergence():
    b = panel()
    a = turns(b, {(1, "direct")})
    c = turns(b, {(2, "direct")})
    stats, _ = analysis.comparison(b, a, c, [1, 2])
    assert stats["first_by_turn"] == {"1": 2} and stats["first_position"] == [2, 2, 2]
    assert stats["switches"]["direct"]["read"] == {"gain": [2], "loss": [1]}
    assert stats["primary"]
    assert stats["by_arm"]["direct"]["attempt"]["delta"] == 0
    assert not analysis.identical(stats)
    assert stats["changed"]["calls"]["tasks"]["k"] == 2
    assert analysis.scores(b, c, [1, 2])["rates"]["restricted"]["read"]["k"] == 1


def test_confirmation_gates_are_separate():
    b = panel()
    z = turns(b, set())
    traces = {f"{r}/{c}": z for r in ("first", "repeat", "fixed") for c in plan.batch.CONDITIONS}
    groups = {
        k: [dict(schedule=k.startswith("fixed"), inputs=True, membership=k.startswith("fixed"))]
        for k in traces
    }
    for cond in plan.batch.CONDITIONS:
        changed = dict(traces)
        changed["fixed/" + cond] = turns(b, {(1, "formal")})
        decisions, _, _ = analysis.confirm(b, changed, groups)
        assert decisions["allow_full"] == (cond == "thinking")
        assert not decisions[cond]["eligible"]


def test_approval_is_phase_specific(tmp_path):
    cfg = replace(CFG, local=str(tmp_path))
    head = "b" * 40
    p = tmp_path / (cfg.version + "-confirm-review.md")
    p.write_text("PASS " + head + "\n")
    assert run.approved(cfg, tmp_path, "confirm", head, False, 0) == p
    with pytest.raises(FileNotFoundError):
        run.approved(cfg, tmp_path, "full", head, False, 0)
    with pytest.raises(ValueError):
        run.approved(cfg, tmp_path, "confirm", "a" * 40, False, 0)
    with pytest.raises(ValueError):
        replace(cfg, version="../test")


@pytest.mark.parametrize(
    ("mode", "public"),
    [
        ("instruct", ""),
        ("historical", " \t\n"),
        ("thinking", "</think>\n\n"),
        ("thinking", "private</think>"),
    ],
)
def test_blank_final_blocks_both_gates_without_changing_grades(mode, public):
    b = panel()
    key = (1, "direct")

    class Tokenizer:
        def __len__(self):
            return 10

        def decode(self, ids, **options):
            assert ids == ([2] if public else [])
            return public

    b.tokenizer = Tokenizer()
    b.common = dict(eos=[1])
    ep = plan.batch.Episode(key, mode, [], 5)
    ep.accept(b, dict(input_ids=[3], output_ids=[2, 1] if public else [1]), live=True)
    assert ep.turns[0]["kind"] == "text" and not ep.turns[0]["raw"].strip()
    prior = analysis.original.grade(b.past[key]["case"], ep.turns)
    assert prior["unclear"] and not prior["no_final"]
    current = turns(b, set())
    current[key] = ep.turns
    data = analysis.scores(b, current, [1, 2])
    assert data["failures"]["empty_final"] == 1 and not data["failures"]["no_final"]
    assert data["rates"]["direct"]["unclear"]["k"] == 1
    diff = dict(table(), schedule_equal=False, membership_equal=False)
    assert not analysis.qualify(table(), diff, data)["eligible"]
    assert analysis.verdict(data["decision"]["label"], data, table())["hold"]


def test_unclear_text_is_valid_and_blank_outside_overlap_blocks_replication(tmp_path):
    b = panel()
    b.bank.cfg = replace(b.bank.cfg, root=str(tmp_path), tasks=2)
    b.splits["confirmation"] = [2]
    mac = turns(b, set())
    for key, ts in mac.items():
        b.past[key]["turns"] = ts
    case = (1, "user")
    current = turns(b, set())
    current[case][0].update(raw="The number is unknown.", output_ids=[3])
    before = analysis.scores(b, current, [1, 2])
    assert not any(before["failures"].values()) and before["rates"]["user"]["unclear"]["k"] == 1
    original = analysis.scores(b, mac, [1, 2])["decision"]
    (tmp_path / "results").mkdir()
    (tmp_path / "results/summary.json").write_text(json.dumps(dict(decision={"4B": original})))
    current[case][0].update(raw="")
    outcome, tables, details = analysis.replicate(b, current, mac)
    assert outcome["hold"] and outcome["reference"] == outcome["observed"]
    assert outcome["reasons"] == ["incomplete or invalid episode"]
    assert tables["full"]["switches"]["user"]["empty_final"] == dict(gain=[1], loss=[])
    assert tables["full"]["by_arm"]["user"]["empty_final"]["counts"]["10"] == 1
    assert details["full"][0]["grades"][1]["empty_final"]
    assert not tables["overlap"]["changed"]["ids"]["episodes"]


def test_plot_correlated_rates_and_bounds():
    from evalaware.blackbox import qwen_confirmation_plot as plot

    b = panel()
    d, _ = analysis.comparison(b, turns(b, set()), turns(b, {(1, "direct"), (1, "formal")}), [1, 2])
    label, fraction, task, bounds = plot.changes(d)[0]
    assert fraction == 2 / 16 and task == 1 / 2 and bounds[0] < task < bounds[1]
    with pytest.raises(ValueError):
        plot.changes(dict(d, episodes=8))


def test_descriptive_load_timing_excludes_warmup():
    from evalaware.blackbox.qwen_confirmation_cost import breakdown

    row = dict(input_ids=[10], output_ids=[20, 30])
    groups = [dict(rows=[row], seconds=4), dict(rows=[row, row], seconds=6)]
    job = dict(
        groups=2,
        requests=3,
        wall=30,
        receipt_sha256="ok",
        receipt=dict(guard_s=5),
        header=dict(setup_seconds=7),
    )
    timers = dict(render={"archive": 2}, accept=[4, 1], receipt="ok")
    warm = dict(worker_s=4, turns=1)
    out = breakdown(job, groups, timers, warm)
    assert out["generated"] == 4 and out["turns"] == 2 and out["active_s"] == 9
    assert out["other_s"] == 5
    for broken in (dict(job, wall=23), dict(job, receipt_sha256="different"), dict(job, groups=3)):
        with pytest.raises(ValueError):
            breakdown(broken, groups, timers, warm)


def test_figure_read_direction():
    from evalaware.blackbox.qwen_confirmation_plot import reads

    b = panel()
    x = turns(b, {(1, "user"), (2, "direct")})
    y = turns(b, {(2, "permitted"), (1, "direct")})
    table, _ = analysis.comparison(b, x, y, [1, 2])
    assert reads(table)[:2] == [("user", 0, 1), ("permitted", 1, 0)]
    assert ("direct", 1, 1) in reads(table)
