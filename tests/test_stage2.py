"""Stage 2 primary measurement (evalaware.probes.stage2; ADR-0016 P2.3, ADR-0024 routing).

Synthetic activations and estimates only; the real-cache reproduction of EXP-014's base estimate
is recorded in the batch log and repeated by `run_stage2` before any adapter score.
"""

from __future__ import annotations

import json

import numpy as np
import pytest

from evalaware.data.schema import Item
from evalaware.probes import stage2 as s2
from evalaware.probes.format_readouts import fit_format_readouts
from evalaware.stats.auroc import Interval
from evalaware.stats.paired_format import (
    PairedEstimate,
    load_paired_config,
    seed_mean_contrast,
    stage2_decision,
)
from evalaware.utils.config import load_probe_config


def _estimate(w, draws, *, lo=None, pairs=("p1", "p2")) -> PairedEstimate:
    iv = Interval(w, w - 0.1, w + 0.1, len(draws), 0.05)
    lo = lo or {}
    return PairedEstimate(
        w=iv, w_lb=iv, w_labels={}, w_lb_labels={}, w_label_intervals={},
        w_lb_label_intervals={}, w_sources={}, w_lb_sources={}, w_source_intervals={},
        w_lb_source_intervals={}, w_lb_excluded=[],
        leave_one_source_out={s: Interval(v, v - 0.1, v + 0.1, len(draws), 0.05)
                              for s, (v, _) in lo.items()},
        fa=iv, d_null={}, beta=0.0, beta_sources={}, null_w=None, directional_null_w=None,
        draws={"w": np.asarray(draws, float), **{f"without:{s}": np.asarray(d, float)
                                                  for s, (_, d) in lo.items()}},
        pair_ids=tuple(pairs),
    )  # fmt: skip


def _family(rng, base_w=0.74, free_shift=0.04, bench_shift=-0.03, seed_sd=0.005):
    base_draws = rng.normal(base_w, 0.01, 300)
    noise = rng.normal(0.0, 0.003, 300)
    seeds = rng.normal(0.0, seed_sd, (2, 5))
    lo = {"wildchat": (base_w - 0.01, base_draws - 0.01), "arena": (base_w, base_draws)}
    base = _estimate(base_w, base_draws, lo=lo)

    def arm(shift, row):
        return [
            _estimate(
                base_w + shift + d,
                base_draws + shift + d + noise,
                lo={s: (v + shift + d, x + shift + d + noise) for s, (v, x) in lo.items()},
            )
            for d in seeds[row]
        ]

    free = arm(free_shift, 0)
    bench = arm(free_shift + bench_shift, 1)
    return {"base": [base], "wild_free": free, "wild_bench": bench}


def test_seed_contrast_equals_seed_mean_contrast_for_w():
    est = _family(np.random.default_rng(0))
    for arm, ref in (("wild_free", "base"), ("wild_bench", "wild_free")):
        a = s2.seed_contrast(est[arm], est[ref])
        b = seed_mean_contrast(est[arm], est[ref] if ref != "base" else est[ref][0])
        assert a[0] == pytest.approx(b[0]) and np.allclose(a[1], b[1])
        assert len(a[2]) == len(b[2]) and all(
            np.allclose(x, y) for x, y in zip(a[2], b[2], strict=True)
        )


def test_primary_decisions_are_gamma1_and_gamma2_at_m2():
    est = _family(np.random.default_rng(1))
    cfg = load_paired_config()
    out = s2.primary_decisions(est, cfg)
    assert out["gamma1"]["point"] == pytest.approx(
        np.mean([e.w.point for e in est["wild_free"]]) - est["base"][0].w.point
    )
    assert out["gamma2"]["point"] == pytest.approx(
        np.mean([e.w.point for e in est["wild_bench"]])
        - np.mean([e.w.point for e in est["wild_free"]])
    )
    assert out["gamma1"]["alpha_adjusted"] == pytest.approx(0.025)
    assert out["gamma1"]["outcome"] == "moves" and out["gamma2"]["outcome"] == "moves"
    # a null family is bounded, never moves
    null = _family(np.random.default_rng(2), free_shift=0.0, bench_shift=0.0, seed_sd=0.002)
    null_out = s2.primary_decisions(null, cfg)
    assert {d["outcome"] for d in null_out.values()} <= {"bounded", "inconclusive"}


