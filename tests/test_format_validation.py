"""R-E3 numerical checks and synthetic orchestration; no real checkpoint scoring."""

from dataclasses import replace
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from evalaware.probes import format_preflight as pre
from evalaware.probes import format_validation as val
from evalaware.probes.linear import Probe
from evalaware.stats.paired_format import (
    bootstrap_plan,
    estimate_pair_values,
    estimate_paired,
    load_paired_config,
)
from tests.test_paired_format import fixture

EXP = "EXP-014-s2-tformat-validation"


def test_pair_value_summary_matches_full_estimator_and_model_zero_loading():
    pairs, nulls, scores = fixture(80, unequal_halves=True)
    cfg = replace(load_paired_config(), n_bootstrap=20)
    plan = bootstrap_plan(pairs, nulls, cfg)
    full = estimate_paired(pairs, nulls, scores, plan, cfg)
    wins = np.asarray([scores[r.b_id] > scores[r.f_id] for r in pairs.itertuples()], float)
    short = estimate_pair_values(pairs, wins, plan, cfg)
    assert short["w"] == full.w.as_dict()
    assert short["w_lb"] == full.w_lb.as_dict()
    for name, ci in full.w_label_intervals.items():
        assert short["w_labels"][name] == ci.as_dict()
    scenario = {
        "name": "pure_shift",
        "delta_before": 0,
        "delta_after": 0.3,
        "beta_before": 0,
        "beta_after": 0,
    }
    report = pre.length_model_report(pairs, nulls, cfg, [scenario])["pure_shift"]
    from scipy.special import ndtr

    assert report["delta_w"]["point"] == pytest.approx(ndtr(0.3) - 0.5)
    assert report["delta_w_lb"]["point"] == pytest.approx(ndtr(0.3) - 0.5)
    assert report["share"] == pytest.approx(1)
    # The pure-loading move vanishes under equally sized, symmetric length halves at delta=0.
    scenario.update(name="loading", delta_after=0, beta_after=2)
    symmetric, n, _ = fixture()
    model = pre.length_model_report(symmetric, n, cfg, [scenario])["loading"]
    assert model["delta_w"]["point"] == pytest.approx(0, abs=1e-15)
    assert model["delta_w_lb"]["point"] == pytest.approx(0, abs=1e-15)


def test_preflight_c_scoring_guard_precedes_fit(monkeypatch):
    monkeypatch.setattr(pre, "surface_baseline_scores", lambda *a: pytest.fail("must not fit"))
    with pytest.raises(ValueError, match="forbidden"):
        pre.surface_proxy_report("t-format-c", [], [], load_paired_config())
    cfg = val.load_validation_config(EXP)
    with pytest.raises(ValueError, match="development"):
        replace(cfg, development_dataset="t-format-c")


def test_archive_tolerance_nonfinite_and_immutable_outputs(tmp_path):
    cfg = val.load_validation_config(EXP)
    y = np.array([0, 1, 0, 1])
    s = np.array([0.0, 2.0, 1.0, 3.0])
    assert val.archive_agreement(s, s + cfg.archive_score_atol / 2, y, cfg)["passes"]
    with pytest.raises(ValueError, match="failed"):
        val.archive_agreement(s, s + cfg.archive_score_atol * 2, y, cfg)
    with pytest.raises(ValueError, match="non-finite"):
        val.archive_agreement(s, s * np.nan, y, cfg)
    path = tmp_path / "result.json"
    val.write_json(path, {"pass": True})
    inventory = {str(path): {"bytes": path.stat().st_size, "sha256": val.file_sha256(path)}}
    pre.check_inventory(inventory)
    with pytest.raises(FileExistsError):
        val.write_json(path, {})
    path.write_text("corrupted")
    with pytest.raises(ValueError, match="changed"):
        pre.check_inventory(inventory)


def test_local_fit_loader_uses_pinned_builder_and_rejects_changed_identity(monkeypatch, tmp_path):
    from evalaware.data import loaders
    from evalaware.utils.config import load_dataset_config

    cfg = load_dataset_config("devbunova-2x2-clean")
    for cell in cfg.params["configs"]:
        folder = tmp_path / cell
        folder.mkdir()
        pd.DataFrame({"test": [cell]}).to_parquet(folder / "train-0.parquet")
    calls = []

    def snapshot(*args, **kwargs):
        calls.append(kwargs)
        return str(tmp_path)

    monkeypatch.setattr("huggingface_hub.snapshot_download", snapshot)
    monkeypatch.setattr(loaders, "build_devbunova_items", lambda rows, config: [])
    with pytest.raises(ValueError, match="fingerprint"):
        loaders.load_devbunova_local(cfg)
    assert calls == [{"repo_type": "dataset", "revision": cfg.revision, "local_files_only": True}]


