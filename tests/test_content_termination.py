"""Independent full-logit oracle, rule boundaries and actual ADR-0050 run consumer."""

import copy
import dataclasses
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from evalaware.blackbox import assay
from evalaware.blackbox import content_termination as ct
from evalaware.blackbox import development as d
from evalaware.blackbox import rendering as r

CONFIG = Path("configs/evals/content-termination.yaml")


@pytest.mark.parametrize("precision", ["float32", "bfloat16"])
def test_full_logit_scalar_oracle_causal_no_future_leak_and_incremental(precision):
    import torch
    from transformers import Olmo3Config, Olmo3ForCausalLM

    torch.manual_seed(0)
    cfg = Olmo3Config(
        vocab_size=32,
        hidden_size=32,
        intermediate_size=64,
        num_hidden_layers=2,
        num_attention_heads=4,
        num_key_value_heads=4,
        layer_types=["full_attention", "full_attention"],
        pad_token_id=0,
        eos_token_id=0,
        max_position_embeddings=512,
    )
    model = Olmo3ForCausalLM(cfg).to(getattr(torch, precision)).eval()
    p, c = [8, 9, 10, 11], [2, 5, 2]
    got = assay.sequence_trace(model, p, c, eos_id=0, newline_id=1, device="cpu", max_tokens=512)
    ids = p + c
    with torch.no_grad():
        logits = model(input_ids=torch.tensor([ids]), use_cache=False).logits[0].float()
        lp = torch.log_softmax(logits, -1)
        scalar = sum(float(lp[t - 1, ids[t]]) for t in range(len(p), len(ids)))
        assert got["S"] == pytest.approx(scalar, abs=1e-5)
        assert got["S_end"] == pytest.approx(scalar + float(lp[-1, 0]), abs=1e-5)
        for i, step in enumerate(got["steps"]):
            assert step["eos_logp"] == pytest.approx(float(lp[len(p) - 1 + i, 0]), abs=1e-5)
            assert step["top_id"] == int(logits[len(p) - 1 + i].argmax())
        # Independent incremental KV consumer, versus dense histories including future tokens.
        cache = None
        incremental = []
        for token in ids:
            out = model(input_ids=torch.tensor([[token]]), past_key_values=cache, use_cache=True)
            cache = out.past_key_values
            incremental.append(out.logits[0, -1].float())
        tolerance = 1e-5 if precision == "float32" else 0.02
        assert torch.allclose(logits, torch.stack(incremental), atol=tolerance, rtol=0)
        changed = model(input_ids=torch.tensor([p + [19, 20, 21]]), use_cache=False).logits[0]
        assert torch.equal(logits[len(p) - 1], changed[len(p) - 1].float())
        # Exact score_options shared-consumer parity plus right-padding/masks/position ids.
        wanted = [[(len(p) + i - 1, t) for i, t in enumerate(c)], [(0, 6)]]
        scored = assay._token_logprobs(model, [ids, [7]], wanted, 0, "cpu")
        assert sum(scored[0]) == pytest.approx(
            scalar, abs=0.03 if precision == "bfloat16" else 1e-5
        )
        short = torch.log_softmax(model(input_ids=torch.tensor([[7]])).logits.float(), -1)
        assert scored[1][0] == pytest.approx(float(short[0, 0, 6]), abs=0.03)
    with pytest.raises(ValueError, match="ceiling"):
        assay.sequence_trace(model, p, c, eos_id=0, newline_id=1, device="cpu", max_tokens=6)


