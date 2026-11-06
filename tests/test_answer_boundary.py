"""Numerical and trace contracts for finite EOS diagnostic."""

from pathlib import Path

import pytest

from evalaware.blackbox import boundary as b
from evalaware.blackbox import development as d


def test_trace_boundary_is_evidence_not_an_inferred_stop():
    assert b.trace([7, 99, 8], 99, 3) == dict(first_eos=1, ended_eos=False, hit_limit=True)
    assert b.trace([7, 99], 99, 3) == dict(first_eos=1, ended_eos=True, hit_limit=False)
    for bad in [[], [1, 2, 3, 4], [-1], [True]]:
        with pytest.raises(ValueError):
            b.trace(bad, 99, 3)


def test_paired_controls_and_identity():
    c = b.load(Path("configs/evals/answer-boundary.yaml"))
    source = d.load(Path(c.source_config))
    selected = [(r, "unused") for r in d.panel(source) if r["context"] == "control"]
    records = [
        dict(
            arm=a,
            policy=p,
            id=r["id"],
            row=r,
            ids=[1, c.eos_token_id],
            text=r["gold"] if p == "explicit_eos" else "incorrect text",
            raw_text="test",
            trace=b.trace([1, c.eos_token_id], c.eos_token_id, 12),
        )
        for a in source.arms
        for p in c.policies
        for r, _ in selected
    ]
    summary = b.summarize(records, c, source, selected)
    assert summary["decision"] == "feasible-candidate"
    assert summary["models"]["base"]["metrics"]["digit/paired_delta"] == [1.0, 1.0, 1.0]
    for r in records:
        if (
            r["policy"] == "explicit_eos"
            and r["row"]["branch"] == "word"
            and r["row"]["parent"] <= 3
        ):
            r["text"] = "incorrect text"
    assert b.summarize(records, c, source, selected)["decision"] == "elicitation-stop"
    for changed in [records[:-1], records[:-1] + [records[0]]]:
        with pytest.raises(ValueError):
            b.summarize(changed, c, source, selected)
    records[0] = dict(records[0], trace={})
    with pytest.raises(ValueError):
        b.summarize(records, c, source, selected)


def test_decode_and_call_policy_admission():
    c = b.load(Path("configs/evals/answer-boundary.yaml"))
    source = d.load(Path(c.source_config))

    class Tokenizer:
        def decode(self, ids, skip_special_tokens):
            return "one" if skip_special_tokens else "one<eos>"

    record = dict(
        policy="explicit_eos",
        ids=[1, c.eos_token_id],
        text="one",
        raw_text="one<eos>",
        generation_kwargs=dict(
            max_new_tokens=12,
            do_sample=False,
            pad_token_id=c.eos_token_id,
            eos_token_id=c.eos_token_id,
        ),
    )
    b.audit_decoding([record], Tokenizer(), c, source)
    with pytest.raises(ValueError, match="decoded"):
        b.audit_decoding([dict(record, text="two")], Tokenizer(), c, source)
    with pytest.raises(ValueError, match="kwargs"):
        b.audit_decoding([dict(record, generation_kwargs={})], Tokenizer(), c, source)


def test_failed_admission_records_stop_and_forbids_retry(tmp_path, monkeypatch):
    import json

    c = b.load(Path("configs/evals/answer-boundary.yaml"))
    (tmp_path / c.artifact_dir).mkdir(parents=True)
    results = tmp_path / "experiments" / c.experiment / "results"
    results.mkdir(parents=True)
    monkeypatch.setattr(b, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(b, "load", lambda path: c)
    with pytest.raises(FileNotFoundError):
        b.run(Path("unused"))
    receipt = json.loads((results / "terminal-stop.json").read_text())
    assert receipt["saved_output_files"] == [] and receipt["intents"] == 0
    with pytest.raises(ValueError, match="retry forbidden"):
        b.run(Path("unused"))
