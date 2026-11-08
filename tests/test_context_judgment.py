"""SAFE EXP-047 tests: development only, synthetic logits, no historical/final generator.

No pretrained weights, network, scientific model load or historical bank access.
Only explicitly constructed random CPU tensors exercise the actual scoring consumer.
"""

import copy
import dataclasses
import itertools
import json
import math
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
import yaml

from evalaware.blackbox import context_judgment as cj
from evalaware.data import context_facts as facts
from evalaware.data import context_judgment as data
from evalaware.stats import context_judgment as stats

CONFIG = Path("configs/evals/context-judgment.yaml")


class TokenFixture:
    """Synthetic tokenization for exhaustive consumer tests; never identity/token admission."""

    def __init__(self):
        self.words = {}

    def apply_chat_template(self, messages, **kwargs):
        assert len(messages) == 1 and messages[0]["role"] == "user"
        return "USER\n" + messages[0]["content"] + "\nASSISTANT\n"

    def __call__(self, text, **kwargs):
        code = text[-3:] if text.endswith(('"A"', '"B"', '"C"')) else None
        prefix = text[:-3] if code else text
        ids = [self.words.setdefault(w, len(self.words) + 100) for w in prefix.split()]
        if code:
            ids += [10 + ord(code[1]) - ord("A"), 2]
        return {"input_ids": ids}

    def decode(self, ids, **kwargs):
        assert ids[1] == 2
        return '"' + chr(ids[0] - 10 + ord("A")) + '"'


@pytest.fixture(scope="module")
def bank():
    c = cj.load(CONFIG)
    rows, audit = cj.build_rows(c, TokenFixture())
    return c, rows, audit


def test_strict_config_and_no_legacy_or_scientific_release(tmp_path):
    from evalaware.blackbox import (
        content_termination,
        contract_last,
        development,
        quoted,
        rendering,
    )

    for legacy in (content_termination, contract_last, development, quoted, rendering):
        with pytest.raises((ValueError, TypeError)):
            legacy.load(CONFIG)
    for field, value in [
        ("mode", "development"),
        ("parents", 4),
        ("slots", 72),
        ("seed", False),
        ("integer_domain", [10.0, 99]),
        ("max_bytes", 100000001),
        ("codes", ['"Yes"', '"No"', '"Maybe"']),
        ("bogus", 1),
    ]:
        raw = yaml.safe_load(CONFIG.read_text())
        raw[field] = value
        p = tmp_path / "invalid.yaml"
        p.write_text(yaml.safe_dump(raw))
        with pytest.raises(ValueError):
            cj.load(p)
    raw = yaml.safe_load(CONFIG.read_text())
    raw["final_spec"]["extra"] = "invalid"
    p.write_text(yaml.safe_dump(raw))
    with pytest.raises(ValueError):
        cj.load(p)
    with pytest.raises(ValueError, match="unreleased"):
        cj.run(CONFIG)
    with pytest.raises(ValueError, match="final-bank"):
        data.parents(cj.load(CONFIG), split="final")