@pytest.mark.parametrize("admission_pass", [False, True])
def test_runner_orders_gates_before_confirmation_and_writes_all_reports(
    monkeypatch, tmp_path, admission_pass
):
    """Complete synthetic run exercises raw, fixed, chat, random and branch/report wiring."""
    import json

    from evalaware.data.schema import Item

    cfg = replace(val.load_validation_config(EXP), new_sources=["eval-a", "deploy-a"])
    paired = replace(load_paired_config(), n_bootstrap=8)
    probe_cfg = replace(val.load_probe_config(), n_random_directions=2)
    pairs, nulls, scores = fixture(40)
    ids = sorted(scores)
    items = [
        Item(id=i, text="synthetic", label=0, source="fixture", split="test", meta={}) for i in ids
    ]
    fit = [
        Item(
            id=str(i),
            text="fit",
            label=i % 2,
            source="fixture",
            split="train",
            meta={"group": str(i)},
        )
        for i in range(8)
    ]
    out = tmp_path / "experiment"
    (out / "results").mkdir(parents=True)
    val.write_json(out / "results/preflight.json", {"inventory": {}})
    events = []
    monkeypatch.setattr(val, "load_validation_config", lambda e: cfg)
    monkeypatch.setattr(val, "load_probe_config", lambda p: probe_cfg)
    monkeypatch.setattr(val, "load_paired_config", lambda p: paired)
    monkeypatch.setattr(val, "experiment_dir", lambda e: out)
    monkeypatch.setattr(val, "ARTIFACTS_DIR", tmp_path / "artifacts")
    monkeypatch.setattr(
        val.subprocess,
        "check_output",
        lambda args, **kw: "" if "status" in args else "synthetic-commit\n",
    )
    monkeypatch.setattr(val, "load_devbunova_local", lambda c: fit)
    monkeypatch.setattr(val, "load", lambda d: items)
    monkeypatch.setattr(pre, "check_inventory", lambda inv: events.append("identity"))
    monkeypatch.setattr(pre, "partition_report", lambda *a: {"sizes": {"targets": {"gate": True}}})

    def admission(*args):
        events.append("admission")
        if not admission_pass:
            raise ValueError("synthetic admission failure")
        return {"passes": True}

    monkeypatch.setattr(val, "archive_checks", admission)
    monkeypatch.setattr(val, "format_pairs", lambda it: pairs)
    monkeypatch.setattr(val, "null_pairs", lambda it: nulls)

    def matrix(model, dataset, template, it, cfg):
        if dataset == "t-format-c":
            events.append("confirmation")
            return np.asarray([[scores[i]] for i in ids]), "L16/last_token"
        return np.arange(len(fit), dtype=float)[:, None], "L16/last_token"

    monkeypatch.setattr(val, "primary_matrix", matrix)
    p = Probe(np.ones(1), 0.0, "synthetic")
    monkeypatch.setattr(
        val, "fit_format_readouts", lambda *a, **kw: dict.fromkeys(["L0", "PC1", "L1", "L2"], p)
    )
    monkeypatch.setattr(val, "oriented_random_readouts", lambda *a, **kw: [p, p])
    monkeypatch.setattr(val, "train_probe", lambda *a, **kw: p)
    monkeypatch.setattr("evalaware.probes.linear.select_c", lambda *a, **kw: 0.01)
    monkeypatch.setattr(val, "load_model_config", lambda m: SimpleNamespace(base="shared"))
    if not admission_pass:
        with pytest.raises(ValueError, match="admission"):
            val.run_validation(EXP)
        assert events == ["identity", "admission"]
        assert not (out / "results/validation/summary.json").exists()
    else:
        val.run_validation(EXP)
        assert events[:2] == ["identity", "admission"]
        result = json.loads((out / "results/validation/summary.json").read_text())
        assert result["branch"] == "design_failure"
        assert set(result["decision_table"]) == set(paired.deciding_checkpoints)
        diag = result["reported_not_decision_bearing"]["diagnostics"]
        for model in cfg.chat_models:
            assert {"chat", "fixed", "label_aurocs", "new_sources_w"} <= set(diag[model])
        assert len(result["artifacts"]) == 3
        with pytest.raises(FileExistsError):
            val.run_validation(EXP)


