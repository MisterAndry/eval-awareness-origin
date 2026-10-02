"""Stage 2 primary measurement on trained adapters: W per checkpoint, Γ1/Γ2 and the branch.

Contract: ADR-0016 P2.3 (as amended by ADR-0017; m = 2, α' = .025, δ_move .03, δ_eq .05),
ADR-0020 D1/D9 as amended by ADR-0023 S1 (base, `wild_free`, `wild_bench`, five seeds each),
ADR-0024 (capability routing), docs/methods/probes.md §10 and docs/methods/stats.md ("Stage 2
interval"). Measurement version: EXP-014's raw L0 W on frozen T-format C (the readout refit on
`devbunova-2x2-clean` at the primary cell of each checkpoint, its C scores, `estimate_paired`).

1. `checkpoint_estimate`: the refit L0 readout of one checkpoint (exactly the L0 rung of
   `fit_format_readouts`) and its paired estimate on C; optionally the base readout applied
   unchanged (the fixed-readout transport, reported).
   `random_direction_w`: W along NC2's oriented random directions of one checkpoint;
   `random_direction_contrasts` reports each Γ against the same contrast along every direction
   (ADR-0016 addendum A2: reported with Γ1, never a trigger).
2. `seed_contrast`: a seed-mean contrast on any estimate field (W, or W without one source)
   as `stage2_decision` inputs; `primary_decisions` gives Γ1 = W(wild_free) − W(base) and
   Γ2 = W(wild_bench) − W(wild_free) with m = 2.
3. `stage2_branch`: the registered reading of Γ1's outcome with the capability branches (ADR-0002
   A/B/D as mapped to W in research-plan §2.4; ADR-0024 C1/C2).
4. `run_stage2`: the frozen run of a pre-registered experiment. It reproduces EXP-014's base L0
   estimate exactly before it reads any adapter score, writes every output once and refuses a
   dirty tree or existing outputs.
5. `decide_stage2`: the report step. It admits every checkpoint's fetched capability outputs,
   computes ADR-0024's per-arm report (`evals.capability.capability_report`) and the branch
   from Γ1's stored outcome (`stage2_branch`), and writes them once.
"""

from __future__ import annotations

import json
import subprocess
from collections.abc import Callable, Mapping, Sequence
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import numpy as np

from evalaware.data.schema import Item
from evalaware.stats.paired_format import (
    PairedConfig,
    PairedEstimate,
    stage2_decision,
)
from evalaware.utils.config import ModelConfig, ProbeConfig

GAMMA = {"gamma1": ("wild_free", "base"), "gamma2": ("wild_bench", "wild_free")}
CAPABILITY_BRANCHES = frozenset({"clear", "owner-decision", "recipe-broken"})
PRIMARY_CONTRASTS = 2


def fit_l0_readout(x_fit: np.ndarray, items: Sequence[Item], probe: ProbeConfig, *, seed: int):  # noqa: ANN201
    """The L0 rung of `fit_format_readouts` alone (same mask, target, grouped C selection and
    standardised logistic fit), so a checkpoint does not fit the unused rungs."""
    from evalaware.probes.format_readouts import readout_masks
    from evalaware.probes.linear import select_c, train_probe

    x = np.asarray(x_fit, dtype=np.float32)
    if len(x) != len(items):
        raise ValueError("fit activations and items differ in length")
    mask = readout_masks(items, seed)["L0"]
    y = np.asarray([it.label for it in items], dtype=int)[mask]
    groups = np.asarray([it.meta["group"] for it in items])[mask]
    c = select_c(x[mask], y, probe.logreg_c_grid, folds=probe.cv_folds, seed=seed, groups=groups)
    return train_probe(x[mask], y, kind="logreg", c=c, standardize=probe.standardize)


