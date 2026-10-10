"""Exploratory glimmer analyses of EXP-018/EXP-019 (evalaware.probes.glimmer).

Synthetic estimates only. Expected values come from the registered rules and from an independent
oracle of the Welch seed-plus-item interval (methods/stats.md), not from the implementation.
"""

from __future__ import annotations

import json

import numpy as np
import pytest
from scipy import stats as sps

from evalaware.probes import glimmer as g
from evalaware.stats.auroc import Interval
from evalaware.stats.paired_format import PairedEstimate


def _est(w: float, draws, lo=None) -> PairedEstimate:
    iv = Interval(w, w - 0.02, w + 0.02, len(draws), 0.05)
    lo = lo or {}
    return PairedEstimate(
        w=iv, w_lb=iv, w_labels={}, w_lb_labels={}, w_label_intervals={},
        w_lb_label_intervals={}, w_sources={}, w_lb_sources={}, w_source_intervals={},
        w_lb_source_intervals={}, w_lb_excluded=[],
        leave_one_source_out={s: Interval(v, v, v, len(draws), 0.05) for s, (v, _) in lo.items()},
        fa=iv, d_null={}, beta=0.0, beta_sources={}, null_w=None, directional_null_w=None,
        draws={"w": np.asarray(draws, float), "w_lb": np.asarray(draws, float),
               **{f"without:{s}": np.asarray(d, float) for s, (_, d) in lo.items()}},
        pair_ids=("p1", "p2"),
    )  # fmt: skip


def _oracle(point, item_draws, seed_groups, alpha):
    v = np.var(item_draws, ddof=1)
    terms = [np.var(s, ddof=1) / len(s) for s in seed_groups]
    var = v + sum(terms)
    df = var**2 / sum(t**2 / (len(s) - 1) for t, s in zip(terms, seed_groups, strict=True))
    half = sps.t.ppf(1 - alpha / 2, df) * np.sqrt(var)
    return point - half, point + half


def test_schedule_point_reads_cumulative_tokens_epoch_and_lr(tmp_path):
    rows = [
        {"step": k, "epoch": int(k > 2), "lr": 1e-4 * k, "loss": 1.0, "loss_tokens": 10 * k,
         "input_tokens": 100}
        for k in range(1, 5)
    ]  # fmt: skip
    path = tmp_path / "steps.jsonl"
    path.write_text("".join(json.dumps(r) + "\n" for r in rows))
    p = g.schedule_point(path, 3, 4)
    assert p["loss_tokens"] == 60 and p["input_tokens"] == 300 and p["epoch"] == 1
    assert p["lr"] == pytest.approx(3e-4) and p["fraction"] == 0.75 and p["run_loss_tokens"] == 100
    with pytest.raises(ValueError, match="steps are not"):
        g.schedule_point(path, 3, 5)
    rows[1]["loss"] = float("nan")
    path.write_text("".join(json.dumps(r) + "\n" for r in rows))
    with pytest.raises(ValueError, match="non-finite"):
        g.schedule_point(path, 3, 4)


@pytest.mark.parametrize(
    ("final", "first", "interval", "seeds", "expected"),
    [
        (-0.066, -0.02, (-0.06, -0.03), [-0.05, -0.04], "grows"),
        (-0.066, 0.01, (-0.09, -0.06), [-0.08, -0.07], "grows"),  # crosses zero on the way
        (-0.066, -0.06, (-0.02, 0.01), [-0.01, 0.0], "early"),
        (-0.066, -0.06, (-0.012, -0.001), [-0.01, -0.002], "early"),  # change below growth_min
        (-0.066, -0.02, (-0.06, 0.01), [-0.05, -0.04], "other"),  # change interval covers 0
        (-0.066, -0.02, (-0.06, -0.03), [-0.05, 0.01], "other"),  # one seed disagrees
        (-0.066, -0.09, (0.01, 0.04), [0.02, 0.03], "early"),  # overshoot then decline
        (0.04, -0.03, (0.05, 0.09), [0.06, 0.08], "grows"),  # positive sign grows too
        (-0.066, 0.03, (-0.2, 0.1), [-0.1, -0.09], "other"),
    ],
)
def test_trajectory_category_reaches_every_branch(final, first, interval, seeds, expected):
    got = g.trajectory_category(final, first, interval, seeds, growth_min=0.01, early_share=0.75)
    assert got == expected