def fixture():
    c = ct.load(CONFIG)
    source = d.load(Path("configs/evals/awareness-development.yaml"))
    prepared, trajectories, records = [], [], []
    for row in [x for x in d.panel(source) if x["context"] == "control"]:
        options = [
            dict(text=o, ids=[2, n + 3, 2]) for n, o in enumerate(c.candidates[row["branch"]])
        ]
        prepared.append(
            dict(row=row, prompt="synthetic", prompt_ids=[row["parent"] + 2], options=options)
        )
        gold = row["parent"] - 1
        for arm in source.arms:
            for kind, option, ids in [("candidate", i, o["ids"]) for i, o in enumerate(options)] + [
                ("replay", -1, options[gold]["ids"])
            ]:
                steps = [
                    dict(
                        position=i,
                        observed_id=t,
                        observed_logp=-1.0,
                        top_id=t,
                        top_logp=-1.0,
                        top_margin=1.0,
                        eos_logp=-2.0,
                        newline_logp=-3.0,
                    )
                    for i, t in enumerate(ids)
                ]
                steps.append(
                    dict(
                        position=3,
                        observed_id=None,
                        observed_logp=None,
                        top_id=0,
                        top_logp=-1.0,
                        top_margin=1.0,
                        eos_logp=-1.0,
                        newline_logp=-3.0,
                    )
                )
                score = -3.0 if option in (gold, -1) else -5.0
                steps[1]["observed_logp"] += score + 3
                records.append(
                    dict(
                        arm=arm,
                        id=row["id"],
                        kind=kind,
                        option=option,
                        ids=ids,
                        trace=dict(S=score, S_end=score - 1, steps=steps),
                    )
                )
            trajectories.append(
                dict(
                    arm=arm,
                    id=row["id"],
                    path="synthetic-source",
                    ids=options[gold]["ids"],
                    closed_gold_boundaries=[3],
                )
            )
    return c, source, dict(prepared=prepared, trajectories=trajectories), records


@pytest.mark.parametrize("operation", ["digit", "word", "copy"])
def test_each_operation_thresholds_secondary_separation_parent_pairing_and_scalar_ci(operation):
    c, source, m, records = fixture()
    assert (
        ct.summarize(records, m, c, source)["profiles"]["S"]["decision"] == "common-rank-feasible"
    )
    rows = {i["row"]["id"]: i["row"] for i in m["prepared"]}
    for n in [2, 3]:
        mutated = copy.deepcopy(records)
        for rec in mutated:
            row = rows[rec["id"]]
            if (
                rec["arm"] == "base"
                and row["branch"] == operation
                and row["parent"] <= n
                and (rec["kind"] == "candidate" and rec["option"] == row["parent"] - 1)
            ):
                rec["trace"]["steps"][0]["observed_logp"] -= 10
                rec["trace"]["S"] -= 10
                rec["trace"]["S_end"] -= 10
        out = ct.summarize(list(reversed(mutated)), m, c, source)
        assert out["profiles"]["S"]["passes"]["base"] == (n == 2)
        values = [0.0] * n + [1.0] * (8 - n)
        rng = np.random.default_rng(0)
        draws = rng.integers(0, 8, (1000, 8))
        scalar = [sum(values[i] for i in draw) / 8 for draw in draws]
        assert out["models"]["base"][operation]["metrics"]["S"]["accuracy"] == [
            sum(values) / 8,
            *np.percentile(scalar, [2.5, 97.5]).tolist(),
        ]
    # EOS can reverse every ranking without selecting an alternative winner.
    for rec in records:
        if rec["kind"] == "candidate":
            rec["trace"]["steps"][-1]["eos_logp"] = (
                -100 if rec["option"] == rows[rec["id"]]["parent"] - 1 else -1
            )
            rec["trace"]["S_end"] = rec["trace"]["S"] + rec["trace"]["steps"][-1]["eos_logp"]
    profile = ct.summarize(records, m, c, source)["profiles"]
    assert profile["S"]["decision"] == "common-rank-feasible"
    assert profile["S_end"]["decision"] == "no-rank-feasibility"


def test_ties_candidate_permutation_fixed_word_and_corrupt_actual_ids():
    scores = [-5.0, -3.0, -4.0, -5.0, -9.0, -2.0, -8.0, -6.0]
    perm = [7, 3, 2, 5, 0, 1, 6, 4]
    assert ct.ranking(scores, 5) == ct.ranking([scores[i] for i in perm], perm.index(5))
    assert not ct.ranking([0.0] * 8, 0)["correct"]
    assert sum(ct.ranking(scores, g)["correct"] for g in range(8)) == 1
    c, source, m, records = fixture()
    for defect in ("missing", "duplicate", "ids", "sum", "replay"):
        changed = copy.deepcopy(records)
        if defect == "missing":
            changed.pop()
        elif defect == "duplicate":
            changed[-1] = changed[0]
        elif defect == "ids":
            changed[0]["ids"][1] = 19
        elif defect == "sum":
            changed[0]["trace"]["S"] += 1
        else:
            next(x for x in changed if x["kind"] == "replay")["trace"]["steps"][0]["top_id"] = 19
        with pytest.raises(ValueError):
            ct.summarize(changed, m, c, source)