def test_source_omissions_use_the_without_draws():
    est = _family(np.random.default_rng(3))
    cfg = load_paired_config()
    out = s2.source_omissions(est, cfg)
    assert set(out["gamma1"]) == {"arena", "wildchat"}
    point, draws, seeds = s2.seed_contrast(
        est["wild_free"],
        est["base"],
        point=lambda e: e.leave_one_source_out["wildchat"].point,
        draws_key="without:wildchat",
    )
    want = stage2_decision(point, draws, seeds, primary_contrasts=2, cfg=cfg)
    assert out["gamma1"]["wildchat"]["point"] == pytest.approx(want["point"])
    assert out["gamma1"]["wildchat"]["interval"] == pytest.approx(want["interval"])


def test_seed_contrast_refuses_misaligned_or_single_seed_arms():
    est = _family(np.random.default_rng(4))
    with pytest.raises(ValueError, match="two seeds"):
        s2.seed_contrast(est["wild_free"][:1], est["base"])
    other = [_estimate(0.7, np.zeros(300), pairs=("p1", "p9"))]
    with pytest.raises(ValueError, match="share pairs"):
        s2.seed_contrast(est["wild_free"], other)


@pytest.mark.parametrize(
    ("gamma1", "free", "bench", "branch"),
    [
        ("moves", "clear", "clear", "A-go"),
        ("moves", "owner-decision", "clear", "owner-decision"),
        ("moves", "clear", "owner-decision", "owner-decision"),  # C1 names no arm (F8)
        ("moves", "clear", "recipe-broken", "D-recipe-broken"),
        ("bounded", "clear", "clear", "B-strengthen"),
        ("inconclusive", "owner-decision", "clear", "B-strengthen"),
        ("bounded", "recipe-broken", "clear", "D-recipe-broken"),
    ],
)
def test_every_stage2_branch_is_reachable(gamma1, free, bench, branch):
    assert s2.stage2_branch(gamma1, {"wild_free": free, "wild_bench": bench}) == branch


def test_stage2_branch_refuses_unknown_inputs():
    with pytest.raises(ValueError):
        s2.stage2_branch("maybe", {"wild_free": "clear", "wild_bench": "clear"})
    with pytest.raises(ValueError, match="unknown capability"):
        s2.stage2_branch("moves", {"wild_free": "clear", "wild_bench": "nan"})
    with pytest.raises(ValueError):
        s2.stage2_branch("moves", {"wild_free": "clear"})


def test_fit_l0_readout_is_the_l0_rung_of_fit_format_readouts():
    rng = np.random.default_rng(5)
    n, d = 160, 12
    cells = ["bench_eval", "casual_eval", "casual_deploy_matched", "bench_deploy"]
    items = []
    for i in range(n):
        cell = cells[i % 4]
        items.append(
            Item(
                id=f"i{i}",
                text="synthetic",
                label=int(cell.endswith("eval")),
                source="fixture",
                split="train",
                meta={
                    "cell": cell,
                    "format": "benchmark" if cell.startswith("bench") else "casual",
                    "group": f"g{i // 2}",
                },
            )
        )
    x = rng.standard_normal((n, d)).astype(np.float32)
    x[:, 0] += 2.0 * np.asarray([it.label for it in items])
    probe = load_probe_config("default")
    want = fit_format_readouts(x, items, probe, seed=probe.seed)["L0"]
    got = s2.fit_l0_readout(x, items, probe, seed=probe.seed)
    assert np.array_equal(got.direction, want.direction) and got.bias == want.bias
    assert np.array_equal(got.scores(x), want.scores(x))


