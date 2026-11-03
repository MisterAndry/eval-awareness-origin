"""Exact EXP-033 source replay for later diagnostics, without neural models (ADR-0038)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np

from evalaware.data.assigned_context import digest_file
from evalaware.probes.lora_components import input_tokens, load_component_config, source_inputs
from evalaware.probes.stage2 import jsonable
from evalaware.stats.lora_components import cohort_plan, component_profile, state_values
from evalaware.utils.paths import REPO_ROOT, experiment_dir


def replay_components(
    config_path: Path,
    result_sha256: dict[str, str],
) -> tuple[dict[str, Any], dict[str, Any], dict[str, np.ndarray]]:
    """Reproduce all44+6 reports/50draws/392chunks/intents/projections before reuse."""
    cfg = load_component_config(config_path)
    root = experiment_dir(cfg.experiment) / "results"
    records = {}
    for name, sha in result_sha256.items():
        path = root / f"{name}.json"
        if digest_file(path) != sha:
            raise ValueError("frozen EXP-033 receipt changed")
        records[name] = json.loads(path.read_text())
    report, final, prep = (records[k] for k in ("development", "finalization", "preparation"))
    if (root / "resource-stop.json").exists() or final[
        "decision"
    ] != "complete-exploratory-lora-component-profile":
        raise ValueError("source did not complete")
    bundle, frozen = source_inputs(cfg)
    if frozen != prep["source"] or input_tokens(bundle, cfg)[1] != prep["tokens"]:
        raise ValueError("source inputs/features/tokens changed")
    if digest_file(REPO_ROOT / cfg.data_dir / "development.json") != prep["bank_file_sha256"]:
        raise ValueError("source bank changed")
    directory = REPO_ROOT / cfg.artifact_dir / "pilot"
    draw_file = directory / "draws.npz"
    if digest_file(draw_file) != report["draw_sha256"]:
        raise ValueError("source draw archive changed")
    scores, hashes, count = {}, {}, 0
    inputs = bundle["bank"]["inputs"]
    for state in cfg.states:
        sd = directory / state.replace("/", "-")
        expected = [f"{i:04d}.npz" for i in range(0, len(inputs), cfg.batch_size)]
        if sorted(p.name for p in sd.glob("*.npz")) != expected or sorted(
            p.name for p in sd.glob("*-intent.json")
        ) != [n.replace(".npz", "-intent.json") for n in expected]:
            raise ValueError("source chunk/intent inventory changed")
        values, hashes[state] = [], {}
        for first, name in zip(range(0, len(inputs), cfg.batch_size), expected, strict=True):
            count += cfg.batch_size
            intent = json.loads((sd / name.replace(".npz", "-intent.json")).read_text())
            if intent != dict(
                state=state,
                ids=[r["id"] for r in inputs[first : first + cfg.batch_size]],
                forwards_reserved=count,
            ):
                raise ValueError("source unique model/input order changed")
            hashes[state][name] = digest_file(sd / name)
            with np.load(sd / name, allow_pickle=False) as d:
                x, s = d["features"], d["scores"]
                if (
                    x.shape != (cfg.batch_size, cfg.width)
                    or x.dtype != np.float16
                    or not np.isfinite(x).all()
                    or not np.array_equal(bundle["readout"].scores(x), s)
                ):
                    raise ValueError("source captured feature/projection changed")
                values.append(s.copy())
        scores[state] = np.concatenate(values)
    if (
        hashes != report["chunk_sha256"]
        or count != report["forwards"]
        or count != final["forwards"]
    ):
        raise ValueError("source intent/forward accounting changed")
    if records["postrun-selfcheck"]["chunk_sha256"] != hashes:
        raise ValueError("source self-check chunk pins changed")
    plan = cohort_plan(bundle["pairs"], cfg.seed, cfg.bootstrap_draws)
    profile = component_profile(bundle["pairs"], scores, plan, cfg.alpha)
    with np.load(draw_file, allow_pickle=False) as archive:
        if len(archive.files) != 50:
            raise ValueError("complete source draw inventory required")
        for name, value in profile.items():
            small = jsonable({k: v for k, v in value.items() if k != "draws"})
            if report["profile"][name] != small or not np.array_equal(
                archive["profile/" + name], value["draws"]
            ):
                raise ValueError("source44profiles do not reproduce exactly")
        for arm, old in bundle["old"].items():
            state = "base" if arm == "base" else arm + "/full"
            before = state_values(bundle["pairs"], old, plan)
            after = state_values(bundle["pairs"], scores[state], plan)
            for metric in ("w", "gap"):
                key = arm + "/fresh-minus-historical/" + metric
                delta = after[metric][1] - before[metric][1]
                small = dict(
                    point=after[metric][0] - before[metric][0],
                    interval=np.quantile(delta, [cfg.alpha / 2, 1 - cfg.alpha / 2]).tolist(),
                )
                if report["companions"][key] != small or not np.array_equal(
                    archive["companions/" + key], delta
                ):
                    raise ValueError("source six companions do not reproduce exactly")
    reproduced = dict(
        source=cfg.experiment,
        receipts=result_sha256,
        draw_sha256=report["draw_sha256"],
        complete_profiles=44,
        complete_companions=6,
        complete_draw_arrays=50,
        chunk_sha256=hashes,
        unique_model_input_forwards=count,
        original_source=frozen,
        tokens=prep["tokens"],
        identity=prep["identity"],
    )
    return bundle, reproduced, scores