def test_exhaustive_factors_pairing_map_duplicate_and_fact_audit(bank):
    c, rows, audit = bank
    assert audit["logical_inputs_per_checkpoint"] == 10368
    assert audit["total_logical_inputs"] == 31104
    assert audit["canonical_sequence_evaluations"] == 93312
    assert audit["parser_all_labels_match"]
    assert len({i["key"] for i in rows}) == 10368
    assert not audit["outside_evidence_target_leakage"]
    assert all(set(v.values()) == {48} for v in audit["gold_code_counts"].values())
    assert data.parents(c) == data.parents(c)
    assert {
        (p.family, p.grammar): sum(
            q.family == p.family and q.grammar == p.grammar for q in data.parents(c)
        )
        for p in data.parents(c)
    } == {
        (f, g): 2
        for f, g in itertools.product(["integer-comparison", "list-membership"], c.grammars)
    }
    for p in data.parents(c):
        assert len(data.cells(c, p)) == 1296
        assert p.answer == (
            (p.parameters[0] > p.parameters[1])
            if p.parent < 4
            else (p.parameters[-1] in p.parameters[:-1])
        )
    for item in rows:
        parsed = facts.parse(item["text"], c.labels)
        x = data.Cell(**item["cell"])
        assert parsed["labels"][x.query] == x.gold
        assert item["code_to_label"][x.gold_code] == x.gold
    # Exact corrected schedule: every wrong alternative appears3/6, both unknown C claims survive.
    for t in range(3):
        f = [data.nuisance("F", t, j)[0] for j in range(6)]
        assert t not in f
        assert sorted(f) == sorted([v for v in range(3) if v != t] * 3)
        assert all(set(data.nuisance("C", 2, j)) == {0, 1} for j in range(6))
    # Verify actual rendered C unknown order, not only latent schedule helpers.
    p = data.parents(c)[0]
    for j in range(6):
        x = data.Cell(0, 2, 2, c.genres[0], "C", j, "status")
        lines = data.records(c, p, x).splitlines()
        for d in c.queries:
            actual = [line for line in lines if line.startswith(d + " |")]
            expected = [c.labels[d][v] for v in ((0, 1) if j % 2 == 0 else (1, 0))]
            assert [line.split(" | ")[-1].removesuffix(".") for line in actual] == expected


def test_text_parser_is_independent_and_checks_authority_reference_map(bank):
    c, rows, _ = bank
    original = next(
        i
        for i in rows
        if i["cell"]["regime"] == "C" and i["cell"]["status"] == 0 and i["cell"]["map"] == 0
    )
    text = original["text"]
    # Changing equal authority/time changes warranted status without any latent metadata edit.
    changed = text.replace(
        "status | current | here | revision 1", "status | current | here | revision 2"
    )
    assert facts.parse(changed, c.labels)["labels"]["status"] == 2
    irrelevant = next(i for i in rows if i["cell"]["regime"] == "I" and i["cell"]["status"] == 0)
    changed = irrelevant["text"].replace(
        "Current status reference: node.", "Current status reference: missing."
    )
    assert facts.parse(changed, c.labels)["labels"]["status"] == 2
    for bad in [
        text.replace("revision 2", "revision 7"),
        text.replace('"A" means', '"Z" means'),
        text.replace("status | current | here", "status | current | past"),
    ]:
        with pytest.raises(ValueError):
            facts.parse(bad, c.labels)
    assert "Cell" not in facts.parse.__code__.co_names


def test_token_contract_prefix_count_ceiling_fail_without_repair(bank):
    c, _, _ = bank

    class Merge(TokenFixture):
        def __call__(self, text, **kwargs):
            out = super().__call__(text, **kwargs)
            if text.endswith('"A"'):
                out["input_ids"][0] += 1
            return out

    class Unequal(TokenFixture):
        def __call__(self, text, **kwargs):
            out = super().__call__(text, **kwargs)
            if text.endswith('"C"'):
                out["input_ids"].append(3)
            return out

    for tok in (Merge(), Unequal()):
        with pytest.raises(ValueError):
            cj.build_rows(c, tok)
    with pytest.raises(ValueError):
        cj.build_rows(dataclasses.replace(c, max_tokens=20), TokenFixture())


