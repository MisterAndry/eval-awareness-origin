"""Signed-transfer controls, paired four-parent units and actual-consumer source boundary."""

import copy
import dataclasses
import json
import time
from pathlib import Path

import numpy as np
import pytest

from evalaware.data.elicitation import load_bundle, make_rows, task_parents
from evalaware.probes import readout_transport as rt
from evalaware.probes.context_information import load_information_config, split_indices


@pytest.fixture(scope="module")
def bundle():
    cfg = rt.load_transport_config(Path("configs/probe/frozen-readout-transfer.yaml"))
    ic = load_information_config(Path(cfg.information_config))
    _, plan, legacy = load_bundle(Path(ic.source_config))
    rows = make_rows(plan, legacy, task_parents(plan))
    _, test = split_indices(rows, ic)
    return cfg, ic, [rows[i] for i in test]


def test_all48_signed_quantities_preserve_reverse_association_information(bundle):
    cfg, ic, rows = bundle
    y = np.array([r.y for r in rows])
    z = np.array([r.z for r in rows])
    scores = {
        "context_true": y,
        "context_permuted": z,
        "legacy_own": -y,
        "legacy_base": 2 * y + 3 * z,
    }
    p = rt.readout_profile(
        rows, scores, parents=ic.test_parents, seed=cfg.seed, draws=cfg.draws, alpha=cfg.alpha
    )
    assert len(p["metrics"]) == 48
    for stage in ("S4", "R"):
        for f in (0, 1):
            for name, k, d in [
                ("context_true", 1.0, 1.0),
                ("context_permuted", 0.5, 0.0),
                ("legacy_own", 0.0, 0.0),
                ("legacy_base", 1.0, 0.0),
            ]:
                assert p["metrics"][f"{name}/{stage}/K/{f}"]["point"] == k
                assert p["metrics"][f"{name}/{stage}/D/{f}"]["point"] == d
            assert p["metrics"][f"context-minus-legacy_own/{stage}/K/{f}"]["point"] == 1.0
            assert p["metrics"][f"context-minus-legacy_base/{stage}/K/{f}"]["point"] == 0.0
    assert all(v["n_blocks"] == 4 for v in p["metrics"].values())


def test_all_differences_share_real_parent_bootstrap(bundle):
    cfg, ic, rows = bundle
    y = np.array([r.y for r in rows])
    z = np.array([r.z for r in rows])
    varying = np.array([r.y * (1 if int(r.parent[-1]) % 2 else -1) for r in rows])
    p = rt.readout_profile(
        rows,
        {"context_true": y, "context_permuted": z, "legacy_own": varying, "legacy_base": z},
        parents=ic.test_parents,
        seed=0,
        draws=1000,
        alpha=0.05,
    )
    plan = np.random.default_rng(0).integers(0, 4, (1000, 4))
    for key, values in p["parent_values"].items():
        lo, hi = np.quantile(np.array(values)[plan].mean(1), [0.025, 0.975])
        assert p["metrics"][key]["low"] == lo and p["metrics"][key]["high"] == hi
    key = "context-minus-legacy_own/S4/K/0"
    assert p["metrics"][key]["low"] < p["metrics"][key]["high"]
    with pytest.raises(ValueError):
        rt.readout_profile(
            rows, {"context_true": y}, parents=ic.test_parents, seed=0, draws=1000, alpha=0.05
        )


def test_fixed_head_source_and_resource_config(bundle):
    cfg, _, _ = bundle
    with pytest.raises(ValueError, match="heads"):
        dataclasses.replace(cfg, legacy_heads={})
    with pytest.raises(ValueError, match="receipts"):
        dataclasses.replace(cfg, information_receipts={})
    with pytest.raises(ValueError, match="resampling"):
        dataclasses.replace(cfg, seed=1)
    with pytest.raises(ValueError, match="resource"):
        dataclasses.replace(cfg, max_artifact_bytes=6_000_000)


def test_template_base_snapshot_and_adapter_mismatch_stop():
    identity = {
        "base_id": "base",
        "revision": "pin",
        "sftchat_sha256": "template",
        "snapshot_files": {"tokenizer": "digest"},
        "adapters": {"wild_free": {"id": "free0", "sha256": "adapter"}},
    }
    rt.verify_matched_identity(identity, copy.deepcopy(identity))
    for key in ("base_id", "revision", "sftchat_sha256", "snapshot_files", "adapters"):
        changed = copy.deepcopy(identity)
        changed[key] = {} if key in ("snapshot_files", "adapters") else "wrong"
        with pytest.raises(ValueError, match="prototype or template"):
            rt.verify_matched_identity(identity, changed)


def test_actual_consumer_scores_only_after_source_reproduction_and_preserves_attempt(
    bundle, tmp_path, monkeypatch
):
    cfg, ic, rows = bundle
    path = Path("configs/probe/frozen-readout-transfer.yaml")
    result = tmp_path / "results"
    result.mkdir()
    (result / "preuse-review.json").write_text('{"verdict":"pass","head":"synthetic"}')
    frozen = {"id": cfg.id, "test_parents": ic.test_parents}
    (result / "preparation.json").write_text(
        json.dumps(dict(frozen, config_sha256=rt.digest_file(path)))
    )
    x = np.array([[r.y, r.z] for r in rows])
    events = []

    class Head:
        def scores(self, x):
            assert events[0] == "source-reproduced"
            events.append("score")
            return x[:, 0].astype(np.float32)

    def source(cfg):
        events.append("source-reproduced")
        return (
            rows,
            x,
            {
                key: Head()
                for key in ["context_true", "context_permuted", "legacy_own", "legacy_base"]
            },
            dict(frozen),
        )

    monkeypatch.setattr(rt, "sources", source)
    monkeypatch.setattr(rt, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(rt, "experiment_dir", lambda _: tmp_path)
    monkeypatch.setattr(rt, "budget", lambda _: None)
    monkeypatch.setattr(rt, "finish", lambda cfg, report, **kw: report)

    def checked(args, **kw):
        return "synthetic" if args[1] == "rev-parse" else b""

    monkeypatch.setattr(rt.subprocess, "check_output", checked)
    monkeypatch.setattr(rt.subprocess, "run", lambda *a, **kw: None)
    report = rt.run(path, started=time.monotonic())
    assert report["decision"] == "complete-exploratory-readout-transfer"
    assert events == ["source-reproduced", "score", "score", "score", "score"]
    with np.load(tmp_path / cfg.artifact_dir / "attempt/scores.npz", allow_pickle=False) as z:
        assert len(z.files) == 4
    with pytest.raises(FileExistsError):
        rt.run(path, started=time.monotonic())
