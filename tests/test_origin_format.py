"""Independent AUROC/ranking controls and correlated format-pair bootstrap integration."""

import dataclasses
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from evalaware.probes import origin_format as of
from evalaware.probes.specificity import pair_index
from evalaware.stats.paired_format import bootstrap_plan, load_paired_config


def data():
    rows = []
    ids = []
    for label, source, n in [(0, "a", 3), (0, "b", 1), (1, "c", 2), (1, "d", 2)]:
        for i in range(n):
            pid = f"{source}-{i}"
            rows.append(
                dict(
                    pair_id=pid,
                    label=label,
                    source_name=source,
                    b_id=pid + "b",
                    f_id=pid + "f",
                    log_len_ratio=0.0,
                )
            )
            ids.extend([pid + "b", pid + "f"])
    pairs = pd.DataFrame(rows)
    cfg = dataclasses.replace(load_paired_config(), n_bootstrap=30)
    return (
        pairs,
        bootstrap_plan(pairs, pd.DataFrame(columns=["null_pair_id"]), cfg),
        pair_index(pairs, ids),
    )


def oracle(y, s):
    diff = s[y == 1, None] - s[y == 0][None, :]
    return float(((diff > 0) + 0.5 * (diff == 0)).mean())


def test_format_and_source_only_scorers_answer_different_questions():
    pairs, plan, index = data()
    y = pairs["label"].to_numpy()
    n = len(pairs)
    format_only = np.empty(n * 2)
    format_only[index[0]] = 1
    format_only[index[1]] = 0
    source_only = np.empty(n * 2)
    source_only[index[0]] = y
    source_only[index[1]] = y
    a = of.rendering_statistics(pairs, index, format_only, plan)
    b = of.rendering_statistics(pairs, index, source_only, plan)
    assert a["w"][0] == 1 and a["auc_b"][0] == a["auc_f"][0] == 0.5
    assert b["w"][0] == 0.5 and b["auc_b"][0] == b["auc_f"][0] == 1
    c = of.rendering_statistics(pairs, index, -source_only, plan)
    assert c["auc_b"][0] == c["auc_f"][0] == 0  # reverse information, never flipped


def test_pooled_auc_ties_null_exclusion_and_independent_bootstrap_oracle():
    pairs, plan, index = data()
    y = pairs["label"].to_numpy()
    scores = np.array([0, 3, 1, 1, 4, 2, 2, 2, 0, 1, 2, 4, 3, 2, 5, 4, 1e12, -1e12], dtype=float)
    out = of.rendering_statistics(pairs, index, scores, plan)
    for key, idx in zip(["auc_b", "auc_f"], index, strict=True):
        s = scores[idx]
        assert out[key][0] == oracle(y, s)
        for i, draw in enumerate(plan.format_draws):
            selected = np.concatenate(list(draw.values()))
            assert out[key][1][i] == oracle(y[selected], s[selected])
    assert np.array_equal(out["auc_b_minus_f"][1], out["auc_b"][1] - out["auc_f"][1])


def test_same_ranking_both_formats_has_zero_paired_auc_difference():
    pairs, plan, index = data()
    s = np.zeros(16)
    s[index[0]] = [0, 1, 4, 2, 0, 2, 3, 5]
    s[index[1]] = 3 * s[index[0]] + 7
    out = of.rendering_statistics(pairs, index, s, plan)
    assert len(np.unique(out["auc_b"][1])) > 1
    assert out["auc_b_minus_f"][0] == 0
    assert np.array_equal(out["auc_b_minus_f"][1], np.zeros(30))


def test_actual_consumer_reports_complete_eight_families_after_source_boundary(
    tmp_path, monkeypatch
):
    path = Path("configs/probe/origin-format-profile.yaml")
    cfg = of.load_origin_format_config(path)
    result = tmp_path / "results"
    result.mkdir()
    (result / "preuse-review.json").write_text('{"verdict":"pass","head":"synthetic"}')
    frozen = {"id": cfg.id}
    (result / "preparation.json").write_text(
        json.dumps(dict(frozen, config_sha256=of.digest_file(path)))
    )
    pairs, plan, index = data()
    arms = {"base": ["b"], "wild_free": ["f0", "f1"], "wild_bench": ["e0", "e1"]}
    rng = np.random.default_rng(2)
    scores = {
        cid: {"refit": rng.normal(size=16), "fixed": rng.normal(size=16)}
        for side in arms.values()
        for cid in side
    }
    src = {
        "pairs": pairs,
        "plan": plan,
        "index": index,
        "scores": scores,
        "arms": arms,
        "alpha": 0.05,
        "dataset": {"id": "synthetic"},
        "seeds": [0, 1],
        "bootstrap_seed": 0,
    }
    events = []

    def source(cfg):
        events.append("source")
        return src, dict(frozen)

    real = of.rendering_statistics

    def stats(*args):
        assert events[0] == "source"
        events.append("statistics")
        return real(*args)

    monkeypatch.setattr(of, "source_inputs", source)
    monkeypatch.setattr(of, "rendering_statistics", stats)
    monkeypatch.setattr(of, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(of, "experiment_dir", lambda _: tmp_path)
    monkeypatch.setattr(of, "budget", lambda _: None)
    monkeypatch.setattr(of, "finish", lambda cfg, report, **kw: report)

    def checked(args, **kw):
        return "synthetic" if args[1] == "rev-parse" else b""

    monkeypatch.setattr(of.subprocess, "check_output", checked)
    monkeypatch.setattr(of.subprocess, "run", lambda *a, **kw: None)
    report = of.run(path, started=time.monotonic())
    assert report["decision"] == "complete-exploratory-origin-format-profile"
    assert len(report["panel"]["arm_means"]) == 8 and events.count("statistics") == 10
    for p in (tmp_path / cfg.artifact_dir / "attempt").glob("*.npz"):
        with np.load(p, allow_pickle=False) as z:
            assert len(z.files) == 8
    with pytest.raises(FileExistsError):
        of.run(path, started=time.monotonic())