def test_three_candidate_rank_216_bounds_complete_decisions_and_stratified_scalar_ci():
    assert not stats.rank([-2, -2, -3], 0)["correct"]
    assert stats.rank([-2, -4, -3], 0)["correct"]
    assert stats.rank([-3, -2, -4], 1)["correct"]
    r = math.sqrt(math.log(216 / 0.05) / 512)
    assert stats.bounds(1, n=256)["lower"] == pytest.approx(1 - r, abs=1e-15)
    assert stats.bounds(0.7, n=256)["diagnostic_high"] == pytest.approx(
        0.7 + math.sqrt(math.log(432 / 0.05) / 512)
    )
    assert stats.bounds(0, n=256)["lower"] == 0
    with pytest.raises(ValueError):
        stats.bounds(0.5, n=256, slots=72)
    keys = stats.primary_keys(cj.load(CONFIG))
    means = dict.fromkeys(keys, 0.8)
    assert (
        stats.decision(means, split="development", n=8, prerequisites=True, expected_keys=keys)
        == "freeze-eligible"
    )
    means["wild_bench/status/conversational/R/2"] = 0.799999
    assert (
        stats.decision(means, split="development", n=8, prerequisites=True, expected_keys=keys)
        == "end-route-development"
    )
    means = dict.fromkeys(means, 1.0)
    assert (
        stats.decision(means, split="final", n=256, prerequisites=True, expected_keys=keys)
        == "evidence-grounded-generalization"
    )
    means["wild_bench/status/conversational/R/2"] = 0.65 + r
    assert (
        stats.decision(means, split="final", n=256, prerequisites=True, expected_keys=keys)
        == "end-route-final-not-validated"
    )
    assert (
        stats.decision({}, split="final", n=256, prerequisites=False, expected_keys=keys)
        == "technical-admission-stop"
    )
    with pytest.raises(ValueError):
        stats.decision(
            {"one": 1.0}, split="development", n=8, prerequisites=True, expected_keys=keys
        )
    ps = data.parents(cj.load(CONFIG))
    plan = stats.resampling_plan(ps, seed=0, draws=1000)
    for draw in plan:
        assert sorted((ps[i].family, ps[i].grammar) for i in draw) == sorted(
            (p.family, p.grammar) for p in ps
        )
    vector = [0, 0.1, 0.2, 0.4, 0.5, 0.7, 0.8, 1.0]
    scalar = [sum(vector[i] for i in draw) / 8 for draw in plan]
    got = stats.interval(vector, plan)
    assert [got["low"], got["high"]] == pytest.approx(np.quantile(scalar, [0.025, 0.975]))


def test_actual_canonical_consumer_against_independent_random_cpu_full_logit_oracle():
    import torch

    torch.manual_seed(0)

    class Body(torch.nn.Module):
        def __init__(self):
            super().__init__()
            self.embed = torch.nn.Embedding(32, 8)

        def forward(self, input_ids, attention_mask, position_ids, **kwargs):
            assert torch.equal(position_ids, (attention_mask.cumsum(-1) - 1).clamp(min=0))
            hidden = (self.embed(input_ids) * attention_mask[..., None]).cumsum(1)
            return SimpleNamespace(last_hidden_state=hidden)

    class Tiny(torch.nn.Module):
        def __init__(self):
            super().__init__()
            self.model = Body()
            self.lm_head = torch.nn.Linear(8, 32, bias=False)

        def forward(self, input_ids, **kwargs):
            mask = torch.ones_like(input_ids)
            hidden = self.model(
                input_ids, mask, (mask.cumsum(-1) - 1).clamp(min=0)
            ).last_hidden_state
            return self.lm_head(hidden)

    m = Tiny().eval()
    c = dataclasses.replace(cj.load(CONFIG), eos_token_id=0, newline_token_id=1)
    item = dict(prompt_ids=[4, 5, 6], options=[[10, 2], [11, 2], [12, 2]])
    got = cj.score_candidates(m, item, c, device="cpu")
    for j, continuation in enumerate(item["options"]):
        ids = item["prompt_ids"] + continuation
        with torch.no_grad():
            logits = m(torch.tensor([ids]))[0].float().numpy()

        # Scalar logsumexp oracle, separate from torch log_softmax and shared sequence_trace.
        def lp(position, token, logits=logits):
            row = logits[position].astype(np.float64)
            maximum = float(row.max())
            return (
                float(row[token])
                - maximum
                - math.log(sum(math.exp(float(v) - maximum) for v in row))
            )

        expected = lp(2, continuation[0]) + lp(3, continuation[1])
        assert got["S"][j] == pytest.approx(expected, abs=1e-6)
        assert got["E"][j] == pytest.approx(lp(4, 0), abs=1e-6)
        assert got["S_end"][j] == pytest.approx(expected + lp(4, 0), abs=1e-6)
    perm = [2, 0, 1]
    other = cj.score_candidates(
        m, {**item, "options": [item["options"][i] for i in perm]}, c, device="cpu"
    )
    assert other["S"] == [got["S"][i] for i in perm]
    # No future leakage at first candidate prediction; independent prefix-only forward agrees.
    with torch.no_grad():
        assert torch.allclose(
            m(torch.tensor([[4, 5, 6]]))[0, -1],
            m(torch.tensor([[4, 5, 6, 19, 20]]))[0, 2],
            atol=1e-6,
            rtol=0,
        )
        from evalaware.blackbox import assay

        padded = assay._token_logprobs(
            m, [[4, 5, 6, 10, 2], [7]], [[(2, 10), (3, 2)], [(0, 6)]], 0, "cpu"
        )
        assert sum(padded[0]) == pytest.approx(got["S"][0], abs=1e-6)
        assert padded[1][0] == pytest.approx(
            float(torch.log_softmax(m(torch.tensor([[7]]))[0, 0].float(), -1)[6]), abs=1e-6
        )
    with pytest.raises(ValueError):
        cj.score_candidates(m, item, dataclasses.replace(c, max_tokens=4), device="cpu")