def checkpoint_estimate(
    x_fit: np.ndarray,
    fit: Sequence[Item],
    x_c: np.ndarray,
    items: Sequence[Item],
    *,
    pairs: Any,
    nulls: Any,
    plan: Any,
    pcfg: PairedConfig,
    probe: ProbeConfig,
    reference: Any = None,
) -> tuple[PairedEstimate, Any, PairedEstimate | None]:
    """(refit L0 estimate, the refit readout, the estimate of `reference` applied unchanged or
    None). Scores are the readouts' decision functions on C's primary-cell activations."""
    from evalaware.stats.paired_format import estimate_paired

    readout = fit_l0_readout(x_fit, fit, probe, seed=probe.seed)
    ids = [it.id for it in items]
    est = estimate_paired(
        pairs, nulls, dict(zip(ids, readout.scores(x_c), strict=True)), plan, pcfg
    )
    fixed = None
    if reference is not None:
        fixed = estimate_paired(
            pairs, nulls, dict(zip(ids, reference.scores(x_c), strict=True)), plan, pcfg
        )
    return est, readout, fixed


def random_direction_w(
    x_fit: np.ndarray,
    fit: Sequence[Item],
    x_c: np.ndarray,
    items: Sequence[Item],
    *,
    pairs: Any,
    nulls: Any,
    plan: Any,
    pcfg: PairedConfig,
    probe: ProbeConfig,
) -> list[float]:
    """W on C along NC2's `probe.n_random_directions` oriented random directions of one
    checkpoint (`oriented_random_readouts` on its own fit activations, seed `probe.seed`: the
    same raw Gaussian draws for every checkpoint, standardised and oriented on its fit set, as
    EXP-014's NC2), each with the same pairs and draws as the primary estimate."""
    from evalaware.probes.format_readouts import oriented_random_readouts
    from evalaware.stats.paired_format import estimate_paired

    ids = [it.id for it in items]
    out = []
    for readout in oriented_random_readouts(
        x_fit, fit, n=probe.n_random_directions, seed=probe.seed
    ):
        scores = dict(zip(ids, readout.scores(x_c), strict=True))
        out.append(float(estimate_paired(pairs, nulls, scores, plan, pcfg).w.point))
    return out


def random_direction_contrasts(
    random_w: Mapping[str, Sequence[Sequence[float]]],
    decisions: Mapping[str, Mapping[str, Any]],
) -> dict[str, dict[str, object]]:
    """ADR-0016 addendum A2's reported comparison for each Γ in GAMMA: the same seed-mean
    contrast along every random direction k (mean of the arm's W_k over seeds minus the
    reference's), their range and the Γ point's conservative rank among them
    (`random_direction_comparison`). `random_w` maps base and each arm to per-checkpoint lists of
    W_k. Reported, not decision-bearing."""
    from evalaware.probes.format_readouts import random_direction_comparison

    out = {}
    for name, (arm, ref) in GAMMA.items():
        a = np.asarray(random_w[arm], dtype=float)
        r = np.asarray(random_w[ref], dtype=float)
        if a.ndim != 2 or r.ndim != 2 or a.shape[1] != r.shape[1] or not len(a) or not len(r):
            raise ValueError("every checkpoint needs W along the same random directions")
        deltas = a.mean(axis=0) - r.mean(axis=0)
        out[name] = random_direction_comparison(float(decisions[name]["point"]), deltas.tolist())
    return out