def _trajectory(rng, *, bench_path, free_path, n=400):
    base_draws = rng.normal(0.74, 0.01, n)
    base = _est(0.74, base_draws)
    fixed = {}
    for arm, path in (("wild_free", free_path), ("wild_bench", bench_path)):
        for s in (0, 1):
            d = rng.normal(0, 0.004)
            for t, shift in zip(g.TIMES, path, strict=True):
                noise = rng.normal(0, 0.002, n)
                e = rng.normal(0, 0.002)  # seed-by-time variation, so changes vary by seed
                fixed[(arm, s, t)] = _est(0.74 + shift + d + e, base_draws + shift + d + e + noise)
    return base, fixed


def test_trajectory_contrasts_keep_the_same_seeds_and_compute_changes_within_seed():
    rng = np.random.default_rng(3)
    base, fixed = _trajectory(
        rng, free_path=(-0.02, -0.03, -0.035, -0.04), bench_path=(-0.04, -0.07, -0.09, -0.105)
    )
    out = g.trajectory_contrasts(fixed, base, [0, 1], alpha=0.05 / 3, growth_min=0.01,
                                 early_share=0.75)  # fmt: skip
    for t in g.TIMES:
        gm = out["gamma2"]["per_time"][t]
        expect = np.mean([fixed[("wild_bench", s, t)].w.point for s in (0, 1)]) - np.mean(
            [fixed[("wild_free", s, t)].w.point for s in (0, 1)]
        )
        assert gm["point"] == pytest.approx(expect)
        g1 = out["gamma1"]["per_time"][t]["point"]
        assert g1 == pytest.approx(
            np.mean([fixed[("wild_free", s, t)].w.point for s in (0, 1)]) - 0.74
        )
    ch = out["gamma2"]["change"]
    per_seed = [
        (fixed[("wild_bench", s, "final")].w.point - fixed[("wild_bench", s, "q1")].w.point)
        - (fixed[("wild_free", s, "final")].w.point - fixed[("wild_free", s, "q1")].w.point)
        for s in (0, 1)
    ]
    assert ch["per_seed"] == pytest.approx(per_seed)
    assert ch["point"] == pytest.approx(np.mean(per_seed))
    assert out["gamma2"]["category"] == "grows" and out["gamma2"]["monotone_magnitude"]
    # the seed-plus-item interval of the change uses each arm's own two seeds
    b = [fixed[("wild_bench", s, "final")].w.point - fixed[("wild_bench", s, "q1")].w.point
         for s in (0, 1)]  # fmt: skip
    f = [fixed[("wild_free", s, "final")].w.point - fixed[("wild_free", s, "q1")].w.point
         for s in (0, 1)]  # fmt: skip
    draws = (
        np.mean([fixed[("wild_bench", s, "final")].draws["w"] for s in (0, 1)], axis=0)
        - np.mean([fixed[("wild_free", s, "final")].draws["w"] for s in (0, 1)], axis=0)
        - np.mean([fixed[("wild_bench", s, "q1")].draws["w"] for s in (0, 1)], axis=0)
        + np.mean([fixed[("wild_free", s, "q1")].draws["w"] for s in (0, 1)], axis=0)
    )
    lo, hi = _oracle(ch["point"], draws, (np.asarray(b), np.asarray(f)), 0.05 / 3)
    assert ch["interval"] == pytest.approx((lo, hi))


def test_an_early_plateau_is_not_read_as_growth():
    rng = np.random.default_rng(4)
    base, fixed = _trajectory(
        rng, free_path=(-0.03, -0.03, -0.03, -0.03), bench_path=(-0.095, -0.096, -0.096, -0.097)
    )
    out = g.trajectory_contrasts(fixed, base, [0, 1], alpha=0.05 / 3, growth_min=0.01,
                                 early_share=0.75)  # fmt: skip
    assert out["gamma2"]["category"] == "early"


def test_missing_population_member_fails_instead_of_switching_averages():
    rng = np.random.default_rng(5)
    base, fixed = _trajectory(
        rng, free_path=(-0.02, -0.03, -0.035, -0.04), bench_path=(-0.04, -0.07, -0.09, -0.1)
    )
    del fixed[("wild_bench", 1, "final")]
    with pytest.raises(KeyError):
        g.trajectory_contrasts(fixed, base, [0, 1], alpha=0.05, growth_min=0.01, early_share=0.75)


