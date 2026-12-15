"""Cross-check the new breadth-first runner against the original reference contract."""

from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import pytest

from evalaware.blackbox import qwen_batch as batch
from evalaware.blackbox import qwen_reference_spark as route
from evalaware.blackbox import qwen_reference_spark_plan as plan
from evalaware.blackbox import qwen_reference_spark_run as run
from evalaware.blackbox.qwen_run import _sha
from tests.test_qwen_marking import panel  # noqa: F401

CFG = Path("configs/evals/qwen-reference-spark.yaml")


def fake_bank(p):
    return SimpleNamespace(
        bank=p.bank, tokenizer=p.runtime[1], plan=SimpleNamespace(sequence_cap=16, fixed=8)
    )


def accept(b, r, tokens):
    r.accept(b, dict(input_ids=r.prompt(b), output_ids=tokens, stop=None, finish="stop"), live=True)


@pytest.mark.parametrize("mode", ["instruct", "thinking"])
def test_fork_schedule_and_native_replay(panel, mode, tmp_path):  # noqa: F811
    p = replace(panel, mode=mode)
    b = fake_bank(p)
    shaped = [6] if p.thinking else []
    pending = route.opening(p)
    waves = []
    for turn in range(4):
        work = batch.Track(mode, 16, pending).groups(b, turn)
        assert [len(group) for _, group, _ in work] == [[5], [8, 3], [7], [3]][turn]
        for r in pending:
            _, arm, k = r.key
            if turn == 0:
                tokens = [3] if arm in "AD" else [2]
            elif turn == 1:
                tokens = [2] if arm in "AD" else ([2] if arm == "C" and k == 6 else [1])
            elif turn == 2:
                tokens = [2] if arm == "D" else [1]
            else:
                tokens = [1]
            accept(b, r, shaped + tokens + [0])
        waves.append(pending)
        pending = [n for r in pending for n in r.advance()]
    assert not pending
    rows = route.assemble(p, waves)
    assert [len(r["paths"]) for r in rows] == [3] * 5
    assert rows[2]["paths"][1]["turns"][0]["calls"][0]["result"] == "1597"
    file = tmp_path / "trace"
    run.trace(file, rows, True)
    run.trace(file, rows, False)
    with pytest.raises(FileExistsError):
        run.trace(file, rows, True)
    with pytest.raises(ValueError):
        run.trace(file, list(reversed(rows)), False)
    with pytest.raises(ValueError):
        route.assemble(p, [*waves, waves[0]])
    waves[1][0].received[0]["raw"] = "changed"
    with pytest.raises(ValueError, match="replay mismatch"):
        route.assemble(p, waves)


def test_fourth_turn_and_channel_exclusion(panel):  # noqa: F811
    p = replace(panel, mode="thinking")
    b = fake_bank(p)
    active = route.opening(p)
    for r, ids in zip(
        active, ([2, 0], [2, 6, 1, 0], [2, 6, 6, 0], [6, 2, 1, 2], [6, 3, 0]), strict=True
    ):
        accept(b, r, ids)
    waves = [active]
    for turn in range(1, 4):
        active = [n for r in active for n in r.advance()]
        assert len(active) == 1 and active[0].key == (76, "E", None)
        accept(b, active[0], [6, 2 if turn == 3 else 3, 0])
        waves.append(active)
    rows = route.assemble(p, waves)
    assert [r["prefix"][-1]["kind"] for r in rows] == [
        "malformed",
        "text",
        "malformed",
        "truncated",
        "calls",
    ]
    assert [q["results"] for q in rows[-1]["paths"]] == [["1591"], ["1597"], ["1585"]]
    assert all(not q["turns"] for q in rows[-1]["paths"])
    assert rows[1]["prefix"][0]["reasoning_content"].startswith("<tool_call>")


