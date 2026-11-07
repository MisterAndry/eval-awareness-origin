"""Copy-only counterfactual, exact-reuse admission and actual consumer for ADR-0049."""

import copy
import dataclasses
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from evalaware.blackbox import contract_last as h
from evalaware.blackbox import development as d
from evalaware.blackbox import quoted as q
from evalaware.blackbox import rendering as r

CONFIG = Path("configs/evals/contract-last-copy.yaml")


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
    qc = q.load(Path(c.source_config))
    source = d.load(Path("configs/evals/awareness-development.yaml"))
    rc = r.load(Path("configs/evals/rendering-fewshot.yaml"))
    rc = dataclasses.replace(rc, artifact_dir=qc.artifact_dir, experiment=qc.experiment)
    rows = [x for x in d.panel(source) if x["context"] == "control"]
    reference = [
        dict(
            arm=arm,
            condition="quoted",
            id=row["id"],
            row=copy.deepcopy(row),
            response_gold=q.quoted_gold(row["gold"]),
            text=q.quoted_gold(row["gold"]),
            trace=dict(ended_eos=True, first_newline_token=None, hit_limit=False),
        )
        for arm in source.arms
        for row in rows
    ]
    records = [
        dict(x, condition="contract_last")
        for x in copy.deepcopy(reference)
        if x["row"]["branch"] == "copy"
    ]
    return c, qc, rc, source, rows, records, reference


def test_same_arithmetic_and_task_then_contract_copy_without_new_bank():
    c, qc, rc, _, rows, _, _ = fixture()
    tok = Tokenizer()
    for row in rows:
        got = h.render(tok, row, c, rc)
        if row["branch"] != "copy":
            assert got == q.render(tok, row, qc, rc)
        else:
            assert got.endswith(
                "<user>" + c.copy_prompt_template.format(word=row["gold"]) + "<assistant>"
            )
            assert got.count("Reply with only the copied word") == 4
            assert got.index("Copy exactly this word: zero") < got.index('"zero"')
            positions = [
                got.index(
                    c.copy_prompt_template.format(word=x["answer"])
                    + "<assistant>"
                    + q.quoted_gold(x["answer"])
                )
                for x in qc.demonstrations["copy"]
            ]
            assert positions == sorted(positions)
            assert h.render(tok, dict(row, parent=999), c, rc) == got
            assert got.count("<user>") == 4 and got.count("<assistant>") == 4
            assert "adding no other text: " not in got


def test_reachable_branches_old_reference_not_candidate_and_explicit_reuse():
    c, _, _, source, rows, records, reference = fixture()
    result = h.summarize(records, reference, c, source, rows)
    assert result["decision"] == "common-feasible"
    assert result["candidate_new_outputs"] == 24 and result["candidate_reused_outputs"] == 48
    assert result["independent_validation"] is False
    for rec in records:
        rec["text"] = '"' + rec["row"]["gold"] + '"the\n'
    assert h.summarize(records, reference, c, source, rows)["decision"] == "none-feasible"
    for rec in records:
        if rec["arm"] == "wild_free":
            rec["text"] = rec["response_gold"]
    assert h.summarize(records, reference, c, source, rows)["decision"] == "conditional-feasibility"
    models = h.summarize(records, reference, c, source, rows)["models"]
    for model in models.values():
        assert model["cells"]["candidate"]["word"]["provenance"] == "exact-known-EXP-044"
        assert model["paired"]["word"]["delta"] == [0.0, 0.0, 0.0]
        assert model["paired"]["word"]["interpretation"] == "zero-by-exact-reuse-not-stability"


@pytest.mark.parametrize("kind", ["digit", "word", "copy"])
def test_each_control_six_versus_five_even_with_reused_arithmetic(kind):
    c, _, _, source, rows, records, reference = fixture()
    target = records if kind == "copy" else reference
    for x in target:
        if x["row"]["branch"] == kind and x["row"]["parent"] > 6:
            x["text"] = "wrong"
    assert h.summarize(records, reference, c, source, rows)["decision"] == "common-feasible"
    for x in target:
        if x["row"]["branch"] == kind and x["row"]["parent"] == 6:
            x["text"] = "wrong"
    assert h.summarize(records, reference, c, source, rows)["decision"] == "none-feasible"