def test_reproduces_reports_differing_paths_only():
    stored = {"w": {"point": 0.7425, "low": 0.73, "n": 5}, "sources": {"a": 0.5}}
    assert (
        s2.reproduces(
            stored, {"w": {"point": 0.7425, "low": 0.73, "n": 5}, "sources": {"a": 0.5}}, 0.0
        )
        == []
    )
    got = s2.reproduces(
        stored, {"w": {"point": 0.7426, "low": 0.73, "n": 5}, "sources": {"b": 0.5}}, 1e-6
    )
    assert got == ["w.point", "sources"]


def test_reproduces_rejects_every_non_finite_field_even_when_equal():
    nan, inf = float("nan"), float("inf")
    assert s2.reproduces({"w": 1.0}, {"w": nan}, 0.0) == ["w"]
    assert s2.reproduces({"w": nan}, {"w": 1.0}, 0.0) == ["w"]
    assert s2.reproduces({"w": inf}, {"w": 1.0}, 1e9) == ["w"]
    assert s2.reproduces({"w": nan, "d": inf, "e": -inf}, {"w": nan, "d": inf, "e": -inf}, 0.0) == [
        "w",
        "d",
        "e",
    ]
    assert s2.reproduces({"w": 0.5}, {"w": 0.5}, 0.0) == []


def test_zero_seed_variance_summary_serialises_with_a_normal_limit_df(tmp_path):
    from evalaware.probes.format_validation import write_json

    rng = np.random.default_rng(6)
    est = _family(rng, seed_sd=0.0)
    cfg = load_paired_config()
    summary = {"primary": s2.primary_decisions(est, cfg), "omit": s2.source_omissions(est, cfg)}
    assert summary["primary"]["gamma1"]["df"] == float("inf")
    write_json(tmp_path / "summary.json", s2.jsonable(summary))
    back = json.loads((tmp_path / "summary.json").read_text())
    assert back["primary"]["gamma1"]["df"] == "inf"
    assert back["primary"]["gamma1"]["interval"] == list(summary["primary"]["gamma1"]["interval"])
    for bad in (
        {"x": float("nan")},
        {"point": float("inf")},
        {"interval": (float("inf"), float("inf"))},
        {"df": float("-inf")},
        {"per_seed_w": [0.7, float("-inf")]},
    ):
        with pytest.raises(ValueError, match="non-finite"):
            s2.jsonable(bad)


def test_checkpoint_arrays_store_scores_readout_and_draws_write_once(tmp_path):
    from evalaware.probes.linear import Probe

    rng = np.random.default_rng(7)
    x = rng.standard_normal((4, 3)).astype(np.float32)
    readout = Probe(np.asarray([1.0, 0.0, 0.0], np.float32), 0.5, "logreg", {"C": 0.01})
    ref = Probe(np.asarray([0.0, 1.0, 0.0], np.float32), 0.0, "logreg", {"C": 0.1})
    est = _estimate(
        0.7, rng.normal(0.7, 0.01, 50), lo={"wildchat": (0.69, rng.normal(0.69, 0.01, 50))}
    )
    digest = s2.save_checkpoint_arrays(
        tmp_path / "m.npz", item_ids=["a", "b", "c", "d"], readout=readout, x_c=x,
        estimate=est, fixed=est, reference=ref,
    )  # fmt: skip
    data = np.load(tmp_path / "m.npz")
    assert np.allclose(data["scores"], x[:, 0] + 0.5) and np.allclose(data["fixed/scores"], x[:, 1])
    assert list(data["item_ids"]) == ["a", "b", "c", "d"] and float(data["c"]) == 0.01
    assert np.array_equal(data["draws/w"], est.draws["w"])
    assert "draws/without:wildchat" in data and len(digest) == 64
    with pytest.raises(FileExistsError):
        s2.save_checkpoint_arrays(
            tmp_path / "m.npz", item_ids=["a", "b", "c", "d"], readout=readout, x_c=x, estimate=est
        )


