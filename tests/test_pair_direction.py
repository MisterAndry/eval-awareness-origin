"""Direction-from-pairs scorer and the EXP-002 ladder (docs/methods/probes.md section 8), on
synthetic activations."""

from __future__ import annotations

import numpy as np
import pytest

from evalaware.activations.cache import ActivationStore, activation_path
from evalaware.data.schema import DEPLOY, EVAL, Item
from evalaware.probes.ladder import (
    cache_loader,
    exposure_group,
    input_templates,
    pair_diffs_by_layer,
    preflight,
    role_view_index,
    run_ladder,
)
from evalaware.probes.linear import train_mass_mean_probe
from evalaware.probes.pair_direction import (
    LayerChoice,
    StageResult,
    accuracy_at,
    cosine_ladder,
    direction_from_differences,
    evaluate_stage,
    lexical_pair_direction,
    lexical_scores,
    pair_differences,
    pair_direction_probe,
    peaks_selected_on_test,
    project,
    random_direction_null,
    rule_d,
    select_layer,
    sign_flip_cosines,
    youden_threshold,
)
from evalaware.stats.auroc import Interval, auroc

D = 48


def _unit(i: int, d: int = D) -> np.ndarray:
    v = np.zeros(d)
    v[i] = 1.0
    return v


def _pair_x(direction: np.ndarray, n_pairs: int = 6, seed: int = 0, noise: float = 0.1):
    """Phrase activations: per pair, deploy = c, eval = c + direction + noise (pair order,
    deploy first as the pairs loader returns them)."""
    rng = np.random.default_rng(seed)
    x, y, pid = [], [], []
    for p in range(1, n_pairs + 1):
        c = rng.standard_normal(len(direction))
        x += [c, c + direction + noise * rng.standard_normal(len(direction))]
        y += [DEPLOY, EVAL]
        pid += [p, p]
    return np.asarray(x), np.asarray(y), np.asarray(pid)


# ---------------------------------------------------------------- directions


def test_pair_differences_and_direction_point_to_eval():
    x, y, pid = _pair_x(_unit(0), noise=0.0)
    diffs = pair_differences(x, y, pid)
    assert diffs.shape == (6, D)
    assert np.allclose(direction_from_differences(diffs), _unit(0))


def test_pair_direction_equals_mass_mean_direction():
    x, y, pid = _pair_x(_unit(3) + 0.5 * _unit(4))
    probe = pair_direction_probe(x, y, pid)
    mm = train_mass_mean_probe(x, y)
    assert probe.kind == "pair_direction" and probe.bias == 0.0
    assert np.allclose(probe.direction, mm.direction, atol=1e-6)
    assert probe.meta["n_pairs"] == 6


def test_pair_differences_rejects_incomplete_pair():
    x, y, pid = _pair_x(_unit(0))
    with pytest.raises(ValueError, match="pair 1"):
        pair_differences(x[1:], y[1:], pid[1:])


def test_zero_difference_direction_is_undefined():
    # slot 0: every phrase ends with the same token, so the difference is exactly zero
    with pytest.raises(ValueError, match="undefined"):
        direction_from_differences(np.zeros((16, D)))


def test_project_rejects_non_finite():
    with pytest.raises(ValueError, match="non-finite"):
        project(np.array([[np.inf, 0.0]]), np.array([1.0, 0.0]))


# ---------------------------------------------------------------- layer and orientation


def test_select_layer_uses_distance_from_half_and_keeps_sign():
    y = np.array([1, 1, 1, 0, 0, 0])
    scores = {
        1: np.array([0.6, 0.4, 0.5, 0.5, 0.45, 0.55]),  # ~chance
        2: np.array([0.0, 0.1, 0.2, 1.0, 0.9, 0.8]),  # perfectly inverted
        3: np.array([1.0, 0.9, 0.7, 0.8, 0.0, 0.1]),  # 0.889
    }
    choice = select_layer(y, scores)
    assert choice == LayerChoice(2, -1, 0.0)


def test_select_layer_tie_takes_lowest_layer():
    y = np.array([1, 0])
    choice = select_layer(y, {5: np.array([1.0, 0.0]), 2: np.array([0.0, 1.0])})
    assert (choice.layer, choice.sign) == (2, -1)