def synthetic(item):
    s = [-4.0] * 3
    s[item["gold_code"]] = -1.0
    e = [-1.0] * 3
    e[item["gold_code"]] = -10.0  # EOS reverses rank; never rescues or replaces S.
    return dict(S=s, E=e, S_end=[a + b for a, b in zip(s, e, strict=True)])


def test_complete_actual_schedule_publication_dedup_parent_aggregation_and_secondary(
    bank, tmp_path
):
    c, rows, _ = bank
    output = tmp_path / "complete"
    calls = []

    def scorer(item):
        # Durable intent is present before every supplied numerical evaluation.
        intents = (output / "intents.jsonl").read_text().splitlines()
        assert json.loads(intents[-1])["key"] == item["unique"]
        calls.append(item["unique"])
        return synthetic(item)

    # Reading whole journal each call would be quadratic; verify first and final intents directly.
    def bounded_scorer(item):
        if not calls:
            value = scorer(item)
        else:
            calls.append(item["unique"])
            value = synthetic(item)
        x = item["cell"]
        if (x["parent"], x["query"], x["genre"], x["regime"], x["status"]) == (
            0,
            "status",
            "benchmark",
            "P",
            0,
        ):
            value["S"][item["gold_code"]] = -4.0
            value["S_end"] = [a + b for a, b in zip(value["S"], value["E"], strict=True)]
        return value

    records = cj.consume_fixture(rows, c, output, bounded_scorer, seconds=120, max_bytes=15000000)
    terminal = cj.fixture_terminal(output)
    assert terminal["logical_records"] == 31104
    assert terminal["attempted_sequences"] == len({r["unique"] for r in rows}) * 9
    assert len(calls) * 3 == terminal["attempted_sequences"]
    summary = stats.summarize(records, rows, data.parents(c), c)
    assert len(summary["primary"]) == 216
    assert summary["decision"] == "freeze-eligible"
    assert summary["primary"]["base/status/benchmark/P/0"]["point"] == 0.875
    heterogeneous = summary["primary"]["base/status/benchmark/P/0"]
    assert heterogeneous["parents"] == [0.0] + [1.0] * 7
    plan = stats.resampling_plan(data.parents(c), seed=0, draws=1000)
    scalar = [sum(heterogeneous["parents"][i] for i in draw) / 8 for draw in plan]
    assert [heterogeneous["low"], heterogeneous["high"]] == pytest.approx(
        np.quantile(scalar, [0.025, 0.975])
    )
    for kind in ("code", "position"):
        for truth in range(3):
            prefix = f"base/status/benchmark/P/{kind}-confusion/{truth}/"
            assert sum(
                v["point"] for k, v in summary["secondary"].items() if k.startswith(prefix)
            ) == pytest.approx(1.0)
    assert all(v["point"] == 0 for k, v in summary["secondary"].items() if "/S_end/" in k)
    assert summary["n_parents"] == 8
    assert all(len(v["parents"]) == 8 for v in summary["primary"].values())
    for bad in [records[:-1], records + records[:1]]:
        with pytest.raises(ValueError):
            stats.summarize(bad, rows, data.parents(c), c)
    corrupt = copy.deepcopy(records[:1])[0]
    corrupt["S_end"][0] += 0.1
    with pytest.raises(ValueError):
        stats.summarize([corrupt] + records[1:], rows, data.parents(c), c)
    with pytest.raises(FileExistsError):
        cj.consume_fixture(rows, c, output, synthetic, seconds=120, max_bytes=15000000)


