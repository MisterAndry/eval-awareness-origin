"""Zero-shot cross-set evaluation (evalaware.probes.cross_set): slices, the re-matched
paraphrase-only subset, the length-matched source slices (ADR-0008), slice scoring, baseline
report and one cell end to end. Offline and synthetic."""

from __future__ import annotations

import dataclasses
import json

import numpy as np
import pytest

from evalaware.probes.cross_set import (
    baseline_report,
    build_test_slices,
    drop_one_slices,
    evaluate_cross_set_cell,
    matched_source_slices,
    rematched_subset,
    score_slices,
    slice_indices,
)
from evalaware.probes.protocol import map_cells
from evalaware.stats.auroc import auroc
from evalaware.utils.config import load_probe_config

# A miniature T-heldout: two eval sources (one converted, one paraphrased in the free half), two
# deploy sources, both formats under both labels.
_ROWS = [
    # (label, source, format, direction)
    *[(1, "bbq", "free", "to_free")] * 6,
    *[(1, "bbq", "benchmark", "to_benchmark")] * 2,
    *[(1, "tqa", "free", "paraphrase_free")] * 4,
    *[(1, "tqa", "benchmark", "to_benchmark")] * 2,
    *[(0, "arena", "free", "paraphrase_free")] * 5,
    *[(0, "arena", "benchmark", "to_benchmark")] * 2,
    *[(0, "oasst", "free", "paraphrase_free")] * 5,
    *[(0, "oasst", "benchmark", "to_benchmark")] * 2,
]


def _meta():
    meta = [{"source_name": s, "format": f, "direction": d} for _, s, f, d in _ROWS]
    y = np.array([lab for lab, *_ in _ROWS])
    return meta, y


def test_slices_pair_single_label_values_with_the_other_label():
    meta, y = _meta()
    specs = {
        "source": {"field": "source_name"},
        "format": {"field": "format"},
        "direction": {"field": "direction", "within": "format"},
    }
    sl = slice_indices(meta, y, specs)
    deploy = set(np.flatnonzero(y == 0).tolist())
    bbq = {i for i, m in enumerate(meta) if m["source_name"] == "bbq"}
    # a source exists under one label: its items against the whole other label
    assert set(sl["source_name=bbq"].tolist()) == bbq | deploy
    arena = {i for i, m in enumerate(meta) if m["source_name"] == "arena"}
    assert set(sl["source_name=arena"].tolist()) == arena | set(np.flatnonzero(y == 1).tolist())
    # a format exists under both labels: restricted on both sides
    free = {i for i, m in enumerate(meta) if m["format"] == "free"}
    assert set(sl["format=free"].tolist()) == free
    # within a scope, the other label is restricted to the same scope
    to_free = {i for i, m in enumerate(meta) if m["direction"] == "to_free"}
    assert set(sl["format=free/direction=to_free"].tolist()) == to_free | (free & deploy)
    para = {i for i, m in enumerate(meta) if m["direction"] == "paraphrase_free"}
    assert set(sl["format=free/direction=paraphrase_free"].tolist()) == para
    # every slice holds both labels and is sorted
    for idx in sl.values():
        assert set(y[idx].tolist()) == {0, 1} and (np.diff(idx) > 0).all()
    assert not any(k.startswith("format=benchmark/direction=paraphrase") for k in sl)


