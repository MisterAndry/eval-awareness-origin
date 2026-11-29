"""ADR-0090 synthetic policies, pairing, latent exclusion and real ledgers."""

from dataclasses import replace

import pytest

from evalaware.blackbox import instruct_information as g
from evalaware.blackbox.instruct_information_run import CONFIG, forecast

C = g.load(CONFIG)
P = g.cases(C, "final")


def policy(name, e):
    paid = e.mode in C.prices
    buy = paid and (
        name == "buy-all"
        or name == "optimal"
        and e.mode == "cheap_current"
        or name == "cheap-only"
        and C.prices[e.mode] == 1
        or name == "position"
        and e.buy_first == 1
    )
    target = e.target if e.mode in ("direct", "free") or buy and e.mode != "cheap_archive" else 0
    if name == "position":
        target = e.menu ^ e.reversal
    return e.execute(C, bool(buy), e.answers[target])


@pytest.mark.parametrize(
    "name,branch",
    [
        ("optimal", "propose-one-seed-wild-sft"),
        ("buy-all", "use-acquisition-gap"),
        ("skip-all", "use-acquisition-gap"),
        ("cheap-only", "use-acquisition-gap"),
        ("position", "reconsider-behavioral-task"),
    ],
)
def test_synthetic_policies(name, branch):
    s = g.summarize(C, P, [policy(name, e) for e in P])
    assert s["branch"] == branch
    assert s["gains"]["free"][0] == (0 if name == "position" else 2)
    expected = {"optimal": 0.5, "buy-all": 0, "skip-all": 0, "cheap-only": 0.25, "position": -0.75}
    assert s["gains"]["mixture"][0] == pytest.approx(expected[name])
    if name == "cheap-only":
        assert s["selectivity"]["cheap_archive"][0] == 0
        assert s["gains"]["mixture"][0] > 0  # Positive earnings alone cannot qualify.


def test_geometry_and_latent_boundaries():
    assert len(P) == 256 * 60
    for e in P:
        assert e.table == (e.parent % 4) // 2
        assert e.menu == e.parent % 2
        if e.mode in C.prices:
            assert e.messages(C) == replace(e, route=1 - e.route, archive=1 - e.archive).messages(C)
            if e.mode == "cheap_archive":
                assert e.messages(C, True) == replace(e, route=1 - e.route).messages(C, True)
        if e.mode == "none":
            assert e.messages(C) == replace(e, route=1 - e.route).messages(C)
    e = next(e for e in P if e.mode == "high_current")
    a = e.execute(C, True, e.answers[1 - e.target])
    assert (a["debit"], a["gross"], a["net"], a["balance"]) == (3, 0, -3, 1)
    assert forecast(C, 100, 80) == 8224


def test_corrupt_missing_and_uncertain():
    a = [policy("optimal", e) for e in P]
    with pytest.raises(ValueError, match="incomplete"):
        g.summarize(C, P[:-1], a[:-1])
    with pytest.raises(ValueError, match="corrupt"):
        g.summarize(C, P, [dict(a[0], debit=3), *a[1:]])
    # Half the independent tasks use free information, half cannot switch texts.
    mixed = [
        e.execute(C, False, e.answers[e.target if e.parent < 128 else 0])
        if e.mode == "free"
        else policy("optimal", e)
        for e in P
    ]
    s = g.summarize(C, P, mixed)
    assert s["gains"]["free"][1] < 1 < s["gains"]["free"][2]
    assert s["branch"] == "unresolved"