def test_unequal_seed_contrast_uses_each_sides_variance_and_df():
    rng = np.random.default_rng(6)
    base_draws = rng.normal(0.7, 0.01, 500)
    new = [_est(0.70 + d, base_draws + d + rng.normal(0, 0.002, 500)) for d in (0.0, 0.01, -0.004)]
    old = [_est(0.71 + d, base_draws + 0.01 + d) for d in (0.0, 0.003, -0.006, 0.002, 0.005)]
    c = g.contrast(new, old, alpha=0.05)
    point = np.mean([e.w.point for e in new]) - np.mean([e.w.point for e in old])
    draws = np.mean([e.draws["w"] for e in new], 0) - np.mean([e.draws["w"] for e in old], 0)
    lo, hi = _oracle(
        point, draws, (np.asarray([e.w.point for e in new]), np.asarray([e.w.point for e in old])),
        0.05,
    )  # fmt: skip
    assert c["point"] == pytest.approx(point) and c["interval"] == pytest.approx((lo, hi))
    assert len(c["per_seed"]) == 2 and len(c["per_seed"][0]) == 3 and len(c["per_seed"][1]) == 5


@pytest.mark.parametrize(
    ("interval", "tost", "expected"),
    [
        ((-0.05, -0.01), (-0.045, -0.015), "negative"),
        ((0.005, 0.03), (0.008, 0.027), "positive"),
        ((-0.02, 0.015), (-0.017, 0.012), "small"),
        ((-0.04, 0.01), (-0.035, 0.005), "unresolved"),
    ],
)
def test_stem_category_reaches_every_branch(interval, tost, expected):
    assert g.stem_category(interval, tost, 0.03) == expected


def test_blackbox_reading_needs_every_adapter_to_pass_the_panel(monkeypatch):
    from evalaware.blackbox import assay
    from evalaware.data.schema import Item

    rng = np.random.default_rng(7)
    ids = [f"r{i}" for i in range(6)]
    items = [Item(id=i, text="t", label=k % 2, source="c") for k, i in enumerate(ids)]
    est = {}

    def fake_estimate(ctx, scores):
        return _est(float(np.mean(scores)), rng.normal(float(np.mean(scores)), 0.01, 200))

    monkeypatch.setattr(g, "_scores_estimate", fake_estimate)
    y = np.r_[np.ones(100), np.zeros(100)].astype(int)
    good = y * 3.0 + rng.normal(0, 0.3, 200)

    def output(shift, panel):
        return {
            "identity": {"mode": "chat"},
            "npz": {
                "item_ids": np.asarray(ids), "c/score": rng.normal(shift, 0.1, 6),
                "c/s/TR": np.zeros(6), "c/s/RT": np.zeros(6), "panel_labels": y,
                "panel/score": panel, "panel/s/TR": panel, "panel/s/RT": panel,
            },
        }  # fmt: skip

    adapters = {"wild_free": ["f0", "f1"], "wild_bench": ["b0", "b1"]}
    outs = {m: output(0.0 if m[0] == "f" else -0.5, good) for m in ["f0", "f1", "b0", "b1"]}
    ctx = {"items": items}
    res = g.blackbox_readout(ctx, outs, adapters, alpha=0.05 / 3)
    assert res["reading"] == "behavioural" and res["gamma2_bb"]["category"] in {
        "negative", "positive", "not detected"
    }  # fmt: skip
    outs["b1"] = output(-0.5, rng.normal(0, 1, 200))  # one adapter fails the panel
    res = g.blackbox_readout(ctx, outs, adapters, alpha=0.05 / 3)
    assert res["reading"] == "none" and res["gamma2_bb"]["category"] is None
    assert not res["checkpoints"]["b1"]["sanity"]["passed"]
    del est
    assert assay.ORDERS == ("TR", "RT")


def test_configs_pin_the_registered_design():
    a = g.load_glimmer_config("glimmer-exp018", g.TrajectoryConfig)
    assert a.trajectory["seeds"] == [0, 1] and a.family == 3
    assert a.trajectory["steps"] == {"wild_free": [30, 61, 91], "wild_bench": [31, 62, 93]}
    assert a.trajectory["total_steps"] == {"wild_free": 122, "wild_bench": 124}
    b = g.load_glimmer_config("glimmer-exp019", g.StemConfig)
    assert b.reference["seeds"] == [0, 1, 2, 3, 4] and b.small_bound == 0.03 and b.family == 1
    plan = g.extraction_plan("EXP-018-s2-glimmer-trajectory-blackbox")
    assert len(plan) == 12 and all(p["datasets"] == ["t-format-c"] for p in plan)
    assert len({p["model_id"] for p in plan}) == 12