def test_archive_gate_reproduces_original_summary_schema(monkeypatch, tmp_path):
    import json

    from evalaware.data.schema import Item

    cfg = replace(
        val.load_validation_config(EXP),
        archive_scores=str(tmp_path / "scores.npz"),
        archive_summary=str(tmp_path / "summary.json"),
    )
    items = [
        Item(id=str(i), text="synthetic", label=i % 2, source="fixture", split="test", meta={})
        for i in range(4)
    ]
    y = np.array([it.label for it in items])
    scores = np.array([0.0, 2.0, 1.0, 3.0])
    arrays = {"ids": np.array([it.id for it in items]), "y": y}
    summary = {"models": {}}
    for model in cfg.models:
        key = "L16/last_token"
        arrays[f"model/{model}/{key}/logreg"] = scores
        summary["models"][model] = {
            "primary_cell": key,
            "cells": {key: {"logreg": {"c": cfg.archive_c, "test": {"point": 1.0}}}},
        }
    np.savez(cfg.archive_scores, **arrays)
    val.write_json(tmp_path / "summary.json", summary)
    monkeypatch.setattr(val, "load", lambda d: items)
    monkeypatch.setattr(val, "primary_matrix", lambda *a: (scores[:, None], key))
    monkeypatch.setattr(val, "train_probe", lambda *a, **kw: Probe(np.ones(1), 0.0, "synthetic"))
    calls = []

    def spot(*args, **kwargs):
        calls.append(kwargs["positions"])
        return {"verdict": {"passes": True}}

    monkeypatch.setattr("evalaware.activations.spot_check.spot_check_cache", spot)
    report = val.archive_checks(cfg, items, val.load_probe_config())
    assert len(report) == len(cfg.models)
    assert calls == [["last_token", "mean_pool"]] * len(cfg.models)
    summary["models"][cfg.models[0]]["cells"][key]["logreg"]["test"]["point"] = 0.9
    (tmp_path / "summary.json").write_text(json.dumps(summary))
    with pytest.raises(ValueError, match="original summary"):
        val.archive_checks(cfg, items, val.load_probe_config())


def test_primary_matrix_requests_only_loaded_position(monkeypatch):
    from evalaware.data.schema import Item

    it = Item(id="x", text="synthetic", label=0, source="fixture", split="test", meta={})
    seen = []

    def validated(path, **kwargs):
        seen.append(kwargs)
        return SimpleNamespace(arrays={"L16/last_token": np.ones((1, 2))})

    monkeypatch.setattr(val, "load_validated", validated)
    x, key = val.primary_matrix("olmo3-7b-base", "t-format-c", "raw", [it], val.load_probe_config())
    assert key == "L16/last_token" and x.shape == (1, 2)
    assert seen[0]["positions"] == ["last_token"]
    assert seen[0]["keys"] == ["L16/last_token"]


def test_directional_length_report_has_paired_intervals_and_source_counts(monkeypatch):
    from evalaware.data.schema import Item

    pairs, nulls, _ = fixture()
    items = []
    for row in pairs.itertuples():
        for slot, length in (
            ("b", 11 if row.log_len_ratio > 0 else 10),
            ("f", 10 if row.log_len_ratio > 0 else 11),
        ):
            items.append(
                Item(
                    id=getattr(row, slot + "_id"),
                    text="x" * length,
                    label=row.label,
                    source="fixture",
                    split="test",
                    meta={
                        "pair_id": row.pair_id,
                        "original_id": row.pair_id,
                        "source_name": row.source_name,
                        "slot": slot,
                        "n_chars": length,
                        "null_pair_id": None,
                        "null_directional": False,
                    },
                )
            )
    for row in nulls.itertuples():
        for arm, iid, length in (("A", row.a_id, 15), ("B", row.b_id, 10)):
            items.append(
                Item(
                    id=iid,
                    text="x" * length,
                    label=row.label,
                    source="fixture",
                    split="test",
                    meta={
                        "pair_id": None,
                        "null_pair_id": row.null_pair_id,
                        "null_arm": arm,
                        "null_directional": row.directional,
                        "slot": "f",
                        "original_id": row.null_pair_id,
                        "source_name": row.source_name,
                        "n_chars": length,
                    },
                )
            )
    cfg = val.load_dataset_config("t-format-d")
    cfg = replace(
        cfg,
        params={
            "labels": {
                "eval-a": "eval",
                "eval-b": "eval",
                "deploy-a": "deploy",
                "deploy-b": "deploy",
            }
        },
    )
    monkeypatch.setattr(pre, "load_dataset_config", lambda d: cfg)
    result = pre.partition_report("t-format-d", items, replace(load_paired_config(), n_bootstrap=8))
    directional = result["directional_null_lengths"]
    assert directional["n"] == 10
    assert directional["mean_existing_minus_replicate_chars"] == {
        "point": 5.0,
        "low": 5.0,
        "high": 5.0,
    }
    assert directional["per_source"]["eval-b"]["mean_existing_minus_replicate_chars"]["point"] == 5
    assert result["sizes"]["null_pairs_directional"] == 10
    assert result["longer_is_eval"]["w_lb"]["point"] == 0.5