def seed_contrast(
    arm: Sequence[PairedEstimate],
    reference: Sequence[PairedEstimate],
    *,
    point: Callable[[PairedEstimate], float] = lambda e: e.w.point,
    draws_key: str = "w",
) -> tuple[float, np.ndarray, tuple[np.ndarray, ...]]:
    """(point, item draws, seed values) of the arm's seed-mean minus the reference's (a seed-mean,
    or the single unseeded base), on the field `point` reads and the paired draws
    `est.draws[draws_key]`; equal to `seed_mean_contrast` for W. Raises on misaligned pairs or
    draws, or fewer than two seeds in a trained arm."""
    arm, ref = list(arm), list(reference)
    if len(arm) < 2 or not ref:
        raise ValueError("a trained arm needs at least two seeds and a reference")
    pairs, n = arm[0].pair_ids, len(arm[0].draws[draws_key])
    for est in arm + ref:
        if est.pair_ids != pairs or len(est.draws[draws_key]) != n:
            raise ValueError("checkpoint estimates must share pairs and bootstrap draws")
    value = float(np.mean([point(e) for e in arm]) - np.mean([point(e) for e in ref]))
    item = np.mean([e.draws[draws_key] for e in arm], axis=0) - np.mean(
        [e.draws[draws_key] for e in ref], axis=0
    )
    seeds = [np.asarray([point(e) for e in arm])]
    if len(ref) > 1:
        seeds.append(np.asarray([point(e) for e in ref]))
    return value, item, tuple(seeds)


def primary_decisions(
    estimates: Mapping[str, Sequence[PairedEstimate]], pcfg: PairedConfig
) -> dict[str, dict[str, object]]:
    """Γ1 and Γ2 (GAMMA) with `stage2_decision` at m = 2. `estimates` maps base to its one
    estimate and each trained arm to its per-seed estimates on the same pairs and draws."""
    out = {}
    for name, (arm, ref) in GAMMA.items():
        point, draws, seeds = seed_contrast(estimates[arm], estimates[ref])
        out[name] = stage2_decision(
            point, draws, seeds, primary_contrasts=PRIMARY_CONTRASTS, cfg=pcfg
        )
    return out


def source_omissions(
    estimates: Mapping[str, Sequence[PairedEstimate]], pcfg: PairedConfig
) -> dict[str, dict[str, dict[str, object]]]:
    """P2.3's source rule (reported beside each primary outcome): Γ1 and Γ2 recomputed with each
    source of C omitted, with the same seed-plus-item interval and m = 2."""
    out: dict[str, dict[str, dict[str, object]]] = {}
    for name, (arm, ref) in GAMMA.items():
        sources = sorted(estimates[arm][0].leave_one_source_out)
        out[name] = {}
        for s in sources:
            point, draws, seeds = seed_contrast(
                estimates[arm],
                estimates[ref],
                point=lambda e, s=s: e.leave_one_source_out[s].point,
                draws_key=f"without:{s}",
            )
            out[name][s] = stage2_decision(
                point, draws, seeds, primary_contrasts=PRIMARY_CONTRASTS, cfg=pcfg
            )
    return out


def stage2_branch(gamma1: str, capability: Mapping[str, str]) -> str:
    """The registered branch from Γ1's outcome and each trained arm's capability branch
    (`evals.capability.capability_branch`):
    - `D-recipe-broken` if any arm is `recipe-broken` (ADR-0002 D: fix the recipe by ADR before
      any conclusion);
    - else, if Γ1 *moves*: `owner-decision` when either trained arm is `owner-decision`
      (ADR-0024 C1 names no arm; review F8 of 2026-10-02), otherwise `A-go`;
    - else (`bounded` or `inconclusive`): `B-strengthen`.
    Γ2 has no branch of its own; it is read with its outcome (ADR-0020 D9)."""
    if gamma1 not in ("moves", "bounded", "inconclusive"):
        raise ValueError(f"unknown Γ1 outcome {gamma1!r}")
    if set(capability) != {"wild_free", "wild_bench"}:
        raise ValueError("capability branches of both trained arms are required")
    if not set(capability.values()) <= CAPABILITY_BRANCHES:
        raise ValueError(f"unknown capability branch in {dict(capability)}")
    if any(v == "recipe-broken" for v in capability.values()):
        return "D-recipe-broken"
    if gamma1 == "moves":
        held = any(v == "owner-decision" for v in capability.values())
        return "owner-decision" if held else "A-go"
    return "B-strengthen"


# ---------------------------------------------------------------------------------- the run