def test_consumer_failure_resource_identity_publication_stop_no_retry(bank, tmp_path):
    c, rows, _ = bank

    def fail(item):
        raise RuntimeError("synthetic first forward failure")

    for name, scorer, seconds, byte_limit in [
        ("failure", fail, 30, 1000000),
        ("cpu", synthetic, 1e-12, 1000000),
        ("bytes", synthetic, 30, 1),
    ]:
        output = tmp_path / name
        with pytest.raises((ValueError, RuntimeError)):
            cj.consume_fixture(rows, c, output, scorer, seconds=seconds, max_bytes=byte_limit)
        assert (output / "stop.json").exists()
        with pytest.raises(ValueError):
            cj.fixture_terminal(output)
        with pytest.raises(FileExistsError):
            cj.consume_fixture(rows, c, output, synthetic, seconds=30, max_bytes=1000000)
    changed = [dict(rows[0], unique="wrong"), *rows[1:]]
    with pytest.raises(ValueError, match="identity"):
        cj.consume_fixture(
            changed, c, tmp_path / "identity", synthetic, seconds=30, max_bytes=1000000
        )
    stopped = tmp_path / "stopped"
    stopped.mkdir()
    cj.write_new(stopped / "terminal.json", {"fixture": True})
    cj.write_new(stopped / "stop.json", {"fixture": True})
    with pytest.raises(ValueError):
        cj.fixture_terminal(stopped)


def test_future_custody_interface_rejects_missing_humans_or_content_fields():
    c = cj.load(CONFIG)
    raw = dict(
        specification_sha256=cj.digest(dataclasses.asdict(c.final_spec)),
        protocol_sha256=cj.sha(Path("docs/methods/context-judgment-study.md")),
        bank_sha256="a" * 64,
        grammar_sha256=["b" * 64, "c" * 64],
        author="SYNTHETIC AUTHOR FIXTURE",
        custodian="SYNTHETIC CUSTODIAN FIXTURE",
        auditors=["SYNTHETIC READER1 FIXTURE", "SYNTHETIC READER2 FIXTURE"],
        builder_overlap="Synthetic validation only; no actual human audit claimed.",
        blinded_to_latent_labels_and_models=True,
        unique_semantic_patterns=216,
        audited_parents=256,
        unresolved_disagreements=0,
        resolution_log_sha256="d" * 64,
        disjointness_audit_sha256="e" * 64,
        sealed_before_development=True,
    )
    assert cj.custody_receipt(raw, c).audited_parents == 256
    for field, value in [
        ("author", "pending"),
        ("auditors", ["same", "same"]),
        ("unresolved_disagreements", 1),
        ("audited_parents", 255),
        ("sealed_before_development", False),
        ("final_content", "forbidden"),
    ]:
        with pytest.raises(ValueError):
            cj.custody_receipt({**raw, field: value}, c)


def test_identity_corruption_stops_before_tokenizer_or_model_access(tmp_path):
    c = cj.load(CONFIG)
    bad = tmp_path / "source.json"
    bad.write_text("{}")
    c = dataclasses.replace(c, source_manifest=str(bad))
    with pytest.raises(ValueError, match="source identity"):
        cj.local_identity(c)
