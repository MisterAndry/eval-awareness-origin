"""Check ADR-0082 causal indexing against independently evaluated full-logit rows."""

from pathlib import Path
from types import SimpleNamespace

import pytest
import torch

from evalaware.blackbox import context_judgment as build
from evalaware.blackbox import context_judgment_cuda_batching as batching
from evalaware.utils.config import from_dict, load_yaml

CONFIG = Path("configs/evals/context-judgment.yaml")
PLAN = Path("configs/evals/context-judgment-cuda-batching.yaml")


@pytest.mark.parametrize("selected_head", [False, True])
def test_selected_rows_match_independent_full_logits_across_sizes(selected_head):
    cfg = build.load(CONFIG)
    plan = from_dict(batching.Plan, load_yaml(PLAN))
    cfg = SimpleNamespace(eos_token_id=11, max_tokens=cfg.max_tokens)
    rows = [
        batching.Row(tuple(1 + (i + j) % 7 for j in range(1 + i % 19)), (2, (i % 8) + 1))
        for i in range(plan.groups * 3)
    ]
    rows[1] = rows[0]
    rows[3] = batching.Row((3, 11, 5), (2, 1))  # Real EOS ID must remain unmasked.
    rows[4] = batching.Row((3,), (2, 1), 1 / 256)
    rows[5] = batching.Row((3,) * (cfg.max_tokens - 2), (2, 1))

    def full_logits(state):
        vocab = torch.arange(13, dtype=torch.float64)
        return -((state[..., None] / 32 - vocab) ** 2) / 32

    class Causal:
        def __init__(self):
            self.expected = []

        def __call__(self, input_ids, attention_mask, position_ids, use_cache):
            assert use_cache is False
            assert input_ids.shape == attention_mask.shape == position_ids.shape
            for index, row in enumerate(self.expected):
                length = row.length
                width = input_ids.shape[1]
                assert input_ids[index].tolist() == [*row.prompt, *row.option] + [11] * (
                    width - length
                )
                assert attention_mask[index].tolist() == [1] * length + [0] * (width - length)
                assert position_ids[index].tolist() == list(range(length)) + [length - 1] * (
                    width - length
                )
            weighted = input_ids * attention_mask * (position_ids + 1)
            state = weighted.cumsum(-1) % 29
            if selected_head:
                return SimpleNamespace(last_hidden_state=state)
            return SimpleNamespace(logits=full_logits(state))

    expected = []
    for row in rows:
        ids = row.prompt + row.option
        states = [
            sum(i * token for i, token in enumerate(ids[:j], 1)) % 29
            for j in range(1, len(ids) + 1)
        ]
        logits = full_logits(torch.tensor(states))
        logits[len(row.prompt) - 1, row.option[0]] += row.perturb
        lp = torch.log_softmax(logits, dim=-1)
        expected.append(
            [
                float(lp[i, target])
                for i, target in enumerate(
                    (*row.option, cfg.eos_token_id), start=len(row.prompt) - 1
                )
            ]
        )

    backbone = Causal()
    model = SimpleNamespace(model=backbone, lm_head=full_logits) if selected_head else backbone
    for size in plan.sizes:
        for order in batching._layouts(rows).values():
            for start in range(0, len(rows), size):
                ids = order[start : start + size]
                backbone.expected = [rows[i] for i in ids]
                result = batching.score(model, backbone.expected, cfg, "cpu")
                for index, terms in zip(ids, result, strict=True):
                    assert terms == pytest.approx(expected[index], rel=0, abs=1e-6)

    with pytest.raises(ValueError, match="token ceiling"):
        batching.score(model, [batching.Row((3,) * cfg.max_tokens, (2,))], cfg, "cpu")
    with pytest.raises(ValueError, match="empty input"):
        batching.score(model, [], cfg, "cpu")


def test_distinct_bottom_tie_can_change_but_top_tie_is_still_a_miss():
    rows = [batching.Row((5,), (i,)) for i in (1, 2, 3)]
    scalar = [[-1.0, -1.0], [-2.0, -1.0], [-2.0, -1.0]]
    bottom = [[-1.0, -1.0], [-2.0, -1.0], [-2.01, -1.0]]
    result = batching.compare(rows, scalar, bottom, 0.125)
    assert result["passed"]
    assert result["scores"]["S"]["exact_tie_changes"] == 1
    assert result["scores"]["S"]["correctness_changes_over_all_gold"] == 0

    scalar = [[-1.0, -1.0], [-1.0, -1.0], [-2.0, -1.0]]
    top = [[-1.0, -1.0], [-1.01, -1.0], [-2.0, -1.0]]
    result = batching.compare(rows, scalar, top, 0.125)
    assert not result["passed"]
    assert result["scores"]["S"]["correctness_changes_over_all_gold"] == 1
    assert result["scores"]["S"]["changes"] == [dict(group=0, scalar=[0, 1], batch=[0])]


def test_unbatched_duplicate_terms_can_differ_without_changing_scores():
    duplicate = batching.Row((5,), (1, 2))
    rows = [duplicate, duplicate, batching.Row((5,), (2, 3))]
    scalar = [[-0.25, -0.75, -0.5], [-0.25, -0.75, -0.5], [-1.0, -2.0, -1.0]]
    same_scores = [scalar[0], [-0.5, -0.5, -0.5], scalar[2]]
    result = batching.compare(rows, scalar, same_scores, 0.125)
    assert result["passed"]
    assert result["logical_duplicate_term_differences"] == 1
    assert result["scores"]["S"]["top_set_changes"] == 0