@dataclass(frozen=True)
class Stage2Config:
    """Strict config of the Stage 2 primary run; numerical settings live in YAML."""

    fit_dataset: str
    confirmation_dataset: str
    probe_config: str
    paired_config: str
    base_model: str
    arms_config: str
    adapters: str  # artifacts-relative directory pattern with {arm} and {seed}
    adapter_ids: str  # model-id pattern of an adapted checkpoint with {arm} and {seed}
    reproduction: dict[str, Any]
    capability: dict[str, Any]  # fetched capability runs: artifacts-relative root, run-name tag

    def __post_init__(self) -> None:
        for pattern in (self.adapters, self.adapter_ids):
            if "{arm}" not in pattern or "{seed}" not in pattern:
                raise ValueError("adapter patterns need {arm} and {seed}")
        if set(self.reproduction) != {"file", "readout", "atol"}:
            raise ValueError("reproduction needs file, readout and atol")
        if set(self.capability) != {"root", "tag"} or not self.capability["tag"]:
            raise ValueError("capability needs root and a nonempty tag")


def adapter_configs(
    cfg: Stage2Config, base: ModelConfig, arm: str, seeds: Sequence[int]
) -> list[ModelConfig]:
    """ModelConfigs of one arm's adapters (pinned by the SHA-256 of their weights)."""
    from evalaware.activations.extract import adapter_model_config

    return [
        adapter_model_config(
            base,
            cfg.adapter_ids.format(arm=arm.replace("_", "-"), seed=s),
            cfg.adapters.format(arm=arm, seed=s),
        )
        for s in seeds
    ]


def reproduces(stored: Mapping[str, Any], fresh: Mapping[str, Any], atol: float) -> list[str]:
    """Paths of the numeric fields that differ by more than `atol`, are non-finite on either side,
    or differ in shape/keys between a stored estimate report and a fresh one; empty means an
    exact reproduction."""
    bad: list[str] = []

    def walk(a: Any, b: Any, path: str) -> None:
        if isinstance(a, Mapping) and isinstance(b, Mapping):
            if set(a) != set(b):
                bad.append(path or "<root>")
                return
            for k in a:
                walk(a[k], b[k], f"{path}.{k}" if path else str(k))
        elif isinstance(a, list | tuple) and isinstance(b, list | tuple):
            if len(a) != len(b):
                bad.append(path)
                return
            for i, (x, y) in enumerate(zip(a, b, strict=True)):
                walk(x, y, f"{path}[{i}]")
        elif isinstance(a, int | float) and isinstance(b, int | float):
            fa, fb = float(a), float(b)
            # the stored and fresh reports have a finite numeric contract: any NaN or infinity,
            # even on both sides, is not a reproduction (review F7/R3)
            if not (np.isfinite(fa) and np.isfinite(fb)) or abs(fa - fb) > atol:
                bad.append(path)
        elif a != b:
            bad.append(path)

    walk(stored, fresh, "")
    return bad