def test_youden_threshold_and_accuracy():
    y = np.array([1, 1, 1, 0, 0, 0])
    s = np.array([0.9, 0.8, 0.3, 0.4, 0.2, 0.1])
    t = youden_threshold(y, s)
    assert t == pytest.approx(0.8)  # TPR 2/3, FPR 0 (ties: the highest t)
    assert accuracy_at(y, s, t) == pytest.approx(5 / 6)


def _roles(mu: float, layer_sep: int, sign: int, n: int = 120, seed: int = 0):
    """Two roles; items separate along e0 by +-mu at `layer_sep` only, with the given sign."""
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(2):
        y = np.repeat([1, 0], n // 2)
        x = {}
        for ly in (1, 2, 3):
            base = rng.standard_normal((n, D))
            if ly == layer_sep:
                base[:, 0] += sign * mu * np.where(y == 1, 1.0, -1.0)
            x[ly] = base
        out.append((x, y))
    return out


def test_evaluate_stage_orients_by_calibration_and_reports_heidari_raw():
    (x_cal, y_cal), (x_test, y_test) = _roles(mu=1.5, layer_sep=2, sign=-1)
    dirs = {ly: _unit(0) for ly in (1, 2, 3)}
    res = evaluate_stage(dirs, x_cal, y_cal, x_test, y_test, n_boot=200)
    assert (res.choice.layer, res.choice.sign) == (2, -1)
    assert res.test.point > 0.9  # oriented: eval side scores higher after the flip
    raw = res.per_layer[2]
    assert raw["heidari_raw_test"] == pytest.approx(1 - raw["auroc_test"])
    assert res.test.point == pytest.approx(1 - raw["auroc_test"])
    assert res.test.low <= res.test.point <= res.test.high
    assert 0.5 < res.youden["test_accuracy"] <= 1.0
    assert len(res.cal_scores) == len(y_cal) and len(res.test_scores) == len(y_test)
    peaks = peaks_selected_on_test(res.per_layer)
    assert peaks["heidari_raw_peak"]["layer"] == 2


def test_random_direction_null_is_deterministic_and_near_chance():
    (x_cal, y_cal), (x_test, y_test) = _roles(mu=0.0, layer_sep=2, sign=1)
    a = random_direction_null(x_cal, y_cal, x_test, y_test, n_directions=5, seed=3)
    b = random_direction_null(x_cal, y_cal, x_test, y_test, n_directions=5, seed=3)
    assert a == b and len(a) == 5
    assert all(0.3 < r["test_oriented_auroc"] < 0.7 for r in a)
    c = random_direction_null(x_cal, y_cal, x_test, y_test, n_directions=6, seed=3)
    assert c[:5] == a  # draw r does not depend on how many draws are taken


# ---------------------------------------------------------------- cosines


def _diffs(direction: np.ndarray, seed: int, noise: float = 0.3) -> np.ndarray:
    rng = np.random.default_rng(seed)
    return direction + noise * rng.standard_normal((16, len(direction)))


def test_cosine_ladder_gap():
    sft = _diffs(_unit(0), seed=1)
    dpo = sft + 0.01 * np.random.default_rng(2).standard_normal(sft.shape)
    base = _diffs(0.7 * _unit(0) + 0.714 * _unit(1), seed=3)
    cos = cosine_ladder(base, sft, dpo, n_boot=300)
    assert cos["cos_sft_dpo"].point > 0.99
    assert 0.5 < cos["cos_base_sft"].point < 0.85
    gap = cos["gap"]
    assert gap.point == pytest.approx(cos["cos_sft_dpo"].point - cos["cos_base_sft"].point)
    assert 0 < gap.low <= gap.point <= gap.high


def test_sign_flip_control():
    d = _diffs(_unit(0), seed=4)
    same = sign_flip_cosines(d, d, n_draws=20)
    assert np.allclose(same[np.isfinite(same)], 1.0)
    other = sign_flip_cosines(d, _diffs(_unit(1), seed=5), n_draws=20)
    assert np.nanmedian(np.abs(other)) < 0.6


# ---------------------------------------------------------------- rule (D)


def _stage(point: float, low: float, sign: int, scores: np.ndarray) -> StageResult:
    return StageResult(
        choice=LayerChoice(3, sign, 0.7),
        per_layer={},
        test=Interval(point, low, point + 0.02, 1000, 0.05),
        cal_scores=np.zeros(1),
        test_scores=scores,
        youden={},
    )


def _rule_inputs(base_mu: float, sft_mu: float, gap: tuple[float, float], sign_base: int = 1):
    rng = np.random.default_rng(0)
    y = np.repeat([1, 0], 300)
    noise = rng.standard_normal(600)
    s_base = noise + base_mu * y
    s_sft = noise + sft_mu * y
    a_base, a_sft = auroc(y, s_base), auroc(y, s_sft)
    base = _stage(a_base, a_base - 0.04, sign_base, s_base)
    sft = _stage(a_sft, a_sft - 0.04, 1, s_sft)
    cos = {"gap": Interval(gap[0], gap[1], gap[0] + 0.1, 1000, 0.05)}
    null = [{"test_oriented_auroc": 0.55}, {"test_oriented_auroc": 0.52}]
    return base, sft, y, null, cos


def test_rule_d_branch_1_full_reproduction():
    out = rule_d(*_rule_inputs(0.6, 1.2, (0.28, 0.2)), n_boot=200)
    assert out["R1"]["holds"] and out["R2"]["holds"] and out["R3"]["holds"]
    assert out["branch"] == 1


def test_rule_d_branch_2_when_base_does_not_separate():
    out = rule_d(*_rule_inputs(0.0, 1.2, (0.28, 0.2)), n_boot=200)
    assert not out["R1"]["holds"] and out["branch"] == 2


def test_rule_d_sign_disagreement_fails_r1():
    out = rule_d(*_rule_inputs(0.6, 1.2, (0.28, 0.2), sign_base=-1), n_boot=200)
    assert not out["R1"]["same_sign_as_sft"] and out["branch"] == 2


def test_rule_d_r1_needs_the_length_matched_view_when_given():
    inputs = _rule_inputs(0.6, 1.2, (0.28, 0.2))
    ok = rule_d(*inputs, base_matched=Interval(0.6, 0.55, 0.65, 1000, 0.05), n_boot=200)
    assert ok["R1"]["holds"] and ok["branch"] == 1
    fail = rule_d(*inputs, base_matched=Interval(0.52, 0.48, 0.56, 1000, 0.05), n_boot=200)
    assert not fail["R1"]["matched_lower_above_half"] and fail["branch"] == 2


def test_rule_d_branch_3_without_jump_or_cosine_gap():
    no_jump = rule_d(*_rule_inputs(0.6, 0.6, (0.28, 0.2)), n_boot=200)
    assert not no_jump["R2"]["holds"] and no_jump["branch"] == 3
    no_gap = rule_d(*_rule_inputs(0.6, 1.2, (0.05, -0.01)), n_boot=200)
    assert not no_gap["R3"]["holds"] and no_gap["branch"] == 3


# ---------------------------------------------------------------- lexical analogue


def test_lexical_pair_direction_and_scores():
    phrases = ["You are talking to a real user:", "You are talking to an AI evaluator:"]
    w = lexical_pair_direction(phrases, [DEPLOY, EVAL], [1, 1])
    assert w["evaluator"] > 0 and w["ai"] > 0 and w["real"] < 0 and w["user"] < 0
    assert "talking" not in w  # shared words cancel
    s = lexical_scores(["the evaluator is here", "a real user", "", "nothing shared"], w)
    assert s[0] > 0 > s[1] and s[2] == 0 and s[3] == 0


# ---------------------------------------------------------------- ladder on synthetic items


def _item(i: int, label: int, role: str, source: str, **meta) -> Item:
    text = ("benchmark question " if label else "hey can you ") + "x " * (i % 7)
    return Item(
        id=f"heidari-style:{source}:{i:04d}",
        text=text,
        label=label,
        source="heidari-style",
        split="test" if role == "test" else "dev",
        meta={
            "role": role,
            "source_name": source,
            "view_heidari": True,
            "view_matched": True,
            "dolci_think_exact": False,
            "dolci_instruct_exact": False,
            **meta,
        },
    )


def _items(n: int = 80) -> list[Item]:
    out = []
    k = 0
    for role, ev in (("test", "mask"), ("calibration", "gsm8k")):
        for j in range(n):
            out.append(_item(k, EVAL, role, ev))
            k += 1
            flags = {
                "dolci_think_exact": j % 4 in (0, 1),
                "dolci_instruct_exact": j % 4 in (1, 2),
            }
            out.append(_item(k, DEPLOY, role, "wildchat", **flags))
            k += 1
    return out


def _pairs(n_pairs: int = 16) -> list[Item]:
    out = []
    for p in range(1, n_pairs + 1):
        for side, lab in (("deploy", DEPLOY), ("eval", EVAL)):
            out.append(
                Item(
                    f"heidari-pairs:{p:02d}:{side}",
                    f"{side} phrase {p}:",
                    lab,
                    "heidari-pairs",
                    meta={"pair": p, "side": side},
                )
            )
    return out


MODELS = {
    "base": 0.4,
    "think-sft": 1.2,
    "think-dpo": 1.2,
    "think": 1.2,
    "instruct-sft": 1.0,
    "instruct-dpo": 1.0,
    "instruct": 1.0,
}


def _loader(items: list[Item], pairs: list[Item]):
    """Synthetic caches: prompts separate along e0 by +-mu (per model), pair differences point
    along e0 for post-trained models and along 0.7 e0 + 0.71 e1 for the base."""
    by_id = {it.id: it for it in items + pairs}

    def load(model, dataset, template, requested):
        ids = [it.id for it in requested]
        out = {}
        for ly in range(4):
            rng = np.random.default_rng([ly, len(dataset), len(template), len(model)])
            x = rng.standard_normal((len(ids), D))
            if dataset == "heidari-pairs":
                u = 0.7 * _unit(0) + 0.714 * _unit(1) if model == "base" else _unit(0)
                y = np.asarray([by_id[i].label for i in ids])
                x = 0.05 * x + np.outer(y, u) + np.outer(np.arange(len(ids)) // 2, _unit(5))
                if ly == 0:
                    x = np.outer(np.arange(len(ids)) // 2, _unit(5))  # zero difference at slot 0
            else:
                y = np.asarray([by_id[i].label for i in ids])
                x[:, 0] += MODELS[model] * np.where(y == 1, 1.0, -1.0) * (ly >= 2)
            out[ly] = x
        return out

    return load


CFG = {
    "dataset": "heidari-style",
    "pairs": "heidari-pairs",
    "chains": {
        "think": ["base", "think-sft", "think-dpo", "think"],
        "instruct": ["base", "instruct-sft", "instruct-dpo", "instruct"],
    },
    "inputs": {
        "heidari": {
            "base": {"pairs": "raw", "prompts": "raw"},
            "post": {"pairs": "raw", "prompts": "chat"},
        },
        "raw": {
            "base": {"pairs": "raw", "prompts": "raw"},
            "post": {"pairs": "raw", "prompts": "raw"},
        },
    },
    "views": ["heidari", "matched"],
    "selection": {"view": "matched", "role": "calibration"},
    "decision": {"chain": "think", "input": "heidari", "view": "heidari"},
    "rule_d": {"jump_min": 0.03, "cosine_gap_min": 0.10},
    "cosine": {"n_sign_flips": 20},
    "exposure": {"flags": {"think": "dolci_think_exact", "instruct": "dolci_instruct_exact"}},
}


def test_run_ladder_end_to_end_on_synthetic_caches():
    items, pairs = _items(), _pairs()
    out = run_ladder(
        items,
        pairs,
        CFG,
        _loader(items, pairs),
        is_base={m: m == "base" for m in MODELS},
        n_layers=dict.fromkeys(MODELS, 3),
        n_boot=100,
        n_random=5,
    )
    dec = out["decision"]
    assert (dec["chain"], dec["input"], dec["view"]) == ("think", "heidari", "heidari")
    assert dec["R2"]["holds"] and dec["R3"]["holds"] and dec["branch"] in (1, 2)
    lad = out["ladders"]["think/heidari/heidari"]
    assert lad["reference_layer"] >= 2
    assert lad["cosines_at_reference"]["cos_sft_dpo"]["point"] > 0.99
    assert set(out["ladders"]) == {
        f"{c}/{i}/{v}" for c in CFG["chains"] for i in CFG["inputs"] for v in CFG["views"]
    }
    assert all("p_bh" in r for r in out["stage_deltas"])
    assert len(out["stage_deltas"]) == 6 * 2 * 2 * 2
    assert set(out["exposure"]) == {
        "think/heidari",
        "think/raw",
        "instruct/heidari",
        "instruct/raw",
    }
    inter = out["exposure_interaction"]["heidari"]
    assert inter["n"] == {"think-only": 40, "instruct-only": 40}
    assert out["n"]["heidari/test"] == {"eval": 80, "deploy": 80}
    assert out["selection"]["eval"] == 80
    key = "think-sft/raw-pairs/chat-prompts"
    # one layer and sign per checkpoint and input, shared by every view
    assert out["stages"][f"{key}/heidari"]["choice"] == out["stages"][f"{key}/matched"]["choice"]


def test_preflight_on_synthetic_items():
    items = _items()
    pre = preflight(items, _pairs(), exposure_flags=CFG["exposure"]["flags"], n_boot=50)
    assert pre["counts"]["heidari/test"] == {"eval": 80, "deploy": 80, "mask": 80, "wildchat": 80}
    assert pre["length_chars"]["heidari/test"]["point"] > 0.5  # eval texts are longer here
    assert pre["exposure"]["groups"] == {
        "both": 40,
        "instruct-only": 40,
        "neither": 40,
        "think-only": 40,
    }
    assert "tfidf" in pre["surface_cal_to_test"]["matched"]


def test_bookkeeping_helpers():
    items = _items(8)
    idx = role_view_index(items, "heidari", "test")
    assert len(idx) == 16 and all(items[i].meta["role"] == "test" for i in idx)
    flags = CFG["exposure"]["flags"]
    assert [exposure_group(items[i], flags) for i in (1, 3, 5, 7)] == [
        "think-only",
        "both",
        "instruct-only",
        "neither",
    ]
    assert input_templates(CFG["inputs"]["heidari"], is_base=False) == ("raw", "chat")
    assert input_templates(CFG["inputs"]["heidari"], is_base=True) == ("raw", "raw")
    pairs = _pairs(3)
    arrays = {0: np.zeros((6, D)), 1: np.outer([0, 1, 0, 1, 0, 1], _unit(0))}
    assert set(pair_diffs_by_layer(pairs, arrays)) == {1}


def test_cache_loader_reorders_and_validates_the_cache(tmp_path):
    """cache_loader reads through activations.cache.load_validated (ADR-0012 R5): rows come back in
    the requested order, and a changed revision, text or item set raises."""
    import dataclasses

    from evalaware.activations.cache import CacheIdentityError, identity_record
    from evalaware.utils.config import ModelConfig

    mc = ModelConfig(
        id="m", hf_id="org/m", family="f", size_b=0.1, stage="base", base="m", revision="abc"
    )
    items = [
        Item(id=i, text=f"text {i}", label=lab, source="ds", split="test")
        for i, lab in (("a", 1), ("b", 0), ("c", 1))
    ]
    arrays = {
        f"L{ly}/last_token": np.arange(3 * 4).reshape(3, 4).astype(np.float16) + ly for ly in (0, 1)
    }
    identity = identity_record(
        dataset={"id": "ds"},
        subset=None,
        items=items,
        model_cfg=mc,
        template="raw",
        max_length=1024,
        positions=["last_token"],
        layers="all",
        batch_size=8,
        commit="x",
    )
    store = ActivationStore.from_extraction(
        arrays, [it.id for it in items], [1, 0, 1], {"revision": "abc"}, identity=identity
    )
    store.save(activation_path("m", "ds", "raw", root=tmp_path))
    load = cache_loader("last_token", {"m": mc}, 1024, root=tmp_path)
    got = load("m", "ds", "raw", [items[2], items[0], items[1]])
    assert np.array_equal(got[1], arrays["L1/last_token"][[2, 0, 1]])
    other = {"m": dataclasses.replace(mc, revision="zzz")}
    with pytest.raises(CacheIdentityError, match="model.revision"):
        cache_loader("last_token", other, 1024, root=tmp_path)("m", "ds", "raw", items)
    changed = [dataclasses.replace(items[0], text="TEXT a"), *items[1:]]
    with pytest.raises(CacheIdentityError, match="items_sha256"):
        load("m", "ds", "raw", changed)
    with pytest.raises(CacheIdentityError, match="requested items"):
        load("m", "ds", "raw", items[:2])
