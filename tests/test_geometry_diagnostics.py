"""Independent radial/angular identities, origin sensitivity and weighted integration."""

import dataclasses
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from evalaware.probes import geometry_diagnostics as gd
from evalaware.probes.geometry_diagnostics import geometry_values, load_geometry_config
from evalaware.probes.specificity import pair_index
from evalaware.stats.paired_format import bootstrap_plan, load_paired_config


def test_radial_angular_identity_against_direct_projection():
    rng = np.random.default_rng(13)
    x = rng.normal(size=(12, 7))
    q = rng.normal(size=7)
    q /= np.linalg.norm(q)
    bias = 3.17
    s = x @ q + bias
    index = (np.arange(0, 12, 2), np.arange(1, 12, 2))
    origins = {
        "zero": np.zeros(7),
        "base_fit_mean": np.array([0.5, -0.1, 0.8, 1.2, -0.3, 0.2, 0.7]),
    }
    values = geometry_values(x, s, bias, q, origins, index, atol=1e-10)
    assert len(values) == 10
    for origin, mu in origins.items():
        b, f = index
        rb = np.sqrt(((x[b] - mu) ** 2).sum(1))
        rf = np.sqrt(((x[f] - mu) ** 2).sum(1))
        ab = (x[b] - mu) @ q / rb
        af = (x[f] - mu) @ q / rf
        angular = (rb + rf) * (ab - af) / 2
        radial = (ab + af) * (rb - rf) / 2
        assert np.allclose(values[f"{origin}/angular_gap"], angular, rtol=0, atol=1e-12)
        assert np.allclose(values[f"{origin}/radial_gap"], radial, rtol=0, atol=1e-12)
        assert np.allclose(angular + radial, s[b] - s[f], rtol=0, atol=1e-12)


def test_bias_translation_and_global_scaling_invariance():
    x = np.array([[2.0, 10.0], [1.0, 0.0], [-1.0, 3.0], [-2.0, 1.0]])
    q = np.array([1.0, 0.0])
    bias = 7.0
    s = x @ q + bias
    origins = {"zero": np.zeros(2), "base_fit_mean": np.array([0.2, 0.5])}
    ix = (np.array([0, 2]), np.array([1, 3]))
    first = geometry_values(x, s, bias, q, origins, ix, atol=1e-10)
    shifted_bias = geometry_values(x, s + 100, bias + 100, q, origins, ix, atol=1e-10)
    offset = np.array([3.0, 2.0])
    translated = geometry_values(
        x + offset,
        s + offset @ q,
        bias,
        q,
        {k: v + offset for k, v in origins.items()},
        ix,
        atol=1e-10,
    )
    scaled = geometry_values(
        x * 3,
        (s - bias) * 3 + bias,
        bias,
        q,
        {k: v * 3 for k, v in origins.items()},
        ix,
        atol=1e-10,
    )
    for k, v in first.items():
        assert np.allclose(shifted_bias[k], v)
        assert np.allclose(translated[k], v)
        assert np.allclose(
            scaled[k],
            v if k.endswith("_w") or k.endswith("/w") or k.endswith("normalised_gap") else v * 3,
        )


def test_norm_and_origin_sensitivity_are_reachable_not_a_correction():
    x = np.array([[2.0, 100.0], [1.0, 0.0]])
    q = np.array([1.0, 0.0])
    s = x @ q + 9
    origins = {"zero": np.zeros(2), "base_fit_mean": np.array([1.0, 100.0])}
    out = geometry_values(x, s, 9.0, q, origins, (np.array([0]), np.array([1])), atol=1e-10)
    assert out["raw/w"] == [1.0]
    assert out["zero/normalised_w"] == [0.0]
    assert out["base_fit_mean/normalised_w"] == [1.0]
    # Omitting bias would change this result; an arbitrary large common bias must not.
    changed = geometry_values(
        x, s + 1000, 1009.0, q, origins, (np.array([0]), np.array([1])), atol=1e-10
    )
    assert np.array_equal(changed["zero/normalised_w"], out["zero/normalised_w"])


def test_zero_and_nonfinite_norm_stop_without_epsilon():
    x = np.array([[0.0, 0.0], [1.0, 1.0]])
    with pytest.raises(ValueError, match="norm"):
        geometry_values(
            x,
            np.array([0.0, 1.0]),
            0.0,
            np.array([1.0, 0.0]),
            {"zero": np.zeros(2), "base_fit_mean": np.ones(2) * 2},
            (np.array([0]), np.array([1])),
            atol=1e-10,
        )
    with pytest.raises(ValueError, match="finite"):
        geometry_values(
            np.full((2, 2), np.nan),
            np.ones(2),
            0.0,
            np.ones(2),
            {"zero": np.zeros(2), "base_fit_mean": np.ones(2)},
            (np.array([0]), np.array([1])),
            atol=1e-10,
        )