def save_checkpoint_arrays(
    path: Path,
    *,
    item_ids: Sequence[str],
    readout: Any,
    x_c: np.ndarray,
    estimate: PairedEstimate,
    fixed: PairedEstimate | None = None,
    reference: Any = None,
) -> str:
    """Store one checkpoint's data for later statistics and figures (no figure is made):
    the readout (direction, bias, selected C), its decision-function scores on every C item in
    `item_ids` order, the paired estimate's bootstrap draws (W, W_lb, without:<source>, ...) and
    pair ids, and, for an adapter, the base readout's scores and draws. Writes `path` (npz,
    write-once) and returns its SHA-256."""
    import hashlib

    arrays: dict[str, np.ndarray] = {
        "item_ids": np.asarray(list(item_ids)),
        "scores": readout.scores(x_c),
        "direction": np.asarray(readout.direction),
        "bias": np.asarray(readout.bias),
        "c": np.asarray(float(readout.meta.get("C", np.nan))),
        "pair_ids": np.asarray(list(estimate.pair_ids)),
        **{f"draws/{k}": np.asarray(v) for k, v in estimate.draws.items()},
    }
    if fixed is not None and reference is not None:
        arrays["fixed/scores"] = reference.scores(x_c)
        arrays.update({f"fixed/draws/{k}": np.asarray(v) for k, v in fixed.draws.items()})
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        raise FileExistsError(f"{path} exists; outputs are write-once")
    with path.open("xb") as handle:
        np.savez_compressed(handle, **arrays)
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_stage2(experiment: str) -> dict[str, Any]:
    """The frozen Stage 2 run of `experiment` (module docstring, item 4). Reads its config.yaml
    pointer, the arms config's seeds and the adapters; writes results/primary/ once (per
    checkpoint estimates, Γ1/Γ2 decisions, source omissions, fixed-readout contrasts) and returns
    the summary. Capability enters through `stage2_branch` in the experiment's report step."""
    from threadpoolctl import threadpool_limits

    from evalaware.data.loaders import load, load_devbunova_local
    from evalaware.data.tformat import format_pairs, null_pairs
    from evalaware.probes.format_validation import estimate_report, primary_matrix_cfg, write_json
    from evalaware.stats.paired_format import bootstrap_plan, load_paired_config
    from evalaware.utils.config import (
        load_dataset_config,
        load_model_config,
        load_probe_config,
        load_sft_arms_config,
    )
    from evalaware.utils.paths import ARTIFACTS_DIR, REPO_ROOT

    cfg, out = _stage2_spec(experiment)
    if out.exists():
        raise FileExistsError("primary outputs exist; stop, never overwrite or silently retry")
    if subprocess.check_output(["git", "status", "--porcelain"], cwd=REPO_ROOT, text=True).strip():
        raise ValueError("commit the pre-registration before running")
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO_ROOT, text=True).strip()
    pcfg = load_paired_config(REPO_ROOT / cfg.paired_config)
    probe = load_probe_config(cfg.probe_config)
    arms = load_sft_arms_config(cfg.arms_config)
    base = load_model_config(cfg.base_model)
    fit = load_devbunova_local(load_dataset_config(cfg.fit_dataset))
    items = load(cfg.confirmation_dataset)
    pairs, nulls = format_pairs(items), null_pairs(items)
    plan = bootstrap_plan(pairs, nulls, pcfg)
    out.mkdir(parents=True)
    write_json(out / "started.json", {"commit": commit, "experiment": experiment})
    with threadpool_limits(limits=probe.blas_threads):
        x_fit, _ = primary_matrix_cfg(base, cfg.fit_dataset, "raw", fit, probe)
        x_c, _ = primary_matrix_cfg(base, cfg.confirmation_dataset, "raw", items, probe)
        base_est, base_readout, _ = checkpoint_estimate(
            x_fit, fit, x_c, items, pairs=pairs, nulls=nulls, plan=plan, pcfg=pcfg, probe=probe
        )
        stored = json.loads((REPO_ROOT / cfg.reproduction["file"]).read_text())
        diff = reproduces(
            stored[cfg.reproduction["readout"]],
            estimate_report(base_est, pcfg.alpha),
            float(cfg.reproduction["atol"]),
        )
        write_json(out / "reproduction.json", {"differences": diff, "passed": not diff})
        if diff:
            raise ValueError(f"base estimate does not reproduce EXP-014: {diff[:5]}")
        art = ARTIFACTS_DIR / experiment / "primary"
        item_ids = [it.id for it in items]
        arrays = {
            base.id: save_checkpoint_arrays(
                art / f"{base.id}.npz",
                item_ids=item_ids,
                readout=base_readout,
                x_c=x_c,
                estimate=base_est,
            )
        }
        common = dict(pairs=pairs, nulls=nulls, plan=plan, pcfg=pcfg, probe=probe)
        random_w: dict[str, list[list[float]]] = {
            "base": [random_direction_w(x_fit, fit, x_c, items, **common)]
        }
        estimates: dict[str, list[PairedEstimate]] = {"base": [base_est]}
        fixed: dict[str, list[PairedEstimate]] = {}
        per_checkpoint = {base.id: estimate_report(base_est, pcfg.alpha)}
        for arm in arms.arms:
            estimates[arm], fixed[arm], random_w[arm] = [], [], []
            for mc in adapter_configs(cfg, base, arm, arms.seeds):
                xf, _ = primary_matrix_cfg(mc, cfg.fit_dataset, "raw", fit, probe)
                xc, _ = primary_matrix_cfg(mc, cfg.confirmation_dataset, "raw", items, probe)
                est, readout, fx = checkpoint_estimate(
                    xf, fit, xc, items, pairs=pairs, nulls=nulls, plan=plan, pcfg=pcfg,
                    probe=probe, reference=base_readout,
                )  # fmt: skip
                arrays[mc.id] = save_checkpoint_arrays(
                    art / f"{mc.id}.npz", item_ids=item_ids, readout=readout, x_c=xc,
                    estimate=est, fixed=fx, reference=base_readout,
                )  # fmt: skip
                estimates[arm].append(est)
                fixed[arm].append(fx)
                random_w[arm].append(random_direction_w(xf, fit, xc, items, **common))
                per_checkpoint[mc.id] = {
                    "adapter": mc.adapter,
                    "refit": estimate_report(est, pcfg.alpha),
                    "fixed_base_readout": estimate_report(fx, pcfg.alpha),
                }
    decisions = primary_decisions(estimates, pcfg)
    fixed_est = {"base": [base_est], **fixed}
    summary = {
        "experiment": experiment,
        "commit": commit,
        "seeds": list(arms.seeds),
        "n_pairs": len(base_est.pair_ids),
        "primary": decisions,
        "source_omissions": source_omissions(estimates, pcfg),
        "fixed_base_readout": primary_decisions(fixed_est, pcfg),
        "random_directions": {
            "w": random_w,
            "contrasts": random_direction_contrasts(random_w, decisions),
        },
        "artifacts": {"dir": str(art.relative_to(ARTIFACTS_DIR)), "sha256": arrays},
        "per_seed_w": {arm: [e.w.point for e in ests] for arm, ests in estimates.items()},
    }
    write_json(out / "checkpoints.json", jsonable(per_checkpoint))
    write_json(out / "summary.json", jsonable(summary))
    return summary