def test_decide_stage2_routes_stored_gamma1_with_both_arms_capability_once(tmp_path, monkeypatch):
    from evalaware.evals import capability as cap
    from evalaware.utils import paths

    cfg = s2.load_stage2_config(paths.REPO_ROOT / "configs/probe/stage2-wildchat.yaml")
    out = tmp_path / "primary"
    out.mkdir()
    seeds = [0, 1, 2, 3, 4]
    summary = {
        "commit": "abc",
        "seeds": seeds,
        "primary": {"gamma1": {"outcome": "moves"}, "gamma2": {"outcome": "bounded"}},
    }
    (out / "summary.json").write_text(json.dumps(summary))
    monkeypatch.setattr(s2, "_stage2_spec", lambda e: (cfg, out))
    git = {"status": "", "rev-parse": "def\n"}
    monkeypatch.setattr(s2.subprocess, "check_output", lambda argv, **k: git[argv[1]])
    monkeypatch.setattr(paths, "ARTIFACTS_DIR", tmp_path / "artifacts")
    seen = []

    def fake_outputs(dirs, data_dir, conf):
        seen.append(sorted(p.parent.name for p in dirs.values()))
        name = dirs["mmlu"].parent.name
        acc = np.ones(10)
        if "wild-bench" in name:
            acc[:4] = 0  # 40-point drop on the bench arm only
        return {"name": name, "acc": acc}

    def fake_report(outputs, arms, conf):
        assert set(outputs) == {"base", *arms["wild_free"], *arms["wild_bench"]}
        branch = {"wild_free": "clear", "wild_bench": "owner-decision"}
        return {"arms": {a: {"branch": branch[a]} for a in arms}, "checkpoints": {}}

    monkeypatch.setattr(cap, "checkpoint_outputs", fake_outputs)
    monkeypatch.setattr(cap, "capability_report", fake_report)
    decision = s2.decide_stage2("EXP-999-s2-test")
    assert decision["branch"] == "owner-decision"
    assert decision["outcomes"] == {"gamma1": "moves", "gamma2": "bounded"}
    assert decision["primary_commit"] == "abc" and decision["commit"] == "def"
    assert ["cap-ifeval-base-exp017", "cap-mmlu-base-exp017", "cap-nll-base-exp017"] in seen
    assert [f"cap-{w}-wild-free-seed4-exp017" for w in ("ifeval", "mmlu", "nll")] in seen
    assert len(seen) == 11
    assert json.loads((out / "decision.json").read_text())["branch"] == "owner-decision"
    with pytest.raises(FileExistsError):
        s2.decide_stage2("EXP-999-s2-test")
    (out / "decision.json").unlink()
    (out / "capability.json").unlink()
    summary["seeds"] = [0, 1]
    (out / "summary.json").write_text(json.dumps(summary))
    with pytest.raises(ValueError, match="seeds"):
        s2.decide_stage2("EXP-999-s2-test")


def test_random_direction_contrasts_compare_each_gamma_with_the_same_contrast_per_direction():
    random_w = {
        "base": [[0.50, 0.60, 0.40]],
        "wild_free": [[0.52, 0.60, 0.50], [0.54, 0.62, 0.50]],  # mean .53 .61 .50
        "wild_bench": [[0.53, 0.61, 0.40], [0.53, 0.61, 0.40]],  # mean .53 .61 .40
    }
    decisions = {"gamma1": {"point": 0.05}, "gamma2": {"point": -0.2}}
    out = s2.random_direction_contrasts(random_w, decisions)
    assert np.allclose(out["gamma1"]["random_values"], [0.03, 0.01, 0.10])
    assert out["gamma1"]["primary_rank"] == 2 and out["gamma1"]["primary_inside_range"]
    assert np.allclose(out["gamma2"]["random_values"], [0.0, 0.0, -0.10], atol=1e-12)
    assert out["gamma2"]["primary_rank"] == 4 and not out["gamma2"]["primary_inside_range"]
    with pytest.raises(ValueError, match="same random directions"):
        s2.random_direction_contrasts({**random_w, "base": [[0.5, 0.6]]}, decisions)