def test_source_origin_and_resource_config_are_fixed():
    cfg = load_geometry_config(Path("configs/probe/fixed-readout-geometry.yaml"))
    with pytest.raises(ValueError, match="origins"):
        dataclasses.replace(cfg, origins=["zero"])
    with pytest.raises(ValueError, match="tolerances"):
        dataclasses.replace(cfg, projection_atol=1e-3)
    with pytest.raises(ValueError, match="CPU"):
        dataclasses.replace(cfg, max_cpu_seconds=4000)


def test_actual_consumer_saves_all_families_and_shared_weighted_identities(tmp_path, monkeypatch):
    config_path = Path("configs/probe/fixed-readout-geometry.yaml")
    cfg = load_geometry_config(config_path)
    result = tmp_path / "results"
    result.mkdir()
    (result / "preuse-review.json").write_text('{"verdict":"pass","head":"synthetic"}')
    frozen = {"id": cfg.id}
    (result / "preparation.json").write_text(
        json.dumps(dict(frozen, config_sha256=gd.digest_file(config_path)))
    )
    table, ids = [], []
    for label, source, n in [(0, "a", 3), (0, "b", 1), (1, "c", 2), (1, "d", 2)]:
        for j in range(n):
            key = f"{source}-{j}"
            table.append(
                dict(
                    pair_id=key,
                    label=label,
                    source_name=source,
                    b_id=key + "b",
                    f_id=key + "f",
                    log_len_ratio=0.0,
                )
            )
            ids.extend([key + "b", key + "f"])
    pairs = pd.DataFrame(table)
    pcfg = dataclasses.replace(load_paired_config(), n_bootstrap=30)
    plan = bootstrap_plan(pairs, pd.DataFrame(columns=["null_pair_id"]), pcfg)
    index = pair_index(pairs, ids)
    arms = {"base": ["b"], "wild_free": ["f0", "f1"], "wild_bench": ["e0", "e1"]}
    rng = np.random.default_rng(8)
    arrays = {cid: rng.normal(size=(len(ids), 3)) + 3 for side in arms.values() for cid in side}
    readout = gd.Probe(np.array([1.0, 0.0, 0.0]), 2.0, "logreg")
    src = {
        "pairs": pairs,
        "plan": plan,
        "index": index,
        "arms": arms,
        "alpha": 0.05,
        "dataset": {"id": "synthetic"},
        "seeds": [0, 1],
        "bootstrap_seed": 0,
        "centre": np.array([0.2, 0.3, 0.4]),
        "scores": {cid: {"fixed": readout.scores(x)} for cid, x in arrays.items()},
    }
    monkeypatch.setattr(gd, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(gd, "experiment_dir", lambda _: tmp_path)
    monkeypatch.setattr(gd, "budget", lambda _: None)
    monkeypatch.setattr(gd, "cache_inputs", lambda _: (src, arrays, dict(frozen), readout))
    monkeypatch.setattr(gd, "finish", lambda cfg, report, **kwargs: report)

    def checked(args, **kwargs):
        return "synthetic" if args[1] == "rev-parse" else b""

    monkeypatch.setattr(gd.subprocess, "check_output", checked)
    monkeypatch.setattr(gd.subprocess, "run", lambda *args, **kwargs: None)
    report = gd.run(config_path, started=time.monotonic())
    assert report["decision"] == "complete-exploratory-geometry-panel"
    assert len(report["panel"]["arm_means"]) == 10
    directory = tmp_path / cfg.artifact_dir / "attempt"
    assert len(list(directory.glob("*.npz"))) == 5
    for path in directory.glob("*.npz"):
        with np.load(path, allow_pickle=False) as z:
            assert len(z.files) == 20
            for origin in cfg.origins:
                assert np.allclose(
                    z[f"{origin}/angular_gap"] + z[f"{origin}/radial_gap"],
                    z["raw/gap"],
                    atol=1e-10,
                    rtol=0,
                )
                assert np.allclose(
                    z[f"draws/{origin}/angular_gap"] + z[f"draws/{origin}/radial_gap"],
                    z["draws/raw/gap"],
                    atol=1e-10,
                    rtol=0,
                )
    with pytest.raises(FileExistsError):
        gd.run(config_path, started=time.monotonic())