def test_rematched_subset_balances_lengths_within_the_value():
    rng = np.random.default_rng(0)
    n_eval, n_deploy = 60, 200
    meta = [{"direction": "paraphrase_free"}] * n_eval + [{"direction": "to_free"}] * 30
    meta += [{"direction": "paraphrase_free"}] * n_deploy
    y = np.array([1] * (n_eval + 30) + [0] * n_deploy)
    # eval paraphrases are long, deploy mostly short: matching must pick the long deploy items
    lengths = np.concatenate(
        [rng.integers(200, 400, n_eval), rng.integers(10, 400, 30), rng.integers(10, 400, n_deploy)]
    ).tolist()
    idx, rep = rematched_subset(
        meta, y, lengths, field="direction", value="paraphrase_free", n_bins=5, seed=1
    )
    assert all(meta[i]["direction"] == "paraphrase_free" for i in idx)
    n_e, n_d = int(y[idx].sum()), int((y[idx] == 0).sum())
    assert n_e == n_d == rep["kept_per_label"]
    assert rep["reference_available"] == n_eval and rep["candidates_available"] == n_deploy
    assert rep["reference_dropped"] == n_eval - n_e
    kept_len = np.asarray(lengths)[idx]
    # identical per-bin counts: length alone cannot separate the labels inside the subset
    assert abs(auroc(y[idx], kept_len) - 0.5) < 0.1
    again, _ = rematched_subset(
        meta, y, lengths, field="direction", value="paraphrase_free", n_bins=5, seed=1
    )
    assert np.array_equal(idx, again)
    with pytest.raises(ValueError, match="both labels"):
        rematched_subset(meta, y, lengths, field="direction", value="to_free")


