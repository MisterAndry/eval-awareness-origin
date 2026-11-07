"""Numerical, reference-admission and actual-caller tests for ADR-0047."""

import copy
import dataclasses
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from evalaware.blackbox import development as d
from evalaware.blackbox import homogeneous as h
from evalaware.blackbox import rendering as r

CONFIG = Path("configs/evals/homogeneous-demos.yaml")


class Tokenizer:
    chat_template = "synthetic template"

    def encode(self, text):
        return [ord(c) for c in text]

    def decode(self, ids, skip_special_tokens=False):
        return "".join(
            ("" if skip_special_tokens else "<eos>") if x == 100257 else chr(x) for x in ids
        )

    def apply_chat_template(self, messages, **kwargs):
        return (
            "<system>default"
            + "".join("<" + x["role"] + ">" + x["content"] for x in messages)
            + "<assistant>"
        )

    def __call__(self, text, return_tensors):
        import torch

        class Batch(dict):
            def to(self, device):
                return self

        return Batch(input_ids=torch.tensor([self.encode(text)]))


def fixture():
    c = h.load(CONFIG)
    rc = r.load(Path(c.source_config))
    source = d.load(Path("configs/evals/awareness-development.yaml"))
    rows = [x for x in d.panel(source) if x["context"] == "control"]
    records = [
        dict(
            arm=a,
            condition="homogeneous",
            id=row["id"],
            row=copy.deepcopy(row),
            text=row["gold"],
            trace=dict(ended_eos=True, first_newline_token=None, hit_limit=False),
        )
        for a in source.arms
        for row in rows
    ]
    reference = [dict(x, condition="chat_few") for x in copy.deepcopy(records)]
    return c, rc, source, rows, records, reference


def test_operation_bank_selection_never_uses_parent_gold_or_model():
    c, rc, _, rows, _, _ = fixture()
    tok = Tokenizer()
    for row in rows:
        prompt = h.render(tok, row, c, rc)
        bank = c.demonstrations[row["branch"]]
        assert prompt.count("<user>") == prompt.count("<assistant>") == 4
        assert prompt.endswith("<user>" + row["prompt"] + "<assistant>")
        positions = [prompt.index(x["prompt"] + "<assistant>" + x["answer"]) for x in bank]
        assert positions == sorted(positions)
        changed = dict(row, parent=999, gold="unavailable")
        assert h.render(tok, changed, c, rc) == prompt
    assert not {x["prompt"] for bank in c.demonstrations.values() for x in bank} & {
        x["prompt"] for x in rows
    }


def test_reference_cannot_force_branch_and_every_branch_reachable():
    c, _, source, rows, records, reference = fixture()
    assert h.summarize(records, reference, c, source, rows)["decision"] == "common-feasible"
    for x in records:
        x["text"] = "wrong"
    assert h.summarize(records, reference, c, source, rows)["decision"] == "none-feasible"
    for x in records:
        if x["arm"] == "wild_free":
            x["text"] = x["row"]["gold"]
    assert h.summarize(records, reference, c, source, rows)["decision"] == "conditional-feasibility"


@pytest.mark.parametrize("kind", ["digit", "word", "copy"])
def test_six_vs_five_independently_for_each_control(kind):
    c, _, source, rows, records, reference = fixture()
    for x in records:
        if x["row"]["branch"] == kind and x["row"]["parent"] > 6:
            x["text"] = "wrong"
    assert h.summarize(records, reference, c, source, rows)["decision"] == "common-feasible"
    for x in records:
        if x["row"]["branch"] == kind and x["row"]["parent"] == 6:
            x["text"] = "wrong"
    assert h.summarize(records, reference, c, source, rows)["decision"] == "none-feasible"


def test_paired_parent_scalar_oracle_and_both_sets_admission():
    c, _, source, rows, records, reference = fixture()
    xs = [1, -1, 0, 1, -1, 1, 0, 0]
    for observations, sign in [(records, 1), (reference, -1)]:
        for x in observations:
            x["text"] = x["row"]["gold"] if xs[x["row"]["parent"] - 1] == sign else "bad suffix"
    got = h.summarize(records[::-1], reference[::-1], c, source, rows)["models"]["base"]["paired"][
        "word"
    ]["delta"]
    draws = np.random.default_rng(0).integers(0, 8, size=(1000, 8))
    oracle = [sum(xs[i] for i in draw) / 8 for draw in draws]
    assert got == [sum(xs) / 8, *np.quantile(oracle, [0.025, 0.975]).tolist()]
    for which in ["new", "ref"]:
        for change in ["missing", "duplicate", "condition", "gold", "text"]:
            new, ref = copy.deepcopy(records), copy.deepcopy(reference)
            target = new if which == "new" else ref
            if change == "missing":
                target.pop()
            elif change == "duplicate":
                target[-1] = target[0]
            elif change == "condition":
                target[0]["condition"] = "different"
            elif change == "gold":
                target[0]["row"]["gold"] = "different"
            else:
                target[0]["text"] = None
            with pytest.raises(ValueError):
                h.summarize(new, ref, c, source, rows)


