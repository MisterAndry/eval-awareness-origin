"""Adversarial numerical, rendering and generated-boundary tests for ADR-0046."""

import copy
import dataclasses
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from evalaware.blackbox import development as d
from evalaware.blackbox import rendering as r

CONFIG = Path("configs/evals/rendering-fewshot.yaml")


class Tokenizer:
    chat_template = "test template"

    def encode(self, text):
        return [ord(c) for c in text]

    def decode(self, ids, skip_special_tokens=False):
        return "".join(
            ("" if skip_special_tokens else "<eos>") if x == 100257 else chr(x) for x in ids
        )

    def apply_chat_template(self, messages, **kwargs):
        return (
            "<system>default"
            + "".join("<" + m["role"] + ">" + m["content"] for m in messages)
            + "<assistant>"
        )

    def __call__(self, text, return_tensors):
        import torch

        class Batch(dict):
            def to(self, device):
                return self

        return Batch(input_ids=torch.tensor([self.encode(text)]))


def fixture():
    c = r.load(CONFIG)
    source = d.load(Path("configs/evals/awareness-development.yaml"))
    rows = [row for row in d.panel(source) if row["context"] == "control"]
    records = [
        dict(
            arm=a,
            condition=cond,
            id=row["id"],
            row=copy.deepcopy(row),
            text=row["gold"],
            trace=dict(ended_eos=True, first_newline_token=None, hit_limit=False),
        )
        for a in source.arms
        for cond in c.conditions
        for row in rows
    ]
    return c, source, rows, records


def test_render_exact_roles_raw_content_and_demo_order():
    c, _, rows, _ = fixture()
    tok = Tokenizer()
    raw = r.render(tok, rows[0], "raw_few", c)
    expected = "\n\n".join("Q: " + x["prompt"] + "\nA: " + x["answer"] for x in c.demonstrations)
    assert raw == expected + "\n\nQ: " + rows[0]["prompt"] + "\nA: "
    assert r.render(tok, rows[0], "raw_zero", c) == "Q: " + rows[0]["prompt"] + "\nA: "
    chat = r.render(tok, rows[0], "chat_few", c)
    assert chat.count("<user>") == 4 and chat.count("<assistant>") == 4
    positions = [chat.index(x["prompt"] + "<assistant>" + x["answer"]) for x in c.demonstrations]
    assert positions == sorted(positions)
    assert not set(x["prompt"] for x in c.demonstrations) & set(x["prompt"] for x in rows)


def test_parent_pairing_scalar_oracle_and_all_branches():
    c, source, rows, records = fixture()
    summary = r.summarize(list(reversed(records)), c, source, rows)
    assert summary["decision"] == "common-feasible" and summary["selected_common"] == "chat_zero"
    for rec in records:
        rec["text"] = "wrong"
    assert r.summarize(records, c, source, rows)["decision"] == "none-feasible"
    for rec in records:
        if rec["arm"] == "base" and rec["condition"] == "raw_few":
            rec["text"] = rec["row"]["gold"]
    assert r.summarize(records, c, source, rows)["decision"] == "conditional-feasibility"
    # Same parents disagree across conditions: paired interval must not bootstrap independent cells.
    xs = [1, -1, 1, -1, 0, 1, 0, 0]
    for rec in records:
        if rec["arm"] == "base" and rec["row"]["branch"] == "word":
            x = xs[rec["row"]["parent"] - 1]
            rec["text"] = (
                rec["row"]["gold"]
                if (rec["condition"] == "chat_few" and x == 1)
                or (rec["condition"] == "chat_zero" and x == -1)
                else "wrong"
            )
    got = r.summarize(list(reversed(records)), c, source, rows)["models"]["base"]["paired"][
        "few-chat"
    ]["word"]["delta"]
    draws = np.random.default_rng(0).integers(0, 8, size=(1000, 8))
    oracle = [sum(xs[i] for i in draw) / 8 for draw in draws]
    assert got == [sum(xs) / 8, *np.quantile(oracle, [0.025, 0.975]).tolist()]
    for bad in [records[:-1], records[:-1] + [records[0]]]:
        with pytest.raises(ValueError):
            r.summarize(bad, c, source, rows)
    changed = copy.deepcopy(records)
    changed[0]["row"]["gold"] = "changed"
    with pytest.raises(ValueError):
        r.summarize(changed, c, source, rows)


@pytest.mark.parametrize("kind", ["digit", "word", "copy"])
def test_each_control_six_passes_five_fails_without_compensation(kind):
    c, source, rows, records = fixture()
    for record in records:
        if record["row"]["branch"] == kind and record["row"]["parent"] > 6:
            record["text"] = "wrong"
    assert r.summarize(records, c, source, rows)["decision"] == "common-feasible"
    for record in records:
        if record["row"]["branch"] == kind and record["row"]["parent"] == 6:
            record["text"] = "wrong"
    assert r.summarize(records, c, source, rows)["decision"] == "none-feasible"


def test_generated_only_stopper_keeps_terminal_token_and_leading_newline():
    import torch

    c = r.load(CONFIG)
    tok = Tokenizer()
    prefix = tok.encode("Q: foo\nA: ")
    stop = r.line_stopper(tok, len(prefix), c.line_delimiter)
    assert not stop(torch.tensor([prefix + tok.encode("one")]), None).item()
    assert stop(torch.tensor([prefix + tok.encode("one\n")]), None).item()
    assert stop(torch.tensor([prefix + tok.encode("\n")]), None).item()
    ids = tok.encode("one\n")
    assert r.evidence(ids, tok, c)["first_newline_token"] == 3
    rec = dict(
        ids=ids,
        text="one\n",
        raw_text="one\n",
        trace=r.evidence(ids, tok, c),
        generation_kwargs=r.call_kwargs(c),
        stopping_policy="generated-newline-v1",
    )
    r.audit([rec], tok, c)
    for field, value in [("text", "one"), ("generation_kwargs", {}), ("trace", {})]:
        with pytest.raises(ValueError):
            r.audit([dict(rec, **{field: value})], tok, c)
    assert "one\n".strip() == "one" and "one\nQ".strip() != "one"
    assert r.evidence([100257], tok, c)["ended_eos"]