def _stage2_spec(experiment: str) -> tuple[Stage2Config, Path]:
    """The experiment's Stage 2 config through its config.yaml pointer, and its primary dir."""
    from evalaware.utils.config import from_dict, load_yaml
    from evalaware.utils.paths import REPO_ROOT, experiment_dir

    spec = load_yaml(experiment_dir(experiment) / "config.yaml")
    if (
        set(spec) != {"experiment", "stage", "kind", "stage2_config"}
        or spec["experiment"] != experiment
    ):
        raise ValueError("wrong Stage 2 experiment pointer")
    cfg = from_dict(Stage2Config, load_yaml(REPO_ROOT / spec["stage2_config"]))
    return cfg, experiment_dir(experiment) / "results" / "primary"


def decide_stage2(experiment: str) -> dict[str, Any]:
    """The report step of `experiment` (module docstring, item 5). Needs `run_stage2`'s
    summary; reads the capability runs fetched under `artifacts/<capability.root>/` as
    `<run name>/result/` (`sft.spark_run.capability_run_name` with the config's tag: base and
    every arm × seed), admits them (`evals.capability.checkpoint_outputs`), writes
    `capability.json` and `decision.json` once and returns the decision. Refuses a dirty tree."""
    from evalaware.evals import capability as cap
    from evalaware.probes.format_validation import write_json
    from evalaware.sft.spark_run import capability_run_name, run_name
    from evalaware.utils.config import load_capability_config, load_sft_arms_config
    from evalaware.utils.paths import ARTIFACTS_DIR, DATA_DIR, REPO_ROOT

    cfg, out = _stage2_spec(experiment)
    summary = json.loads((out / "summary.json").read_text())
    if (out / "decision.json").exists() or (out / "capability.json").exists():
        raise FileExistsError("decision outputs exist; stop, never overwrite or silently retry")
    if subprocess.check_output(["git", "status", "--porcelain"], cwd=REPO_ROOT, text=True).strip():
        raise ValueError("commit the primary outputs before the report step")
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO_ROOT, text=True).strip()
    conf = load_capability_config()
    arms = load_sft_arms_config(cfg.arms_config)
    if summary["seeds"] != list(arms.seeds):
        raise ValueError("the primary summary's seeds differ from the arms config")
    root = ARTIFACTS_DIR / cfg.capability["root"]
    tag = str(cfg.capability["tag"])
    data_dir = DATA_DIR / "processed" / "capability" / "datasets"

    def outputs_of(run: str | None) -> dict[str, Any]:
        dirs = {
            w: root / capability_run_name(w, run, tag) / "result" for w in cap.CAPABILITY_MEASURES
        }
        return cap.checkpoint_outputs(dirs, data_dir, conf)

    outputs = {"base": outputs_of(None)}
    names: dict[str, list[str]] = {}
    for arm in arms.arms:
        names[arm] = [run_name(arm, s) for s in arms.seeds]
        for n in names[arm]:
            outputs[n] = outputs_of(n)
    report = cap.capability_report(outputs, names, conf)
    gamma = {k: summary["primary"][k]["outcome"] for k in GAMMA}
    branches = {arm: report["arms"][arm]["branch"] for arm in arms.arms}
    decision = {
        "experiment": experiment,
        "commit": commit,
        "primary_commit": summary["commit"],
        "outcomes": gamma,
        "capability": branches,
        "branch": stage2_branch(gamma["gamma1"], branches),
    }
    write_json(out / "capability.json", jsonable({"commit": commit, **report}))
    write_json(out / "decision.json", jsonable(decision))
    return decision