def test_cross_request_intents_are_durable_before_scoring(tmp_path, monkeypatch):
    import json
    import time

    plan = from_dict(batching.Plan, load_yaml(PLAN))
    cfg = build.load(CONFIG)
    rows = [batching.Row((i // 3 + 1,), (i + 2, i + 3)) for i in range(6)]
    path = tmp_path / "journal"
    counter = batching.Counter(6, lambda: None)
    for method in ("reset_peak_memory_stats", "max_memory_allocated", "max_memory_reserved"):
        monkeypatch.setattr(torch.cuda, method, lambda: 0)
    batches = []

    def score(_model, batch, _cfg, _device):
        batches.append(batch)
        existing = [
            json.loads(line)["i"] for line in (path / "intents.jsonl").read_bytes().splitlines()
        ]
        assert all(row.prompt[0] - 1 in existing for row in batch)
        return [[-float(row.option[0]), -0.5] for row in batch]

    monkeypatch.setattr(batching, "score", score)
    result = batching._time_size(
        None, None, rows, cfg, plan, 4, counter, path, time.monotonic() + 5, False
    )
    assert [len(batch) for batch in batches] == [4, 2]
    assert result["sequences"] == counter.completed == counter.reserved == 6
    vectors = [json.loads(line) for line in (path / "vectors.jsonl").read_bytes().splitlines()]
    assert [(vector["i"], vector["S"]) for vector in vectors] == [
        (0, [-2.0, -3.0, -4.0]),
        (1, [-5.0, -6.0, -7.0]),
    ]


def test_missing_workers_cannot_select_a_path(tmp_path):
    result = batching.summarize(PLAN, tmp_path)
    assert not result["complete"]
    assert result["selected"] is None
    assert not any(result["sizes"][size]["eligible"] for size in result["sizes"])


def test_summary_selects_only_complete_budgeted_receipts(tmp_path):
    import json

    from evalaware.blackbox.context_judgment_caller import json_bytes

    fixture = "b" * 64
    digest = "a" * 64

    def put(name, value):
        (tmp_path / f"{name}.json").write_bytes(json_bytes(value))

    def timing(width, wall):
        return dict(
            sequences=96,
            wall=wall,
            scoring=wall / 2,
            actual_tokens=100,
            padded_tokens=110,
            allocated=10,
            reserved=11,
            batch_seconds=[dict(sequences=width, seconds=wall * width / 96)] * (96 // width),
        )

    def candidate_size(size):
        return dict(
            passed=True,
            layouts={key: dict(passed=True) for key in ("original", "reverse", "shifted_sorted")},
            digests={key: digest for key in ("original", "reverse", "shifted_sorted")},
            tails={width: dict(passed=True, sha256=digest) for width in {size, max(1, size - 1)}},
        )

    worker = dict(
        seconds=10,
        finished=True,
        plan_sha256=build.sha(PLAN),
        reserved=600,
        completed=600,
        min_host_available=100,
        torch="stub",
        gpu="stub",
        capability=[12, 1],
        seed=0,
    )
    for repeat in (0, 1):
        per_arm = 1568 if repeat == 0 else 692
        put(
            f"worker-{repeat}",
            dict(worker, repeat=repeat, reserved=3 * per_arm, completed=3 * per_arm),
        )
        for offset, arm in enumerate(("base", "wild_free", "wild_bench"), 1):
            row = dict(
                arm=arm,
                repeat=repeat,
                load_unload_seconds=1,
                unload_bytes=0,
                sequences_reserved=per_arm * offset,
                sequences_completed=per_arm * offset,
                scalar_sha256=digest,
                fixture_sha256=fixture,
                attention_backend="sdpa",
                sizes={3: candidate_size(3), 8: candidate_size(8)},
                stage_replay={1: dict(candidate_scalar_terms_exact=True)} if repeat == 0 else {},
                timing={
                    stage: {1: timing(3, 100), 3: timing(3, 80), 8: timing(8, 80)}
                    for stage in ("development_bucketed", "final", "final_bucketed")
                }
                if repeat == 0
                else {},
            )
            put(f"matrix-{repeat}-{arm}", row)
    assert batching.summarize(PLAN, tmp_path)["selected"] == 3
    original_rows = {}
    for offset, arm in enumerate(("base", "wild_free", "wild_bench"), 1):
        name = f"matrix-1-{arm}"
        row = json.loads((tmp_path / f"{name}.json").read_bytes())
        original_rows[name] = row
        put(name, dict(row, sequences_completed=offset))
    put("worker-1", dict(worker, repeat=1, reserved=2076, completed=3))
    assert batching.summarize(PLAN, tmp_path)["selected"] is None
    for name, row in original_rows.items():
        put(name, row)
    put("worker-1", dict(worker, repeat=1, reserved=2076, completed=2076))
    source = tmp_path / "matrix-0-base.json"
    row = json.loads(source.read_bytes())
    row["timing"]["final"]["3"]["batch_seconds"] = row["timing"]["final"]["3"]["batch_seconds"][:1]
    source.write_bytes(json_bytes(row))
    assert batching.summarize(PLAN, tmp_path)["selected"] == 8
    put("worker-0", dict(worker, repeat=0, reserved=20001, completed=1000000))
    assert batching.summarize(PLAN, tmp_path)["selected"] is None