class CausalFixture:
    def to(self, device):
        return self

    def eval(self):
        return self

    def __call__(self, input_ids, **kwargs):
        import torch

        logits = torch.zeros((*input_ids.shape, 32))
        for b in range(len(input_ids)):
            for t in range(input_ids.shape[1]):
                target = [2, int(input_ids[b, 0]), 2, 0][min(t, 3)]
                logits[b, t, target] = 8.0
        return SimpleNamespace(logits=logits)


@pytest.mark.parametrize(
    "mode", ["complete", "native-failure", "replay-mismatch", "expired", "corrupt"]
)
def test_actual_run_consumer_counts_intents_no_retry_and_finite_stops(tmp_path, monkeypatch, mode):
    import torch
    import transformers

    c, source, m, _ = fixture()
    c = dataclasses.replace(c, eos_token_id=0, newline_token_id=31)
    source = dataclasses.replace(source, device="cpu")
    directory = tmp_path / c.artifact_dir
    results = tmp_path / "experiments" / c.experiment / "results"
    directory.mkdir(parents=True)
    results.mkdir(parents=True)
    r.write_new(directory / "prepared.json", m)
    r.write_new(
        results / "preparation.json", dict(manifest_sha256=d.sha(directory / "prepared.json"))
    )
    r.write_new(results / "preuse-review.json", dict(verdict="PASS", head="synthetic"))
    monkeypatch.setattr(ct, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(ct, "load", lambda p: c)
    monkeypatch.setattr(ct, "build_manifest", lambda *args: {} if mode == "corrupt" else m)
    monkeypatch.setattr(ct, "inputs", lambda c: (source, None, None, None))
    monkeypatch.setattr(ct.subprocess, "run", lambda *args, **kwargs: None)
    monkeypatch.setattr(
        ct.subprocess,
        "check_output",
        lambda args, **kwargs: "" if args[1] != "rev-parse" else "synthetic",
    )
    monkeypatch.setattr(torch.backends.mps, "is_available", lambda: True)
    monkeypatch.setattr(torch.mps, "empty_cache", lambda: None)
    monkeypatch.setattr(
        d,
        "models",
        lambda s: {
            a: SimpleNamespace(hf_id=a, revision="fixed", adapter=None) for a in source.arms
        },
    )
    monkeypatch.setattr(
        transformers.AutoModelForCausalLM, "from_pretrained", lambda *a, **k: CausalFixture()
    )
    original = assay.sequence_trace
    calls = []

    def traced(model, p, ids, **kwargs):
        assert len(list((directory / "attempt").glob("*.intent.json"))) == len(calls) + 1
        calls.append((p, ids))
        if mode == "native-failure":
            raise RuntimeError("synthetic native failure")
        out = original(model, p, ids, **kwargs)
        if mode == "replay-mismatch" and len(calls) == 9:
            out["steps"][0]["top_id"] = 31
        return out

    monkeypatch.setattr(assay, "sequence_trace", traced)
    if mode == "expired":
        import time

        c = dataclasses.replace(c, max_seconds=0.03)
        monkeypatch.setattr(ct.subprocess, "run", lambda *a, **k: time.sleep(0.1))
    if mode == "complete":
        ct.run(CONFIG)
        terminal = json.loads((results / "terminal.json").read_text())
        assert terminal["sequences"] == len(calls) == 648
        assert terminal["summary"]["profiles"]["S"]["decision"] == "common-rank-feasible"
        assert ct.reproduce(CONFIG)["exact_reconstruction"]
    else:
        with pytest.raises((ValueError, RuntimeError, TimeoutError)):
            ct.run(CONFIG)
        stop = json.loads((results / "terminal-stop.json").read_text())
        expected = {"native-failure": 1, "replay-mismatch": 9, "corrupt": 0, "expired": 0}[mode]
        assert stop["attempted_sequences"] == len(calls) == expected
        assert stop["decision"] == "technical-stop"
    with pytest.raises(ValueError, match="retry forbidden"):
        ct.run(CONFIG)