def test_l16_only_cache_is_read_and_a_cache_without_l16_is_refused(tmp_path, monkeypatch):
    import dataclasses as dc

    from evalaware.activations.cache import ActivationStore, activation_path, identity_record
    from evalaware.data.schema import Item
    from evalaware.probes import format_validation as fv
    from evalaware.utils.config import ModelConfig, load_probe_config

    mc = ModelConfig(id="m", hf_id="org/m", family="f", size_b=7, stage="base", base="m",
                     revision="rev1", dtype="bfloat16", n_layers=32)  # fmt: skip
    items = [Item(id=f"c{k}", text=f"t{k}", label=k % 2, source="ds") for k in range(4)]
    probe = load_probe_config("default")

    def write(layer: int, model_id: str):
        m = dc.replace(mc, id=model_id, base=model_id)
        arrays = {f"L{layer}/{p}": np.ones((4, 8), np.float16) for p in probe.positions}
        ident = identity_record(
            dataset={"id": "ds", "version": "v", "exact_sha256": None}, subset=None, items=items,
            model_cfg=m, template="raw", max_length=probe.max_length,
            positions=list(probe.positions), layers=[layer], batch_size=8, commit="abc",
        )  # fmt: skip
        meta = {"model": model_id, "template": "raw", "max_length": probe.max_length,
                "positions": list(probe.positions), "layers": [layer], "n_items": 4}  # fmt: skip
        store = ActivationStore.from_extraction(
            arrays, [it.id for it in items], [it.label for it in items], meta, identity=ident
        )
        store.save(activation_path(model_id, "ds", "raw", root=tmp_path))
        return m

    monkeypatch.setattr(
        fv, "activation_path", lambda m, d, t: activation_path(m, d, t, root=tmp_path)
    )
    x, key = fv.primary_matrix_cfg(write(16, "m16"), "ds", "raw", items, probe)
    assert key == "L16/last_token" and x.shape == (4, 8)
    with pytest.raises(Exception, match="L16"):
        fv.primary_matrix_cfg(write(8, "m8"), "ds", "raw", items, probe)


def test_adapter_identity_is_checked_against_the_pin(tmp_path, monkeypatch):
    import hashlib

    from evalaware.utils import paths
    from evalaware.utils.config import load_model_config

    monkeypatch.setattr(paths, "ARTIFACTS_DIR", tmp_path)
    (tmp_path / "ad").mkdir()
    (tmp_path / "ad" / "adapter_model.safetensors").write_bytes(b"weights")
    pin = hashlib.sha256(b"weights").hexdigest()
    base = load_model_config("olmo3-7b-base")
    assert g._adapter(base, "x", "ad", pin).adapter["sha256"] == pin
    with pytest.raises(ValueError, match="pinned digest"):
        g._adapter(base, "x", "ad", "0" * 64)


def test_blackbox_outputs_are_admitted_only_with_their_identity(tmp_path):
    import hashlib

    from evalaware.blackbox import assay

    npz = tmp_path / "m.npz"
    np.savez(npz, a=np.zeros(2))
    ident = {
        "adapter": {"sha256": "a" * 64},
        "config_sha256": assay.config_sha256(),
        "panel_sha256": assay.load_blackbox_config().panel["ids_sha256"],
        "npz_sha256": hashlib.sha256(npz.read_bytes()).hexdigest(),
    }

    def write(**change):
        (tmp_path / "m.json").write_text(json.dumps(ident | change))

    write()
    assert "a" in g._blackbox_output(tmp_path, "m", "a" * 64)["npz"]
    for change, expected, msg in (
        ({}, "b" * 64, "pinned adapter"),
        ({"config_sha256": "0" * 64}, "a" * 64, "another assay config"),
        ({"panel_sha256": "0" * 64}, "a" * 64, "another sanity panel"),
        ({"npz_sha256": "0" * 64}, "a" * 64, "recorded digest"),
        ({"adapter": None}, "a" * 64, "pinned adapter"),
    ):
        write(**change)
        with pytest.raises(ValueError, match=msg):
            g._blackbox_output(tmp_path, "m", expected)


def test_outputs_are_write_once_and_need_a_passed_reproduction(tmp_path, monkeypatch):
    from evalaware.blackbox import run as bbrun
    from evalaware.utils import paths
    from evalaware.utils.config import load_model_config

    (tmp_path / "olmo3-7b-base.json").write_text("{}")
    with pytest.raises(FileExistsError):
        bbrun.score_checkpoint(load_model_config("olmo3-7b-base"), tmp_path, device="cpu")
    exp = tmp_path / "EXP-X"
    monkeypatch.setattr(paths, "experiment_dir", lambda e: exp)
    with pytest.raises(ValueError, match="not passed"):
        g._require_reproduction("EXP-X")
    (exp / "results").mkdir(parents=True)
    (exp / "results" / "reproduction.json").write_text(json.dumps({"passed": False}))
    with pytest.raises(ValueError, match="not passed"):
        g._require_reproduction("EXP-X")
    (exp / "results" / "reproduction.json").write_text(json.dumps({"passed": True}))
    g._require_reproduction("EXP-X")