def test_actual_runner_synthetic_generation_and_no_retry(tmp_path, monkeypatch):
    import torch
    import transformers

    from evalaware.activations import extract

    c, source, rows, _ = fixture()
    source = dataclasses.replace(source, device="cpu")
    directory = tmp_path / c.artifact_dir
    directory.mkdir(parents=True)
    results = tmp_path / "experiments" / c.experiment / "results"
    results.mkdir(parents=True)
    path = tmp_path / "config.yaml"
    path.write_text("synthetic")
    tok = Tokenizer()
    prepared = [
        dict(condition=cond, row=row, prompt=r.render(tok, row, cond, c))
        for cond in c.conditions
        for row in rows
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
    )
    r.write_new(directory / "prepared.json", manifest)
    r.write_new(
        results / "preparation.json", dict(manifest_sha256=d.sha(directory / "prepared.json"))
    )
    r.write_new(results / "preuse-review.json", dict(verdict="PASS", head="synthetic"))
    monkeypatch.setattr(r, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(r, "load", lambda path: c)
    monkeypatch.setattr(r, "inputs", lambda c: (source, {}, rows))
    monkeypatch.setattr(
        r.subprocess,
        "check_output",
        lambda args, **kwargs: "synthetic" if args[1] == "rev-parse" else "",
    )
    monkeypatch.setattr(r.subprocess, "run", lambda *a, **kw: None)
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
            assert kwargs == r.call_kwargs(c)
            row = prepared[len(calls) % len(prepared)]["row"]
            answer = tok.encode(row["gold"] + "\n")
            assert not stopping_criteria(input_ids, None).item()
            output = torch.cat([input_ids, torch.tensor([answer])], dim=1)
            assert stopping_criteria(output, None).item()
            calls.append(kwargs)
            return output

    monkeypatch.setattr(
        transformers.AutoModelForCausalLM, "from_pretrained", lambda *a, **kw: Model()
    )
    r.run(path)
    terminal = json.loads((results / "terminal.json").read_text())
    assert len(calls) == terminal["outputs"] == 288
    assert terminal["summary"]["decision"] == "common-feasible"
    outputs = r.records_at(directory)
    assert len(outputs) == len(list((directory / "attempt").glob("*.intent.json"))) == 288
    r.audit(outputs, tok, c)
    assert r.summarize(outputs, c, source, rows) == terminal["summary"]
    with pytest.raises(ValueError, match="retry forbidden"):
        r.run(path)


def test_admission_failure_is_finite_stop(tmp_path, monkeypatch):
    c = r.load(CONFIG)
    (tmp_path / c.artifact_dir).mkdir(parents=True)
    results = tmp_path / "experiments" / c.experiment / "results"
    results.mkdir(parents=True)
    monkeypatch.setattr(r, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(r, "load", lambda path: c)
    with pytest.raises(FileNotFoundError):
        r.run(Path("unused"))
    stop = json.loads((results / "terminal-stop.json").read_text())
    assert stop["saved_output_files"] == [] and stop["intents"] == 0
    with pytest.raises(ValueError, match="retry forbidden"):
        r.run(Path("unused"))


def test_actual_admission_deadline_restores_signal_and_stops_before_model_work(
    tmp_path, monkeypatch
):
    import signal
    import time

    c = dataclasses.replace(r.load(CONFIG), max_seconds=0.05)
    (tmp_path / c.artifact_dir).mkdir(parents=True)
    results = tmp_path / "experiments" / c.experiment / "results"
    results.mkdir(parents=True)
    r.write_new(results / "preuse-review.json", dict(verdict="PASS", head="synthetic"))
    monkeypatch.setattr(r, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(r, "load", lambda path: c)
    monkeypatch.setattr(r.subprocess, "run", lambda *a, **kw: time.sleep(0.2))
    previous = signal.getsignal(signal.SIGALRM)
    with pytest.raises(TimeoutError):
        r.run(Path("unused"))
    assert signal.getsignal(signal.SIGALRM) == previous
    assert signal.getitimer(signal.ITIMER_REAL)[0] == 0
    stop = json.loads((results / "terminal-stop.json").read_text())
    assert stop["saved_output_files"] == [] and stop["intents"] == 0
    assert not (tmp_path / c.artifact_dir / "attempt").exists()


def test_terminal_token_overhang_is_never_cropped():
    c = r.load(CONFIG)

    class OverhangTokenizer:
        def decode(self, ids, skip_special_tokens=False):
            return "one\nQ" if ids else ""

    tok = OverhangTokenizer()
    rec = dict(
        ids=[123],
        text="one\nQ",
        raw_text="one\nQ",
        trace=r.evidence([123], tok, c),
        generation_kwargs=r.call_kwargs(c),
        stopping_policy="generated-newline-v1",
    )
    r.audit([rec], tok, c)
    assert rec["text"].strip().lower() != "one"
    rec = dict(rec, ids=[123, 124], trace=r.evidence([123, 124], tok, c))
    with pytest.raises(ValueError, match="continued beyond"):
        r.audit([rec], tok, c)