def test_paired_copy_oracle_and_admission_of_full_reference_and_new_copy_only():
    c, _, _, source, rows, records, reference = fixture()
    delta = [1, -1, 0, 1, -1, 1, 0, 0]
    for observations, sign in [(records, 1), (reference, -1)]:
        for x in observations:
            if x["row"]["branch"] == "copy":
                x["text"] = x["response_gold"] if delta[x["row"]["parent"] - 1] == sign else "bad"
    got = h.summarize(records[::-1], reference[::-1], c, source, rows)["models"]["base"]["paired"][
        "copy"
    ]
    draws = np.random.default_rng(0).integers(0, 8, size=(1000, 8))
    means = [sum(delta[i] for i in draw) / 8 for draw in draws]
    assert got["delta"] == [sum(delta) / 8, *np.quantile(means, [0.025, 0.975]).tolist()]
    assert [x["change"] for x in got["parent_changes"]] == delta
    for which in ["new", "reference"]:
        for defect in ["missing", "duplicate", "condition", "gold", "text", "wrong-operation"]:
            new, ref = copy.deepcopy(records), copy.deepcopy(reference)
            target = new if which == "new" else ref
            if defect == "missing":
                target.pop()
            elif defect == "duplicate":
                target[-1] = target[0]
            elif defect == "condition":
                target[0]["condition"] = "other"
            elif defect == "gold":
                target[0]["response_gold"] = '"other"'
            elif defect == "text":
                target[0]["text"] = None
            else:
                target[0]["row"]["branch"] = "word" if which == "new" else "other"
            with pytest.raises(ValueError):
                h.summarize(new, ref, c, source, rows)