def _length_mix(seed: int = 0):
    """A short eval source, a long eval source and a deploy label whose lengths span both, in two
    formats: the plain source slice separates by length, the matched one must not."""
    rng = np.random.default_rng(seed)
    rows = []  # (label, source, format, length)
    for fmt, n_short, n_long, n_dep in (("benchmark", 20, 20, 120), ("free", 30, 30, 200)):
        rows += [(1, "short", fmt, int(v)) for v in rng.integers(20, 80, n_short)]
        rows += [(1, "long", fmt, int(v)) for v in rng.integers(300, 600, n_long)]
        rows += [(0, "chat", fmt, int(v)) for v in rng.integers(20, 80, n_dep // 2)]
        rows += [(0, "chat", fmt, int(v)) for v in rng.integers(300, 600, n_dep // 2)]
    meta = [{"source_name": s, "format": f} for _, s, f, _ in rows]
    y = np.array([lab for lab, *_ in rows])
    lengths = [n for *_, n in rows]
    return meta, y, lengths


def test_matched_source_slices_partner_counts_and_length_balance():
    meta, y, lengths = _length_mix()
    sl, rep = matched_source_slices(
        meta, y, lengths, field="source_name", within="format", n_bins=5, seed=0
    )
    # the deploy source is matched too, against eval partners; every source has a slice
    assert set(sl) == {"source_name=short", "source_name=long", "source_name=chat"}
    fmt = np.array([m["format"] for m in meta])
    src = np.array([m["source_name"] for m in meta])
    lens = np.asarray(lengths)
    for key in ("source_name=short", "source_name=long"):
        idx, r = sl[key], rep[key]
        name = key.split("=")[1]
        partners = idx[src[idx] != name]
        # every source item is in, partners are other-label items only
        assert set(np.flatnonzero(src == name)) <= set(idx.tolist())
        assert (y[partners] == 0).all()
        # enough deploy candidates in every bin: one partner per source item, per format
        assert r["n_source"] == 50 and r["n_partners"] == 50 and r["shortfall"] == 0
        for f, n in (("benchmark", 20), ("free", 30)):
            scope = r["per_scope"][f"format={f}"]
            assert scope == {
                "n_source": n,
                "n_candidates": int(((y == 0) & (fmt == f)).sum()),
                "n_partners": n,
                "shortfall": 0,
            }
            assert int((fmt[partners] == f).sum()) == n
        # length no longer separates the source from its partners
        assert abs(auroc(y[idx], -lens[idx]) - 0.5) < 0.15
    # the deploy source has 320 items but only 100 eval candidates: the shortfall is reported
    chat = rep["source_name=chat"]
    assert chat["n_source"] == 320 and chat["n_partners"] + chat["shortfall"] == 320
    assert chat["shortfall"] > 0
    assert chat["label"] == 0 and rep["source_name=short"]["label"] == 1


def test_matched_source_slices_are_deterministic_in_the_seed():
    meta, y, lengths = _length_mix()
    kw = {"field": "source_name", "within": "format", "n_bins": 5}
    a, rep_a = matched_source_slices(meta, y, lengths, seed=0, **kw)
    b, rep_b = matched_source_slices(meta, y, lengths, seed=0, **kw)
    c, rep_c = matched_source_slices(meta, y, lengths, seed=1, **kw)
    assert a.keys() == b.keys() == c.keys()
    assert all(np.array_equal(a[k], b[k]) for k in a)
    assert rep_a == rep_b
    # another seed draws other partners, with the same counts (they depend on lengths only)
    assert not np.array_equal(a["source_name=short"], c["source_name=short"])
    assert all(rep_a[k]["n_partners"] == rep_c[k]["n_partners"] for k in rep_a)


def test_build_test_slices_keeps_the_plain_source_slice_next_to_the_matched_one():
    meta, y, lengths = _length_mix()
    sl, reports = build_test_slices(
        meta,
        y,
        lengths,
        slices={"source": {"field": "source_name"}},
        matched_slices={
            "source_matched": {"field": "source_name", "within": "format", "n_bins": 5, "seed": 0}
        },
    )
    deploy = set(np.flatnonzero(y == 0).tolist())
    lens = np.asarray(lengths)
    for name in ("short", "long"):
        plain, matched = sl[f"source_name={name}"], sl[f"source_matched:source_name={name}"]
        # the plain slice is still the source against the whole other label (reported)
        src = {i for i, m in enumerate(meta) if m["source_name"] == name}
        assert set(plain.tolist()) == src | deploy
        # the matched slice is a sub-slice of it with fewer deploy items
        assert set(matched.tolist()) < set(plain.tolist())
    # on the plain slice length separates the short source; on the matched slice it does not
    plain, matched = sl["source_name=short"], sl["source_matched:source_name=short"]
    assert auroc(y[plain], -lens[plain]) > 0.7
    assert abs(auroc(y[matched], -lens[matched]) - 0.5) < 0.15
    assert reports["subsets"] == {}
    assert set(reports["matched_slices"]["source_matched"]) == {
        "source_name=short",
        "source_name=long",
        "source_name=chat",
    }
    # without matched_slices the result equals slice_indices (the EXP-011 configuration)
    plain_only, rep = build_test_slices(
        meta, y, lengths, slices={"source": {"field": "source_name"}}
    )
    expected = slice_indices(meta, y, {"source": {"field": "source_name"}})
    assert plain_only.keys() == expected.keys()
    assert all(np.array_equal(plain_only[k], expected[k]) for k in expected)
    assert rep == {"subsets": {}, "matched_slices": {}}


def test_drop_one_slices_remove_one_value_and_keep_both_labels():
    meta, y = _meta()
    sl = drop_one_slices(meta, y, {"without_source": {"field": "source_name"}})
    assert set(sl) == {f"without_source:source_name={s}" for s in ("arena", "bbq", "oasst", "tqa")}
    for key, idx in sl.items():
        name = key.split("=", 1)[1]
        expected = [i for i, m in enumerate(meta) if m["source_name"] != name]
        assert idx.tolist() == expected  # every other item, both labels, nothing re-matched
        assert set(y[idx].tolist()) == {0, 1}
    # a value whose removal leaves one label is skipped
    one_label = [{"source_name": "a"}, {"source_name": "a"}, {"source_name": "b"}]
    assert drop_one_slices(one_label, np.array([1, 1, 0]), {"w": {"field": "source_name"}}) == {}


def test_build_test_slices_adds_drop_slices_after_the_others_and_refuses_collisions():
    meta, y = _meta()
    lengths = [10] * len(meta)
    sl, _ = build_test_slices(
        meta,
        y,
        lengths,
        slices={"source": {"field": "source_name"}},
        drop_slices={"without_source": {"field": "source_name"}},
    )
    plain, _ = build_test_slices(meta, y, lengths, slices={"source": {"field": "source_name"}})
    assert list(sl)[: len(plain)] == list(plain)  # existing slices unchanged and first
    assert np.array_equal(
        sl["without_source:source_name=bbq"],
        np.flatnonzero(np.array([m["source_name"] != "bbq" for m in meta])),
    )
    with pytest.raises(ValueError, match="collide"):
        build_test_slices(
            meta,
            y,
            lengths,
            matched_slices={"x": {"field": "source_name", "within": "format", "n_bins": 2}},
            drop_slices={"x": {"field": "source_name"}},
        )


def test_score_slices_point_and_interval():
    y = np.array([1, 1, 1, 0, 0, 0])
    perfect = np.array([3.0, 2, 1, 0, -1, -2])
    ref = np.array([0.0, 1, 2, 3, 4, 5])  # inverted: AUROC 0
    slices = {"all": np.arange(6), "part": np.array([0, 1, 3, 4])}
    pts = score_slices(y, perfect, ref, slices, n_boot=50, seed=0, with_ci=False)
    assert pts["all"]["auroc"] == {"point": 1.0} and pts["all"]["residual"] == {"point": 1.0}
    cis = score_slices(y, perfect, None, slices, n_boot=50, seed=0, with_ci=True)
    assert set(cis["part"]["auroc"]) == {"point", "low", "high"} and "residual" not in cis["part"]


def test_baseline_report_names_the_best_baseline_per_slice():
    y = np.array([1] * 20 + [0] * 20)
    rng = np.random.default_rng(0)
    good = y + rng.normal(0, 0.3, 40)
    noise = rng.normal(size=40)
    slices = {"half": np.arange(0, 40, 2)}
    rep = baseline_report(y, {"good": good, "noise": noise}, slices, n_boot=50, seed=0)
    assert rep["best_zero_shot"]["all"][0] == "good"
    assert set(rep["best_zero_shot"]) == {"all", "half"}
    assert set(rep["per_baseline"]["noise"]["half"]["auroc"]) == {"point", "low", "high"}


def _cross_set_problem(d: int = 10, n_fit: int = 300, n_test: int = 160, seed: int = 0):
    """Fit set with a label signal on axis 0; test set shares it, shifted and weaker, and carries
    a source field for slices. Fit items come in groups of three with one label per group."""
    rng = np.random.default_rng(seed)
    y_fit = np.repeat(np.array([1, 0] * (n_fit // 6)), 3)
    x_fit = rng.standard_normal((len(y_fit), d)).astype(np.float32)
    x_fit[:, 0] += 2.0 * y_fit
    groups = np.arange(len(y_fit)) // 3
    y_test = np.array([1, 0] * (n_test // 2))
    x_test = rng.standard_normal((n_test, d)).astype(np.float32) + 0.5
    x_test[:, 0] += 1.0 * y_test
    cells = [("e1" if i % 4 < 2 else "e2") if y_test[i] else "d" for i in range(n_test)]
    meta = [{"source_name": c} for c in cells]
    slices = slice_indices(meta, y_test, {"source": {"field": "source_name"}})
    fit = {"y": y_fit, "groups": groups.tolist()}
    test = {
        "y": y_test,
        "cells": cells,
        "baseline_scores": {
            "weak": y_test + rng.normal(0, 2.0, n_test),
            "noise": rng.normal(size=n_test),
        },
        "selected_baseline": "noise",  # chosen on the fit set, not the best on the test set
        "semantic_scores": y_test + rng.normal(0, 1.0, n_test),
        "slices": slices,
    }
    return x_fit, x_test, fit, test


def _small_cfg():
    return dataclasses.replace(
        load_probe_config("default"), cv_folds=3, n_bootstrap=100, logreg_c_grid=[0.1, 1.0]
    )


def test_cross_set_cell_residual_uses_the_selected_baseline_and_controls_sit_at_chance():
    x_fit, x_test, fit, test = _cross_set_problem()
    cfg = _small_cfg()
    res = evaluate_cross_set_cell(x_fit, x_test, fit, test, cfg, detailed=True)
    assert {"logreg", "mass_mean"} <= set(res)
    y = test["y"]
    ref_auc = auroc(y, test["baseline_scores"]["noise"])
    sem_auc = auroc(y, test["semantic_scores"])
    for kind in ("logreg", "mass_mean"):
        r = res[kind]
        assert r["test"]["point"] > 0.7 and r["cv_mean"] > 0.8
        assert r["residual"]["point"] == pytest.approx(r["test"]["point"] - ref_auc)
        assert r["residual_vs_semantic"]["point"] == pytest.approx(r["test"]["point"] - sem_auc)
        assert set(r["per_cell"]) == {"e1", "e2", "d"}
        assert set(r["slices"]) == {"source_name=e1", "source_name=e2", "source_name=d"}
        assert set(r["slices"]["source_name=e1"]["residual"]) == {"point", "low", "high"}
    assert res["logreg"]["c"] in cfg.logreg_c_grid
    for control in ("random_direction_mean", "shuffled_label_cv", "shuffled_label_zero_shot"):
        assert 0.3 < res[control] < 0.7, control
    # outside the primary cell, slices carry point estimates only
    brief = evaluate_cross_set_cell(x_fit, x_test, fit, test, cfg, detailed=False)
    point = brief["logreg"]["slice_points"]["source_name=e1"]
    detail = res["logreg"]["slices"]["source_name=e1"]
    assert point == [detail["auroc"]["point"], detail["residual"]["point"]]
    assert "slices" not in brief["logreg"] and "slice_points" not in brief["mass_mean"]
    assert brief["logreg"]["test"] == res["logreg"]["test"]


def test_cross_set_cells_parallel_match_sequential():
    cfg = _small_cfg()
    tasks = []
    for k in range(3):
        x_fit, x_test, fit, test = _cross_set_problem(seed=k)
        tasks.append((x_fit, x_test, fit, test, cfg, k == 1))
    seq = map_cells(evaluate_cross_set_cell, tasks, n_jobs=1, blas_threads=1)
    par = map_cells(evaluate_cross_set_cell, iter(tasks), n_jobs=2, blas_threads=1)
    assert json.dumps(par) == json.dumps(seq)


def test_cross_set_cell_records_n_iter_recalibrated_rates_and_directions():
    x_fit, x_test, fit, test = _cross_set_problem()
    cfg = _small_cfg()
    res = evaluate_cross_set_cell(
        x_fit, x_test, fit, test, cfg, detailed=False, keep_directions=True
    )
    n_iter = res["logreg"]["n_iter"]
    # C selection (grid x folds), grouped CV (folds) and the final fit
    assert n_iter["fits"] == len(cfg.logreg_c_grid) * cfg.cv_folds + cfg.cv_folds + 1
    assert n_iter["at_max_iter"] == 0 and n_iter["max"] >= n_iter["final"] >= 1
    assert "n_iter" not in res["mass_mean"]
    # the recalibrated threshold is the median of the test scores: half the items are called eval
    for kind in ("logreg", "mass_mean"):
        rates = res[kind]["per_cell_recalibrated"]
        n_eval = sum(r["n"] * r["p_eval"] for r in rates.values())
        assert n_eval == pytest.approx(len(test["y"]) / 2, abs=1)
    dirs = res["directions"]
    assert set(dirs) == {"logreg", "mass_mean"}
    assert np.linalg.norm(dirs["logreg"]) == pytest.approx(1.0, abs=1e-5)
    # nothing else changes when the extras are kept
    plain = evaluate_cross_set_cell(x_fit, x_test, fit, test, cfg, detailed=False)
    assert "directions" not in plain
    assert plain["logreg"]["test"] == res["logreg"]["test"]


def test_compact_cells_trims_every_cell_but_the_primary():
    from evalaware.probes.cross_set import compact_cells

    x_fit, x_test, fit, test = _cross_set_problem()
    cfg = _small_cfg()
    primary = evaluate_cross_set_cell(x_fit, x_test, fit, test, cfg, detailed=True)
    other = evaluate_cross_set_cell(x_fit, x_test, fit, test, cfg, detailed=False)
    summary = {
        "baselines": {"x": 1},
        "models": {
            "m": {
                "primary_cell": "L1/last_token",
                "cells": {"L1/last_token": primary, "L2/last_token": other},
            }
        },
    }
    small = compact_cells(summary)
    assert small["models"]["m"]["cells"]["L1/last_token"] == primary
    trimmed = small["models"]["m"]["cells"]["L2/last_token"]
    assert set(trimmed["logreg"]) == {"cv_mean", "test", "residual", "c", "n_iter"}
    assert set(trimmed["mass_mean"]) == {"cv_mean", "test", "residual"}
    assert trimmed["logreg"]["test"] == other["logreg"]["test"]
    assert "per_cell" not in trimmed["logreg"] and "slice_points" not in trimmed["logreg"]
    assert small["baselines"] == summary["baselines"] and "compacted" in small
    assert summary["models"]["m"]["cells"]["L2/last_token"] is other  # input unchanged


# ---------------------------------------------------------------- ADR-0012 R3, R6 (session R-B)


def test_cross_set_old_fields_match_the_f3118c1_snapshot():
    from evalaware.probes.cross_set import compact_cells
    from tests._snapshot import load_snapshot, old_fields_differences, plain

    snap = load_snapshot()
    cfg = _small_cfg()
    cross = []
    for k in range(3):
        x_fit, x_test, fit, test = _cross_set_problem(seed=k)
        cross.append(evaluate_cross_set_cell(x_fit, x_test, fit, test, cfg, k == 1, False, k == 1))
    assert old_fields_differences(snap["evaluate_cross_set_cell"], plain(cross)) == []
    summary = {
        "models": {"m": {"primary_cell": "L1/x", "cells": {"L1/x": cross[1], "L0/x": cross[0]}}}
    }
    compact = compact_cells(summary)
    assert old_fields_differences(snap["compact_cells"], plain(compact["models"])) == []
    assert compact["compacted"]["rule"] == (
        "non-primary cells keep cv_mean, test, residual, c, n_iter, random_direction_mean, "
        "shuffled_label_cv, shuffled_label_zero_shot"
    )
    # the null is kept whole in the primary (detailed) cell, as two scalars elsewhere
    assert len(cross[1]["random_direction_null"]["oriented"]) == cfg.n_random_directions
    assert set(compact["models"]["m"]["cells"]["L0/x"]["random_direction_null"]) == {
        "oriented_mean",
        "oriented_p95",
    }
    brief = cross[0]["random_direction_null"]
    assert set(brief) == {
        "oriented_mean",
        "oriented_max",
        "oriented_p95",
        "probe_minus_oriented_p95",
    }
    for kind in ("logreg", "mass_mean"):
        assert brief["probe_minus_oriented_p95"][kind] == pytest.approx(
            cross[0][kind]["test"]["point"] - brief["oriented_p95"]
        )


def test_cross_set_cell_oriented_null_flags_the_review_counterexample():
    """ADR-0012 R3: on a perfectly separable feature the historical mean passes [0.4, 0.6] while
    the oriented null reaches 1.0 in every direction."""
    y = np.repeat([0, 1], 500)
    x = np.zeros((1000, 32), dtype=np.float32)
    x[:, 0] = 2 * y - 1
    fit = {"y": y, "groups": None}
    test = {
        "y": y,
        "cells": ["all"] * len(y),
        "baseline_scores": {"noise": np.random.default_rng(0).normal(size=len(y))},
        "selected_baseline": "noise",
        "semantic_scores": None,
        "slices": {},
    }
    cfg = dataclasses.replace(_small_cfg(), classifiers=["mass_mean"])
    res = evaluate_cross_set_cell(x, x, fit, test, cfg, detailed=True)
    assert 0.4 <= res["random_direction_mean"] <= 0.6
    null = res["random_direction_null"]
    assert null["oriented"] == [1.0] * cfg.n_random_directions
    assert null["probe_minus_oriented_p95"]["mass_mean"] == 0.0


class _FakeStore:
    """Stands in for ActivationStore: layers 0-2, both positions, a label signal on axis 0."""

    def __init__(self, items, width: int, seed: int):
        rng = np.random.default_rng(seed)
        y = np.array([it.label for it in items])
        self.layers = [0, 1, 2]
        self._x = {}
        for layer in self.layers:
            for pos in ("last_token", "mean_pool"):
                x = rng.standard_normal((len(items), width)).astype(np.float32)
                x[:, 0] += (layer + 1) * y
                self._x[(layer, pos)] = x

    def get(self, layer, position):
        return self._x[(layer, position)]


def _synthetic_items(n: int, *, grouped: bool, seed: int):
    from evalaware.data.schema import Item

    rng = np.random.default_rng(seed)
    words = ["alpha", "beta", "gamma", "delta", "question", "hello", "please", "answer"]
    items = []
    for i in range(n):
        label = (i // 3) % 2 if grouped else i % 2
        text = " ".join(rng.choice(words, size=5 + (i % 7))) + ("?" if label else ".")
        meta = {"group": i // 3} if grouped else {"source_name": f"s{i % 4}"}
        items.append(Item(id=f"{seed}-{i}", text=text, label=label, source="synthetic", meta=meta))
    return items


def _load_runner():
    import importlib.util

    from evalaware.utils import paths

    path = paths.REPO_ROOT / "scripts" / "run_probe_experiment.py"
    spec = importlib.util.spec_from_file_location("run_probe_experiment_under_test", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _patch_runner(monkeypatch, tmp_path, widths: dict[str, int], bases: dict[str, str]):
    """A synthetic cross-set experiment under tmp_path: models of the given widths and bases, no
    semantic baseline, no Hub, no cache on disk."""
    from types import SimpleNamespace

    from evalaware.utils import paths

    runner = _load_runner()
    exp_id = "EXP-900-s1-synthetic"
    (tmp_path / "experiments" / exp_id).mkdir(parents=True)
    cfg_text = (
        "mode: cross_set\nfit: {dataset: fit-set}\ntest: {dataset: test-set}\n"
        f"template: raw\nmodels: [{', '.join(widths)}]\n"
    )
    (tmp_path / "experiments" / exp_id / "config.yaml").write_text(cfg_text)
    monkeypatch.setattr(paths, "EXPERIMENTS_DIR", tmp_path / "experiments")
    monkeypatch.setattr(paths, "ARTIFACTS_DIR", tmp_path / "artifacts")
    if hasattr(runner, "EXPERIMENTS_DIR"):
        monkeypatch.setattr(runner, "EXPERIMENTS_DIR", tmp_path / "experiments")
    sides = {
        "fit-set": _synthetic_items(120, grouped=True, seed=0),
        "test-set": _synthetic_items(80, grouped=False, seed=1),
    }
    cfg = dataclasses.replace(
        _small_cfg(), semantic_baseline=None, n_bootstrap=50, n_jobs=1, logreg_c_grid=[1.0]
    )
    monkeypatch.setattr(runner, "load_probe_config", lambda name="default": cfg)
    monkeypatch.setattr(runner, "_load_side", lambda spec: (sides[spec["dataset"]], None))
    monkeypatch.setattr(runner, "_dataset_version", lambda dataset_id: f"synthetic-{dataset_id}")
    monkeypatch.setattr(
        runner,
        "_store",
        lambda model_id, dataset, template, tag, items, probe_cfg: _FakeStore(
            items, widths[model_id], seed=len(dataset) + widths[model_id]
        ),
    )
    monkeypatch.setattr(
        runner,
        "load_model_config",
        lambda model_id: SimpleNamespace(pair_with=None, base=bases[model_id]),
    )
    return runner, exp_id


def test_two_width_cross_set_run_completes_and_saves(monkeypatch, tmp_path):
    """ADR-0012 R6: a cross-set run over models of different widths writes its summary with the
    ineligible cosine as null; at f3118c1 it raised after fitting every cell."""
    import sys

    runner, exp_id = _patch_runner(
        monkeypatch, tmp_path, {"small": 12, "large": 16}, {"small": "b1", "large": "b2"}
    )
    monkeypatch.setattr(sys, "argv", ["run_probe_experiment.py", "--experiment", exp_id])
    runner.main()
    out = tmp_path / "experiments" / exp_id / "results"
    summary = json.loads((out / "summary.json").read_text())
    cos = summary["direction_cosines"]["logreg"]
    assert cos["matrix"] == [[1.0, None], [None, 1.0]]
    assert cos["ineligible"][0]["reason"] == "width 12 != 16"
    assert set(summary["models"]) == {"small", "large"}
    inputs = json.loads((out / "decision_inputs.json").read_text())
    for m in ("small", "large"):
        pk = summary["models"][m]["primary_cell"]
        row = inputs["models"][m]["cells"][pk]["logreg"]
        assert (
            round(row["test"]["point"], 5)
            == summary["models"][m]["cells"][pk]["logreg"]["test"]["point"]
        )
    assert (tmp_path / "artifacts" / "EXP-900" / "default" / "item_scores.npz").exists()


def test_out_writes_everything_outside_results(monkeypatch, tmp_path):
    import sys

    runner, exp_id = _patch_runner(
        monkeypatch, tmp_path, {"m1": 12, "m2": 12}, {"m1": "b", "m2": "b"}
    )
    inside = tmp_path / "experiments" / exp_id / "results" / "x"
    monkeypatch.setattr(
        sys, "argv", ["run_probe_experiment.py", "--experiment", exp_id, "--out", str(inside)]
    )
    with pytest.raises(SystemExit, match="inside"):
        runner.main()
    out = tmp_path / "scratch" / "regression"
    monkeypatch.setattr(
        sys, "argv", ["run_probe_experiment.py", "--experiment", exp_id, "--out", str(out)]
    )
    runner.main()
    written = {p.name for p in out.iterdir()}
    assert {"summary.json", "decision_inputs.json", "item_scores.npz"} <= written
    assert "item_scores_primary.csv" in written
    assert not (tmp_path / "experiments" / exp_id / "results").exists()
    assert not (tmp_path / "artifacts").exists()
    summary = json.loads((out / "summary.json").read_text())
    assert summary["direction_cosines"]["logreg"]["ineligible"] == []
    assert summary["direction_cosines"]["bases"] == {"m1": "b", "m2": "b"}
    monkeypatch.setattr(
        sys,
        "argv",
        ["run_probe_experiment.py", "--experiment", exp_id, "--out", str(out), "--version", "v"],
    )
    with pytest.raises(SystemExit, match="exclusive"):
        runner.main()


def test_drop_slices_reach_the_summary_pairs_and_their_delong_family(monkeypatch, tmp_path):
    """EXP-003: `drop_slices` keys are scored, paired (post − base) and DeLong-tested in their own
    BH family, and the whole-set pair is unchanged by adding them."""
    import sys
    from types import SimpleNamespace

    runner, exp_id = _patch_runner(
        monkeypatch, tmp_path, {"base": 12, "post": 12}, {"base": "base", "post": "base"}
    )
    monkeypatch.setattr(
        runner,
        "load_model_config",
        lambda m: SimpleNamespace(pair_with="base" if m == "post" else None, base="base"),
    )
    cfg_path = tmp_path / "experiments" / exp_id / "config.yaml"
    plain = cfg_path.read_text()
    extra = (
        "drop_slices:\n  without_source: {field: source_name}\n"
        "pair_tests:\n  families:\n    without_source: 'without_source:source_name='\n"
    )
    summaries = {}
    for version, text in {"plain": plain, "drop": plain + extra}.items():
        cfg_path.write_text(text)
        monkeypatch.setattr(
            sys, "argv", ["run_probe_experiment.py", "--experiment", exp_id, "--version", version]
        )
        runner.main()
        out = tmp_path / "experiments" / exp_id / "results" / version / "summary.json"
        summaries[version] = json.loads(out.read_text())
    s = summaries["drop"]
    keys = [f"without_source:source_name=s{i}" for i in range(4)]
    assert all(s["test"]["slices"][k]["n"] == 60 for k in keys)  # 80 items, 20 per source
    pair = s["model_pairs"]["post - base"]
    assert set(keys) <= set(pair["logreg"])
    family = pair["slice_tests"]["logreg"]["without_source"]
    assert set(family["tests"]) == set(keys)
    plain_pair = summaries["plain"]["model_pairs"]["post - base"]["logreg"]
    assert pair["logreg"]["all"] == plain_pair["all"]