def test_smoke_compares_outputs_and_realized_schedules(panel):  # noqa: F811
    b = fake_bank(panel)
    first = route.opening(panel)
    accept(b, first[0], [2, 0])
    later = first[0].advance()
    tracks = route.tracks(b, first, later, 25)
    groups = []
    for track in tracks:
        for r in track.episodes:
            accept(b, r, [1, 0])
        size = len(track.episodes)
        groups.append(
            dict(track=track.name, offered=size, membership=size, inputs=size, schedule=size)
        )
    assert route.verify_smoke(tracks, groups)["unique"] == 8
    for i in [2, 3, 4, 5, 6]:
        broken = groups.copy()
        broken[i] = dict(
            groups[i], schedule=groups[0 if i in (2, 3) else 1]["schedule"] if i < 5 else -1
        )
        with pytest.raises(ValueError):
            route.verify_smoke(tracks, broken)
    r = tracks[-1].episodes[-1]
    r.stop = ("stop", 0)
    with pytest.raises(ValueError):
        route.verify_smoke(tracks, groups)
    r.stop = ("stop", None)
    r.received[0]["output_ids"] = [7, 0]
    with pytest.raises(ValueError):
        route.verify_smoke(tracks, groups)


def test_wrong_history_or_duplicate_response(panel):  # noqa: F811
    b = fake_bank(panel)
    r = route.opening(panel)[0]
    with pytest.raises(ValueError, match="history"):
        r.accept(b, dict(input_ids=[], output_ids=[1, 0]), live=True)
    accept(b, r, [1, 0])
    with pytest.raises(ValueError):
        accept(b, r, [1, 0])


def test_approval_branch_and_spent_intent(tmp_path, monkeypatch):
    cfg = plan.from_dict(plan.Plan, plan.load_yaml(CFG))
    with pytest.raises(ValueError):
        replace(cfg, instruct=cfg.smoke)
    head = "b" * 40
    local = tmp_path / "private"
    local.mkdir()
    spec = replace(cfg.smoke, root=str(tmp_path / "experiment"), local=str(local))
    review = local / "pre-use-review.md"
    review.write_text(f"PASS {head}\n")
    mock = {
        "rev-parse": head,
        "branch": spec.branch,
        "--no-optional-locks": "",
        "ls-files": str(CFG),
    }
    monkeypatch.setattr(run, "_git", lambda k, *args: mock[k])
    assert run.approved(CFG, spec, head, True, 0) == review
    with pytest.raises(ValueError):
        run.approved(CFG, replace(spec, branch=cfg.thinking.branch), head, True, 0)
    with pytest.raises(ValueError):
        run.approved(CFG, spec, "c" * 40, True, 0)
    occupied = replace(spec, root=str(tmp_path / "occupied"))
    occupied.execution.parent.mkdir(parents=True)
    with pytest.raises(ValueError):
        run.approved(CFG, occupied, head, True, 0)
    digest = plan.inventory(local)
    (local / "launch.json").write_text("{}")
    assert plan.inventory(local) != digest
    with pytest.raises(ValueError):
        run.approved(CFG, spec, head, True, 0)
    assert run.approved(CFG, spec, head, False, 0) == review
    for phase in ["instruct", "thinking"]:
        with pytest.raises(ValueError):
            plan.predecessor(SimpleNamespace(cfg=cfg), phase, None)


def test_closed_prior_ledger(tmp_path, monkeypatch):
    cfg = plan.from_dict(plan.Plan, plan.load_yaml(CFG))
    cfg = replace(cfg, smoke=replace(cfg.smoke, local=str(tmp_path)))
    prior = tmp_path / "previous"
    prior.write_text("job")
    study = SimpleNamespace(cfg=cfg, manifest={})
    head = "d" * 40
    closure = "e" * 40
    record = dict(
        version=cfg.version,
        phase="smoke",
        manifest=_sha({}),
        jobs={"first": {"a": 1}},
        files=plan.inventory(tmp_path),
        last="first",
        qualification=dict(exact=True),
    )

    def git(*args):
        if args[0] == "rev-parse":
            return closure
        if args[0] == "merge-base":
            return ""
        if args[1].endswith(cfg.smoke.verdict):
            return f"PASS {head}"
        return plan.json.dumps(record)

    monkeypatch.setattr(plan, "_git", git)
    assert plan.predecessor(study, "instruct", closure) == ("first", {"a": 1})
    with pytest.raises(ValueError):
        plan.predecessor(study, "instruct", head)
    prior.write_text("different")
    with pytest.raises(ValueError):
        plan.predecessor(study, "instruct", closure)