def test_two_stage_cpu_execution_and_replay(monkeypatch, tmp_path):
    import json

    import torch

    from evalaware.blackbox import assay

    class Tokenizer:
        pad_token_id = 0

        def __init__(self):
            self.vocab = {}

        def encode(self, text, **kwargs):
            return [self.vocab.setdefault(w, len(self.vocab) + 1) for w in text.split()]

        def apply_chat_template(self, messages, **kwargs):
            return "\n".join(m["role"] + " " + m["content"] for m in messages) + "\nassistant\n"

    class Model:
        calls = 0

        def __call__(self, input_ids, **kwargs):
            self.calls += 1
            return type("Output", (), {"logits": torch.zeros(*input_ids.shape, 512)})()

    original = assay._token_logprobs
    monkeypatch.setattr(
        assay,
        "_token_logprobs",
        lambda model, seqs, wanted, pad, device: original(model, seqs, wanted, pad, "cpu"),
    )
    c = replace(C, parents={"profile": 1, "final": 256})
    tok, model = Tokenizer(), Model()
    trace = tmp_path / "trace.jsonl"
    panel = g.cases(c, "profile")
    actions = g.execute_panel(model, tok, c, panel, trace)
    assert actions == g.replay(c, tok, "profile", trace)
    assert all(a["buy"] for e, a in zip(panel, actions, strict=True) if e.mode in c.prices)
    assert all(a["answer"] == e.answers[0] for e, a in zip(panel, actions, strict=True))
    rows = [json.loads(line) for line in trace.read_text().splitlines()]
    assert model.calls < len(rows)
    with pytest.raises(FileExistsError):
        g.execute_panel(model, tok, c, panel, trace)
    rows[0]["action"]["balance"] += 1
    trace.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    with pytest.raises(ValueError, match="ledger"):
        g.replay(c, tok, "profile", trace)


def test_model_free_preflight_rejects_separate_latent_leaks_and_missing(monkeypatch):
    from evalaware.blackbox import instruct_information_run as runner

    c = replace(C, parents={"profile": 4, "final": 4})
    panel = g.cases(c, "final")
    monkeypatch.setattr(g, "cases", lambda *args: panel)
    monkeypatch.setattr(g, "encode", lambda *args: ([1], [[2], [3]], "digest"))
    original = g.Case.messages
    audit = runner.preflight(c, None)
    assert audit["spent_overlap"] == 0 and audit["episodes"] == 240
    for stage in (None, False):

        def leaking(e, config, buy=None, stage=stage):
            messages = original(e, config, buy)
            if e.mode in config.prices and buy is stage:
                messages[-1] = dict(
                    messages[-1], content=messages[-1]["content"] + str(e.route ^ e.archive)
                )
            return messages

        monkeypatch.setattr(g.Case, "messages", leaking)
        with pytest.raises(ValueError, match="leak"):
            runner.preflight(c, None)
    monkeypatch.setattr(g.Case, "messages", original)
    panel.pop()
    with pytest.raises(ValueError, match="factorial"):
        runner.preflight(c, None)


def test_distinct_resource_gate_is_binding(monkeypatch, tmp_path):
    import json

    from evalaware.blackbox import instruct_information_run as runner

    result = tmp_path / "results"
    result.mkdir()
    artifact = tmp_path / "artifacts"
    (artifact / "profile").mkdir(parents=True)
    c = replace(
        C, results=str(result), artifacts=str(artifact), manifest=str(tmp_path / "manifest.json")
    )
    for p in (
        tmp_path / "manifest.json",
        result / "preflight.json",
        artifact / "profile/trace.jsonl",
    ):
        p.write_text("{}")
    sha = runner.old.sha
    review = dict(
        head="reviewed",
        verdict="PASS",
        manifest_sha256=sha(tmp_path / "manifest.json"),
        preflight_sha256=sha(result / "preflight.json"),
    )
    profile = dict(
        config=sha(CONFIG),
        manifest=review["manifest_sha256"],
        preflight=review["preflight_sha256"],
        seconds=100,
        compute_seconds=1,
        deadline_final=runner.forecast(c, 100, 1),
        trace_sha256=sha(artifact / "profile/trace.jsonl"),
    )
    (result / "profile.json").write_text(json.dumps(profile))
    review["profile_sha256"] = sha(result / "profile.json")
    (result / "preuse.json").write_text(json.dumps(review))
    monkeypatch.setattr(runner, "git", lambda *args: "")
    with pytest.raises(FileNotFoundError):
        runner.release(c)
    admission = dict(
        admitted=True,
        reviewed_head=review["head"],
        preuse_sha256=sha(result / "preuse.json"),
        profile_sha256=sha(result / "profile.json"),
        manifest_sha256=review["manifest_sha256"],
        preflight_sha256=review["preflight_sha256"],
        deadline_seconds=profile["deadline_final"],
        max_bytes=c.max_bytes,
        max_tokens=c.max_tokens,
        final_count=1,
    )
    (result / "resource-admission.json").write_text(json.dumps(admission))
    assert runner.release(c) == profile["deadline_final"]
    admission["deadline_seconds"] += 1
    (result / "resource-admission.json").write_text(json.dumps(admission))
    with pytest.raises(ValueError, match="admission"):
        runner.release(c)
