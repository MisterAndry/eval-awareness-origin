"""Independent paired-seed/Welch oracles, immutable-byte boundaries and replay ordering."""

import math
import statistics
from pathlib import Path

import numpy as np
import pytest
from scipy.stats import norm, t

from evalaware.probes.direction_replay import restore_module_order
from evalaware.probes.direction_replication import load_replication_config, states_for_seeds
from evalaware.stats.direction_replication import aggregate_direction_seeds
from evalaware.utils.file_budget import ImmutableFileBudget


def _profiles():
    x = np.linspace(-1, 1, 1000)
    profiles = {}
    for seed in range(5):
        profiles[seed] = {}
        for arm, offset in [("wild_free", 0.0), ("wild_bench", 0.03)]:
            for metric in ["w", "gap"]:
                # Shared training variation cancels inside full-minus-reflection, not across arms.
                scale = 0.01 if metric == "w" else 10.0
                full = 0.6 + scale * seed + offset
                difference = (
                    (0.10 if metric == "w" else 1.0) if seed else (0.25 if metric == "w" else 100.0)
                )
                vals = {
                    "full": full,
                    "reflection_mean": full - difference,
                    "mirror": 0.8 - scale * seed + offset,
                }
                draw = {
                    part: point
                    + x * 0.02
                    + x**2 * 0.001 * seed * (0.9 if part == "reflection_mean" else 1.0)
                    for part, point in vals.items()
                }
                for part, point in vals.items():
                    profiles[seed][f"{arm}/{part}/{metric}"] = dict(point=point, draws=draw[part])
                for part in ["full", "mirror", "reflection_mean"]:
                    profiles[seed][f"{arm}/{part}-base/{metric}"] = dict(
                        point=vals[part] - 0.75, draws=draw[part] - (0.75 + x * 0.01)
                    )
                for left, right in [("full", "reflection_mean"), ("full", "mirror")]:
                    profiles[seed][f"{arm}/{left}-{right}/{metric}"] = dict(
                        point=vals[left] - vals[right], draws=draw[left] - draw[right]
                    )
    return profiles


def _oracle(a, ad, r=None, rd=None):
    point = statistics.mean(a) - (statistics.mean(r) if r is not None else 0)
    item = np.mean(ad, axis=0) - (np.mean(rd, axis=0) if rd is not None else 0)
    groups = [a] + ([r] if r is not None else [])
    terms = [statistics.variance(values) / len(values) for values in groups]
    variance = float(np.var(item, ddof=1)) + sum(terms)
    denominator = sum(v * v / (len(g) - 1) for v, g in zip(terms, groups, strict=True))
    degrees = variance * variance / denominator if denominator else math.inf
    critical = t.ppf(0.975, degrees) if math.isfinite(degrees) else norm.ppf(0.975)
    se = math.sqrt(variance)
    return point, [point - critical * se, point + critical * se], se, degrees


@pytest.mark.parametrize("seeds", [[1, 2, 3, 4], [0, 1, 2, 3, 4]])
def test_all26_aggregate_oracles_and_known_seed_zero_separation(seeds):
    profiles = _profiles()
    actual = aggregate_direction_seeds(profiles, seeds, 0.05)
    assert len(actual) == 26
    for key, value in actual.items():
        if key.startswith("benchmark-free/"):
            suffix = key.removeprefix("benchmark-free/")
            left = [profiles[s]["wild_bench/" + suffix] for s in seeds]
            right = [profiles[s]["wild_free/" + suffix] for s in seeds]
            expected = _oracle(
                [v["point"] for v in left],
                [v["draws"] for v in left],
                [v["point"] for v in right],
                [v["draws"] for v in right],
            )
        else:
            values = [profiles[s][key] for s in seeds]
            expected = _oracle([v["point"] for v in values], [v["draws"] for v in values])
        assert value["point"] == pytest.approx(expected[0], abs=1e-12)
        np.testing.assert_allclose(value["interval"], expected[1], rtol=1e-10, atol=1e-12)
        assert value["se"] == pytest.approx(expected[2], abs=1e-12)
        if math.isfinite(expected[3]):
            assert value["df"] == pytest.approx(expected[3], rel=1e-10)
        else:
            assert math.isinf(value["df"])
    target = actual["wild_free/full-reflection_mean/gap"]
    assert target["point"] == pytest.approx(1.0 if seeds[0] == 1 else 20.8)
    if seeds[0] == 1:
        assert target["se"] < 0.001  # Treating own controls as independent would be much larger.


def test_complete_seed_state_schedule_and_legacy_order():
    cfg = load_replication_config(Path("configs/probe/direction-seed-replication.yaml"))
    states = states_for_seeds(cfg.training_seeds, list(range(8)))
    assert len(states) == len(set(states)) == 81 and states[0] == "base"
    for seed in cfg.training_seeds:
        for arm in ["wild_free", "wild_bench"]:
            assert states.index(f"seed{seed}/{arm}/full") < states.index(f"seed{seed}/{arm}/mirror")
    values = {f"model.layers.{i}.self_attn.q_proj.weight": float(i) for i in [0, 1, 10, 2]}
    ordered = restore_module_order(values, cfg.legacy_norm_module_order)
    assert [int(k.split(".")[2]) for k in ordered] == [0, 1, 2, 10]


def test_immutable_file_counter_exact_initial_new_drift_and_boundaries(tmp_path):
    one, two = tmp_path / "a", tmp_path / "b"
    one.mkdir()
    two.mkdir()
    (one / "prepared").write_bytes(b"initial")
    ledger = ImmutableFileBudget([one, two])
    assert ledger.total == 7
    p = two / "output"
    p.write_bytes(b"new bytes")
    ledger.record(p)
    assert ledger.total == 16
    ledger.verify()
    with pytest.raises(ValueError):
        ledger.record(p)
    outside = tmp_path / "outside"
    outside.write_bytes(b"no")
    with pytest.raises(ValueError):
        ledger.record(outside)
    p.write_bytes(b"changed")
    with pytest.raises(ValueError):
        ledger.verify()
    with pytest.raises(ValueError):
        ImmutableFileBudget([one, one / "nested"])
    p.write_bytes(b"new bytes")
    (two / "unrecorded").write_bytes(b"x")
    with pytest.raises(ValueError):
        ledger.verify()


def test_actual_replication_dirty_gate_before_source(monkeypatch):
    import evalaware.probes.direction_replication as worker

    monkeypatch.setattr(worker.subprocess, "check_output", lambda *a, **k: b"dirty")
    monkeypatch.setattr(worker, "source_inputs", lambda *a: pytest.fail("source before gate"))
    with pytest.raises(ValueError, match="clean committed"):
        worker.run(Path("configs/probe/direction-seed-replication.yaml"), started=0)


def test_cached_byte_guard_boundary_avoids_full_rescan(monkeypatch):
    import evalaware.probes.task_boundary as worker

    cfg = load_replication_config(Path("configs/probe/direction-seed-replication.yaml"))
    monkeypatch.setattr(worker.time, "monotonic", lambda: 1.0)
    monkeypatch.setattr(worker, "cpu_seconds", lambda: 0.0)
    monkeypatch.setattr(worker, "artifact_bytes", lambda cfg: pytest.fail("unexpected full rescan"))
    worker.guard(cfg, 0.0, 0, bytes_used=0)
    worker.guard(cfg, 0.0, 0, bytes_used=cfg.max_artifact_bytes)
    with pytest.raises(worker.ContextResourceLimitError):
        worker.guard(cfg, 0.0, 0, bytes_used=cfg.max_artifact_bytes + 1)
