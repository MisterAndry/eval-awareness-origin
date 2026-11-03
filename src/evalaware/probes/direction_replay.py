"""Exact frozen EXP-034 replay before training-seed replication (ADR-0039)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np

from evalaware.activations.lora_directions import norm_match
from evalaware.data.assigned_context import canonical_json, digest_bytes, digest_file
from evalaware.probes.lora_directions import load_direction_config, source_bundle
from evalaware.probes.stage2 import jsonable
from evalaware.stats.lora_components import cohort_plan, state_values
from evalaware.stats.lora_directions import direction_profile
from evalaware.utils.paths import REPO_ROOT, experiment_dir


def restore_module_order(values: dict[str, float], projections: list[str]) -> dict[str, float]:
    """Restore frozen HF numeric-layer/projection traversal lost by canonical JSON sorting."""
    rank = {name: i for i, name in enumerate(projections)}
    return {
        key: values[key]
        for key in sorted(
            values,
            key=lambda key: (
                int(key.split(".")[2]),
                rank[key.split(".")[-2]],
            ),
        )
    }


def replay_directions(
    path: Path,
    pins: dict[str, str],
    projections: list[str],
) -> tuple[Any, dict[str, Any], dict[str, Any], dict[str, np.ndarray], dict[str, Any]]:
    """Reproduce108+6/114draws/20audits/1176chunks/intents/frozen projections exactly."""
    cfg = load_direction_config(path)
    root = experiment_dir(cfg.experiment) / "results"
    records = {}
    for name, sha in pins.items():
        p = root / f"{name}.json"
        if digest_file(p) != sha:
            raise ValueError("frozen direction-source receipt changed")
        records[name] = json.loads(p.read_text())
    report, final, prep = (records[k] for k in ("development", "finalization", "preparation"))
    if (root / "resource-stop.json").exists() or final[
        "decision"
    ] != "complete-exploratory-lora-direction-profile":
        raise ValueError("complete frozen direction source required")
    core, bundle, source, old = source_bundle(cfg)
    if source != prep["source"]:
        raise ValueError("direction-source chain changed")
    if digest_file(REPO_ROOT / cfg.data_dir / "development.json") != prep["bank_sha256"]:
        raise ValueError("source input bank changed")
    directory = REPO_ROOT / cfg.artifact_dir / "pilot"
    if digest_file(directory / "draws.npz") != report["draw_sha256"]:
        raise ValueError("source scalar-draw archive changed")
    scores, hashes, audits, audit_hashes = {}, {}, {}, {}
    count = 0
    inputs = bundle["bank"]["inputs"]
    for state in cfg.states:
        sd = directory / state.replace("/", "-")
        if json.loads((sd / "load-intent.json").read_text()) != dict(
            state=state, forwards_so_far=count
        ):
            raise ValueError("source model order changed")
        if state != "base":
            arm, part = state.split("/")
            ap = sd / "parameter-audit.json"
            audit = json.loads(ap.read_text())
            audits[state] = audit
            audit_hashes[state] = digest_file(ap)
            if (
                audit["cloned_base_bytes"]
                != records["resource-preflight"]["source_shape_measurements"][arm][
                    "target_base_clone_bytes"
                ]
            ):
                raise ValueError("source clone inventory changed")
            if len(audit["norm2"]) != 224 or len(audit["module_invariance"]) != 224:
                raise ValueError("source complete target audit required")
            signs = digest_bytes(
                canonical_json({k: v["sign_sha256"] for k, v in audit["module_invariance"].items()})
            )
            if signs != source["sign_inventory"]["sign_sha256"][part]:
                raise ValueError("source shared sign identity changed")
            if part != "full":
                full = audits[arm + "/full"]
                expected = norm_match(
                    restore_module_order(full["norm2"], projections),
                    restore_module_order(audit["norm2"], projections),
                    core.modules,
                    layer=core.layer,
                    module_rtol=cfg.module_norm_rtol,
                    aggregate_rtol=cfg.aggregate_norm_rtol,
                )
                if expected != audit["norm_match"] or not expected["passed"]:
                    raise ValueError("source effective norm audit does not reproduce exactly")
                for key, value in audit["module_invariance"].items():
                    before = full["module_invariance"][key]
                    if (
                        value["a_sha256"] != before["a_sha256"]
                        or value["b_abs_sha256"] != before["b_abs_sha256"]
                        or value["positive_rows"]
                        != (0 if part == "mirror" else value["output_rows"] // 2)
                    ):
                        raise ValueError("source matrix invariance changed")
        expected = [f"{i:04d}.npz" for i in range(0, len(inputs), core.batch_size)]
        if sorted(p.name for p in sd.glob("*.npz")) != expected or sorted(
            p.name for p in sd.glob("*-intent.json")
        ) != sorted(["load-intent.json"] + [n.replace(".npz", "-intent.json") for n in expected]):
            raise ValueError("source chunk/intent inventory changed")
        values, hashes[state] = [], {}
        for first, name in zip(range(0, len(inputs), core.batch_size), expected, strict=True):
            count += core.batch_size
            intent = json.loads((sd / name.replace(".npz", "-intent.json")).read_text())
            if intent != dict(
                state=state,
                ids=[r["id"] for r in inputs[first : first + core.batch_size]],
                forwards_reserved=count,
            ):
                raise ValueError("source model/input reservations changed")
            hashes[state][name] = digest_file(sd / name)
            with np.load(sd / name, allow_pickle=False) as d:
                x, s = d["features"], d["scores"]
                if (
                    x.shape != (core.batch_size, core.width)
                    or x.dtype != np.float16
                    or not np.isfinite(x).all()
                    or not np.array_equal(bundle["readout"].scores(x), s)
                ):
                    raise ValueError("source finite feature/projection changed")
                values.append(s.copy())
        scores[state] = np.concatenate(values)
    if (
        hashes != report["chunk_sha256"]
        or audit_hashes != report["parameter_audit_sha256"]
        or count != report["forwards"]
        or count != final["forwards"]
        or count != cfg.max_forwards
    ):
        raise ValueError("source output/forward inventory changed")
    plan = cohort_plan(bundle["pairs"], core.seed, core.bootstrap_draws)
    profile = direction_profile(bundle["pairs"], scores, plan, cfg.control_seeds, core.alpha)
    with np.load(directory / "draws.npz", allow_pickle=False) as archive:
        if len(archive.files) != 114:
            raise ValueError("source114scalar arrays required")
        for name, value in profile.items():
            small = jsonable({k: v for k, v in value.items() if k != "draws"})
            if small != report["profile"][name] or not np.array_equal(
                archive["profile/" + name], value["draws"]
            ):
                raise ValueError("source108profiles do not reproduce exactly")
        for state in ("base", "wild_free/full", "wild_bench/full"):
            before = state_values(bundle["pairs"], old[state], plan)
            after = state_values(bundle["pairs"], scores[state], plan)
            for metric in ("w", "gap"):
                key = state + "/fresh-minus-EXP033/" + metric
                d = after[metric][1] - before[metric][1]
                expected = dict(
                    point=after[metric][0] - before[metric][0],
                    interval=np.quantile(d, [core.alpha / 2, 1 - core.alpha / 2]).tolist(),
                )
                if expected != report["companions"][key] or not np.array_equal(
                    archive["companions/" + key], d
                ):
                    raise ValueError("source six companions do not reproduce exactly")
    if (
        hashes != records["postrun-selfcheck"]["chunk_sha256"]
        or audit_hashes != records["postrun-selfcheck"]["parameter_audit_sha256"]
    ):
        raise ValueError("source self-check pins changed")
    frozen = dict(
        source=cfg.experiment,
        receipts=pins,
        complete_profiles=108,
        complete_companions=6,
        complete_draw_arrays=114,
        complete_parameter_audits=20,
        chunk_sha256=hashes,
        parameter_audit_sha256=audit_hashes,
        forwards=count,
        source_chain=source,
        draw_sha256=report["draw_sha256"],
        model_identity=prep["identity"],
    )
    return core, bundle, frozen, scores, profile