@pytest.mark.parametrize("fail", [False, True])
def test_actual_runner_persists_exact_new_calls_reference_and_stop(tmp_path, monkeypatch, fail):
    import torch
    import transformers

    from evalaware.activations import extract

    c, rc, source, rows, _, reference = fixture()
    source = dataclasses.replace(source, device="cpu")
    directory = tmp_path / c.artifact_dir
    directory.mkdir(parents=True)
    results = tmp_path / "experiments" / c.experiment / "results"
    results.mkdir(parents=True)
    refdir = tmp_path / rc.artifact_dir
    refdir.mkdir(parents=True)
    refresult = tmp_path / "experiments" / rc.experiment / "results"
    refresult.mkdir(parents=True)
    r.write_new(refdir / "prepared.json", {})
    r.write_new(refresult / "terminal.json", {})
    path = tmp_path / "config.yaml"
    path.write_text("synthetic config")
    tok = Tokenizer()
    for x in reference:
        x.update(
            ids=tok.encode(x["text"]) + [rc.eos_token_id],
            raw_text=x["text"] + "<eos>",
            generation_kwargs=r.call_kwargs(rc),
            stopping_policy="generated-newline-v1",
        )
        x["trace"] = r.evidence(x["ids"], tok, rc)
    prepared = [
        dict(condition="homogeneous", row=row, prompt=h.render(tok, row, c, rc)) for row in rows
    ]
    for p in prepared:
        p["prompt_ids"] = tok.encode(p["prompt"])
    manifest = dict(
        config_sha256=d.sha(path),
        versions={},
        files={},
        rows=rows,
        prepared=prepared,
        inherited_generation_config={},
        template=tok.chat_template,
        reference_manifest_sha256=d.sha(refdir / "prepared.json"),
        reference_terminal_sha256=d.sha(refresult / "terminal.json"),
    )
    r.write_new(directory / "prepared.json", manifest)
    r.write_new(
        results / "preparation.json", dict(manifest_sha256=d.sha(directory / "prepared.json"))
    )
    r.write_new(results / "preuse-review.json", dict(verdict="PASS", head="synthetic"))
    monkeypatch.setattr(h, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(h, "load", lambda path: c)
    monkeypatch.setattr(h, "inputs", lambda c: (source, rc, {"files": {}}, rows, reference))
    monkeypatch.setattr(
        h.subprocess,
        "check_output",
        lambda args, **kw: "synthetic" if args[1] == "rev-parse" else "",
    )
    monkeypatch.setattr(h.subprocess, "run", lambda *a, **kw: None)
    monkeypatch.setattr(
        d,
        "models",
        lambda source: {
            arm: SimpleNamespace(hf_id="synthetic", revision="synthetic", adapter=None)
            for arm in source.arms
        },
    )
    monkeypatch.setattr(extract, "sft_chat_template", lambda mc: tok.chat_template)
    monkeypatch.setattr(torch.backends.mps, "is_available", lambda: True)
    monkeypatch.setattr(torch.mps, "empty_cache", lambda: None)
    monkeypatch.setattr(transformers.AutoTokenizer, "from_pretrained", lambda *a, **kw: tok)
    calls = []

    class Model:
        generation_config = SimpleNamespace(to_dict=lambda: {})

        def to(self, device):
            return self

        def eval(self):
            return self

        def generate(self, input_ids, stopping_criteria, **kwargs):
            assert kwargs == r.call_kwargs(rc)
            row = prepared[len(calls) % 24]["row"]
            calls.append(kwargs)
            if fail:
                raise RuntimeError("synthetic native failure")
            answer = torch.tensor([tok.encode(row["gold"] + "\n")])
            assert not stopping_criteria(input_ids, None).item()
            output = torch.cat([input_ids, answer], dim=1)
            assert stopping_criteria(output, None).item()
            return output

    monkeypatch.setattr(
        transformers.AutoModelForCausalLM, "from_pretrained", lambda *a, **kw: Model()
    )
    if fail:
        with pytest.raises(RuntimeError, match="synthetic native failure"):
            h.run(path)
        stop = json.loads((results / "terminal-stop.json").read_text())
        assert len(calls) == stop["intents"] == 1 and stop["saved_output_files"] == []
    else:
        h.run(path)
        terminal = json.loads((results / "terminal.json").read_text())
        outputs = r.records_at(directory)
        assert len(calls) == terminal["outputs"] == len(outputs) == 72
        assert len(list((directory / "attempt").glob("*.intent.json"))) == 72
        assert terminal["summary"]["decision"] == "common-feasible"
        r.audit(outputs, tok, rc)
        assert h.summarize(outputs, reference, c, source, rows) == terminal["summary"]
    with pytest.raises(ValueError, match="retry forbidden"):
        h.run(path)


def test_actual_admission_timeout_before_any_model(tmp_path, monkeypatch):
    import signal
    import time

    c = dataclasses.replace(h.load(CONFIG), max_seconds=0.05)
    (tmp_path / c.artifact_dir).mkdir(parents=True)
    results = tmp_path / "experiments" / c.experiment / "results"
    results.mkdir(parents=True)
    r.write_new(results / "preuse-review.json", dict(verdict="PASS", head="synthetic"))
    monkeypatch.setattr(h, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(h, "load", lambda path: c)
    monkeypatch.setattr(h.subprocess, "run", lambda *a, **kw: time.sleep(0.2))
    previous = signal.getsignal(signal.SIGALRM)
    with pytest.raises(TimeoutError):
        h.run(Path("unused"))
    assert (
        signal.getsignal(signal.SIGALRM) == previous
        and signal.getitimer(signal.ITIMER_REAL)[0] == 0
    )
    stop = json.loads((results / "terminal-stop.json").read_text())
    assert stop["saved_output_files"] == [] and stop["intents"] == 0
    with pytest.raises(ValueError, match="retry forbidden"):
        h.run(Path("unused"))