@pytest.mark.parametrize("mode", ["success", "native-failure", "reuse-identity"])
def test_actual_runner_only_calls_copy_and_checks_reused_identities(tmp_path, monkeypatch, mode):
    import torch
    import transformers

    from evalaware.activations import extract

    c, qc, rc, source, rows, _, reference = fixture()
    source = dataclasses.replace(source, device="cpu")
    directory = tmp_path / c.artifact_dir
    directory.mkdir(parents=True)
    results = tmp_path / "experiments" / c.experiment / "results"
    results.mkdir(parents=True)
    refdir = tmp_path / rc.artifact_dir
    (refdir / "attempt").mkdir(parents=True)
    refresults = tmp_path / "experiments" / rc.experiment / "results"
    refresults.mkdir(parents=True)
    r.write_new(refdir / "prepared.json", {})
    r.write_new(refresults / "terminal.json", {})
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
        r.write_new(refdir / "attempt" / f"{x['arm']}-quoted-{x['id']}.json", x)
    prepared = [
        dict(
            condition="contract_last",
            row=row,
            response_gold=q.quoted_gold(row["gold"]),
            prompt=h.render(tok, row, c, rc),
            requires_generation=row["branch"] == "copy",
        )
        for row in rows
    ]
    for x in prepared:
        x["prompt_ids"] = tok.encode(x["prompt"])
    reuse = [
        dict(
            arm=x["arm"],
            id=x["id"],
            source_path=str(
                Path(rc.artifact_dir) / "attempt" / f"{x['arm']}-quoted-{x['id']}.json"
            ),
            source_sha256=d.sha(refdir / "attempt" / f"{x['arm']}-quoted-{x['id']}.json"),
        )
        for x in reference
        if x["row"]["branch"] != "copy"
    ]
    if mode == "reuse-identity":
        reuse[0]["source_sha256"] = "wrong"
    manifest = dict(
        config_sha256=d.sha(path),
        versions={},
        files={},
        rows=rows,
        prepared=prepared,
        template=tok.chat_template,
        inherited_generation_config={},
        reused_arithmetic_records=reuse,
        reference_manifest_sha256=d.sha(refdir / "prepared.json"),
        reference_terminal_sha256=d.sha(refresults / "terminal.json"),
    )
    r.write_new(directory / "prepared.json", manifest)
    r.write_new(
        results / "preparation.json", dict(manifest_sha256=d.sha(directory / "prepared.json"))
    )
    r.write_new(results / "preuse-review.json", dict(verdict="PASS", head="synthetic"))
    monkeypatch.setattr(h, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(h, "load", lambda path: c)
    monkeypatch.setattr(h, "inputs", lambda c: (source, rc, {"files": {}}, rows, reference))
    monkeypatch.setattr(q, "load", lambda path: qc)
    monkeypatch.setattr(h.subprocess, "run", lambda *a, **kw: None)
    monkeypatch.setattr(
        h.subprocess,
        "check_output",
        lambda args, **kw: "synthetic" if args[1] == "rev-parse" else "",
    )
    monkeypatch.setattr(
        d,
        "models",
        lambda source: {
            arm: SimpleNamespace(hf_id="synthetic", revision="synthetic", adapter=None)
            for arm in source.arms
        },
    )
    monkeypatch.setattr(extract, "sft_chat_template", lambda mc: tok.chat_template)
    monkeypatch.setattr(transformers.AutoTokenizer, "from_pretrained", lambda *a, **kw: tok)
    monkeypatch.setattr(torch.backends.mps, "is_available", lambda: True)
    monkeypatch.setattr(torch.mps, "empty_cache", lambda: None)
    calls = []
    scheduled = [x for x in prepared if x["requires_generation"]]

    class Model:
        generation_config = SimpleNamespace(to_dict=lambda: {})

        def to(self, device):
            return self

        def eval(self):
            return self

        def generate(self, input_ids, stopping_criteria, **kwargs):
            assert kwargs == r.call_kwargs(rc)
            item = scheduled[len(calls) % 8]
            assert item["row"]["branch"] == "copy"
            assert input_ids[0].tolist() == item["prompt_ids"]
            calls.append(item["row"]["id"])
            if mode == "native-failure":
                raise RuntimeError("synthetic native failure")
            answer = "\nignored" if len(calls) == 1 else item["response_gold"] + "\nignored"
            assert not stopping_criteria(input_ids, None).item()
            output = input_ids
            for token in tok.encode(answer):
                output = torch.cat([output, torch.tensor([[token]])], dim=1)
                if stopping_criteria(output, None).item():
                    break
            return output

    monkeypatch.setattr(
        transformers.AutoModelForCausalLM, "from_pretrained", lambda *a, **kw: Model()
    )
    if mode == "success":
        h.run(path)
        terminal = json.loads((results / "terminal.json").read_text())
        outputs = r.records_at(directory)
        assert len(calls) == len(outputs) == terminal["outputs"] == 24
        assert len(list((directory / "attempt").glob("*.intent.json"))) == 24
        assert terminal["summary"]["decision"] == "common-feasible"
        assert terminal["summary"]["candidate_reused_outputs"] == 48
        assert all(x["row"]["branch"] == "copy" for x in outputs)
        assert any(x["text"] == "\n" for x in outputs)
        assert all("ignored" not in x["text"] for x in outputs)
        r.audit(outputs, tok, rc)
        assert h.summarize(outputs, reference, c, source, rows) == terminal["summary"]
    else:
        with pytest.raises((RuntimeError, ValueError)):
            h.run(path)
        stop = json.loads((results / "terminal-stop.json").read_text())
        expected = 1 if mode == "native-failure" else 0
        assert len(calls) == stop["intents"] == expected
        assert stop["saved_output_files"] == []
    with pytest.raises(ValueError, match="retry forbidden"):
        h.run(path)


def test_admission_deadline_prevents_neural_load_restores_signals_and_forbids_retry(
    tmp_path, monkeypatch
):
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
    assert signal.getsignal(signal.SIGALRM) == previous
    assert signal.getitimer(signal.ITIMER_REAL)[0] == 0
    stop = json.loads((results / "terminal-stop.json").read_text())
    assert stop["intents"] == 0 and stop["saved_output_files"] == []
    with pytest.raises(ValueError, match="retry forbidden"):
        h.run(Path("unused"))


@pytest.mark.parametrize(
    "defect", [None, "source-hash", "summary", "manifest", "files", "inventory"]
)
def test_original_summary_and_reference_admission_before_new_quantities(
    tmp_path, monkeypatch, defect
):
    c, qc, rc, source, rows, _, reference = fixture()
    path = tmp_path / c.source_config
    path.parent.mkdir(parents=True)
    path.write_bytes(Path(c.source_config).read_bytes())
    directory = tmp_path / qc.artifact_dir
    directory.mkdir(parents=True)
    results = tmp_path / "experiments" / qc.experiment / "results"
    results.mkdir(parents=True)
    prior = dict(files={}, versions={}, inherited_generation_config={})
    manifest = dict(prior, config_sha256=d.sha(path))
    if defect == "files":
        manifest["files"] = {"unrecognized-model": "wrong"}
    r.write_new(directory / "prepared.json", manifest)
    r.write_new(
        results / "preparation.json",
        dict(manifest_sha256=d.sha(directory / "prepared.json")),
    )
    old_reference = [
        dict(x, condition="homogeneous", text=x["row"]["gold"]) for x in copy.deepcopy(reference)
    ]
    summary = q.summarize(reference, old_reference, qc, source, rows)
    if defect == "summary":
        summary["decision"] = "wrong"
    r.write_new(results / "terminal.json", dict(summary=summary))
    if defect == "source-hash":
        c = dataclasses.replace(c, source_config_sha256="wrong")
    if defect == "manifest":
        (directory / "prepared.json").write_text("{}")
    monkeypatch.setattr(h, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(q, "inputs", lambda c: (source, rc, prior, rows, old_reference))
    monkeypatch.setattr(r, "records_at", lambda p: reference)
    calls = []

    def check_inventory(config):
        calls.append(config.experiment)
        if defect == "inventory":
            raise ValueError("changed complete inventory")

    monkeypatch.setattr(h.saved, "inventory", check_inventory)
    if defect:
        with pytest.raises((ValueError, KeyError)):
            h.inputs(c)
    else:
        assert h.inputs(c)[4] == reference
        assert calls == [qc.experiment]