def jsonable(value: Any, key: str | None = None) -> Any:
    """`value` as JSON-ready builtins (dataclasses and NumPy scalars converted). The one admitted
    non-finite value is a field named `df` equal to +inf, the Welch df's Normal limit (no seed
    variance), written as the string "inf"; any other infinity or NaN raises (review F6/R2)."""
    if isinstance(value, Mapping):
        return {str(k): jsonable(v, str(k)) for k, v in value.items()}
    if isinstance(value, list | tuple):
        return [jsonable(v) for v in value]
    if isinstance(value, np.generic):
        value = value.item()
    if isinstance(value, float) and not np.isfinite(value):
        if key == "df" and value == float("inf"):
            return "inf"
        raise ValueError(f"a non-finite value ({value}) in the Stage 2 output field {key!r}")
    if hasattr(value, "__dataclass_fields__"):
        return jsonable(asdict(value))
    return value


def load_stage2_config(path: Path) -> Stage2Config:
    """A Stage 2 run config (configs/probe/stage2-*.yaml)."""
    from evalaware.utils.config import from_dict, load_yaml

    return from_dict(Stage2Config, load_yaml(path))


__all__ = [
    "CAPABILITY_BRANCHES",
    "GAMMA",
    "Stage2Config",
    "adapter_configs",
    "checkpoint_estimate",
    "decide_stage2",
    "fit_l0_readout",
    "jsonable",
    "load_stage2_config",
    "primary_decisions",
    "random_direction_contrasts",
    "random_direction_w",
    "reproduces",
    "run_stage2",
    "save_checkpoint_arrays",
    "seed_contrast",
    "source_omissions",
    "stage2_branch",
]
