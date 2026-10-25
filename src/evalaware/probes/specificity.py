"""Stored-data specificity audit of the Stage 2 readout (B-2026-10-24 task 2a; exploratory).

Descriptive companions of NC2 and the fixed-readout transport (ADR-0016 addendum A2,
docs/methods/probes.md §10), computed from stored caches and arrays with the registered
estimators, probe seed and pair-cluster draws. Nothing here is decision-bearing: no threshold,
no branch, and registered NC2 is unchanged.

1. `random_fit_aurocs`: the fit-label AUROC of each Gaussian direction on fit-standardised
   activations, the quantity whose side of .5 sets NC2's orientation (`oriented_random_readouts`).
   `flipped`: a readout with its orientation reversed (scores negated exactly). Together they
   score a random direction under the four procedures {checkpoint, base} standardisation ×
   {checkpoint, base} orientation (`PROCEDURES`).
2. `pair_index` / `pair_wins` / `w_point`: per-pair wins and the registered point W of
   `estimate_paired` without its bootstrap, for many directions.
3. `subset_w`: W on a subset of format pairs (point and the registered draws restricted to it),
   with the registered label × source weights, overall or for one label.
4. `contrast_interval`: the seed-plus-item interval (`stage2_interval`) of a seed-mean contrast
   against an unseeded base or another seeded arm; `paired_difference` for differences of
   two readouts on the same checkpoints (the crossed-readout paths).
5. `run_specificity_audit`: the audit of stored EXP-017/EXP-020 checkpoints, reproduction first.
6. `matched_specificity` (ADR-0026 C5; EXP-022's registered secondary, B-2026-10-24 task 3): a
   primary contrast along the base L0 readout transported unchanged, ranked among base random
   readouts transported unchanged whose base W lies within `window` of L0's (`rank_fraction`,
   per draw too); `w_columns` / `w_column_draws` give W of many directions at once.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from evalaware.data.schema import Item
from evalaware.probes.controls import random_unit_directions
from evalaware.probes.linear import Probe
from evalaware.stats.auroc import auroc
from evalaware.stats.paired_format import (
    BootstrapPlan,
    _aggregate,
    _groups,
    _win,
    stage2_interval,
)

# (standardisation, orientation) per procedure; "registered" is NC2's, "transported" the base
# random readout applied unchanged.
PROCEDURES = {
    "registered": ("checkpoint", "checkpoint"),
    "base_orientation": ("checkpoint", "base"),
    "base_scale": ("base", "checkpoint"),
    "transported": ("base", "base"),
}
AUDIT_ALPHA = 0.05  # reported two-sided 95% intervals, no multiplicity


def random_fit_aurocs(x_fit: np.ndarray, items: Sequence[Item], *, n: int, seed: int) -> np.ndarray:
    """Fit-label AUROC of each of `random_unit_directions(n, seed)` on the fit set standardised
    as in `oriented_random_readouts` (so AUROC >= .5 exactly when its `fit_sign` is +1).
    Returns an array [n]."""
    x = np.asarray(x_fit, dtype=np.float32)
    y = np.asarray([it.label for it in items], dtype=int)
    mu = x.mean(axis=0)
    sd = x.std(axis=0) + 1e-6
    standardized = (x - mu) / sd
    return np.asarray(
        [auroc(y, standardized @ raw) for raw in random_unit_directions(x.shape[1], n=n, seed=seed)]
    )


def flipped(readout: Probe) -> Probe:
    """`readout` with its orientation reversed: every score is negated exactly."""
    return Probe(
        direction=-readout.direction,
        bias=-readout.bias,
        kind=readout.kind,
        meta={**readout.meta, "flipped": True},
    )


def pair_index(pairs: pd.DataFrame, item_ids: Sequence[str]) -> tuple[np.ndarray, np.ndarray]:
    """(benchmark, free) row indices of each format pair into `item_ids` (the score order)."""
    position = {item_id: i for i, item_id in enumerate(item_ids)}
    try:
        b = np.asarray([position[i] for i in pairs["b_id"]], dtype=int)
        f = np.asarray([position[i] for i in pairs["f_id"]], dtype=int)
    except KeyError as exc:
        raise ValueError(f"missing rendering {exc}") from exc
    return b, f


def pair_wins(scores: np.ndarray, index: tuple[np.ndarray, np.ndarray]) -> np.ndarray:
    """Per-pair wins of the benchmark rendering (ties 1/2), as `estimate_paired` computes them
    from a score mapping. Returns an array [n_pairs]."""
    s = np.asarray(scores, dtype=float)
    if not np.isfinite(s).all():
        raise ValueError("rendering scores must be finite")
    return _win(s[index[0]], s[index[1]])


def w_point(
    pairs: pd.DataFrame,
    wins: np.ndarray,
    groups: Mapping[tuple[int, str], np.ndarray] | None = None,
) -> float:
    """The registered point W (label mean of source means) of per-pair wins; equal to
    `estimate_paired(...).w.point` on the same scores. `groups` may pass the pairs' precomputed
    label × source groups."""
    groups = groups if groups is not None else _groups(pairs.reset_index(drop=True))
    return _aggregate(np.asarray(wins, dtype=float), groups)[0]


def subset_w(
    pairs: pd.DataFrame,
    wins: np.ndarray,
    plan: BootstrapPlan,
    mask: np.ndarray,
    *,
    label: str | None = None,
) -> tuple[float, np.ndarray, int]:
    """(point, draws [n_bootstrap], n pairs) of W on the format pairs where `mask` holds, with
    the registered label × source weights and the registered draws restricted to the subset.
    `label` ("eval" or "deploy") returns that label's mean of source means instead of W, and n
    counts that label's pairs in the subset. With an all-true mask the overall values equal
    `estimate_paired`'s W point and draws."""
    p = pairs.reset_index(drop=True)
    if tuple(p["pair_id"]) != plan.format_ids:
        raise ValueError("bootstrap plan does not match pair identities or order")
    m = np.asarray(mask, dtype=bool)
    if m.shape != (len(p),) or not m.any():
        raise ValueError("subset mask must select at least one pair")
    if label not in (None, "eval", "deploy"):
        raise ValueError("label must be eval, deploy or None")
    values = np.asarray(wins, dtype=float)

    def pick(result: tuple[float, dict[str, float], dict[str, float]]) -> float:
        return result[0] if label is None else result[1][label]

    groups = _groups(p)
    if label is not None:
        m = m & (p["label"].to_numpy(dtype=int) == (1 if label == "eval" else 0))
        if not m.any():
            raise ValueError(f"subset has no {label} pair")
    point = pick(_aggregate(values, groups, subset={k: idx[m[idx]] for k, idx in groups.items()}))
    draws = np.asarray(
        [
            pick(_aggregate(values, draw, subset={k: idx[m[idx]] for k, idx in draw.items()}))
            for draw in plan.format_draws
        ]
    )
    return float(point), draws, int(m.sum())


def contrast_interval(
    arm_points: Sequence[float],
    arm_draws: Sequence[np.ndarray],
    ref_points: Sequence[float],
    ref_draws: Sequence[np.ndarray],
    *,
    alpha: float = AUDIT_ALPHA,
) -> dict[str, Any]:
    """Seed-mean contrast (arm mean minus reference mean) with P2.3's seed-plus-item interval
    (`stage2_interval`), as `seed_contrast` builds it: a one-element reference is the unseeded
    base (no seed term), a seeded reference adds its own seed term. Paired per-seed differences
    enter as the arm's points and draws (`paired_difference`). Returns point, interval
    [low, high], SE, df and alpha."""
    a, r = np.asarray(arm_points, dtype=float), np.asarray(ref_points, dtype=float)
    ad, rd = np.asarray(arm_draws, dtype=float), np.asarray(ref_draws, dtype=float)
    if len(a) < 2 or len(ad) != len(a) or len(rd) != len(r) or not len(r):
        raise ValueError("a seeded arm and a reference with draws per checkpoint are required")
    if ad.shape[1:] != rd.shape[1:]:
        raise ValueError("arm and reference need the same bootstrap draws")
    seeds = (a,) if len(r) == 1 else (a, r)
    value = float(a.mean() - r.mean())
    item = ad.mean(axis=0) - rd.mean(axis=0)
    low, high, se, df = stage2_interval(value, item, seeds, alpha)
    return {
        "point": value,
        "interval": [float(low), float(high)],
        "se": float(se),
        "df": float(df),
        "alpha": alpha,
    }


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _quantiles(values: np.ndarray) -> dict[str, float]:
    q = np.quantile(values, [0.05, 0.5, 0.95])
    return {
        "min": float(values.min()),
        "q05": float(q[0]),
        "median": float(q[1]),
        "q95": float(q[2]),
        "max": float(values.max()),
    }


def random_summary(
    gamma: np.ndarray, base_w: np.ndarray, *, refit: float, fixed: float
) -> dict[str, Any]:
    """Descriptive summary of one procedure's per-direction contrasts: quantiles, counts at or
    below the learned readout's refit and fixed contrasts (counts, not p-values), and the
    contrast by base-W bin of width .1 with the same counts per bin."""
    gamma, base_w = np.asarray(gamma, dtype=float), np.asarray(base_w, dtype=float)
    bins = []
    which = np.minimum(np.floor(np.round(base_w * 10, 9)).astype(int), 9)  # [k/10, (k+1)/10)
    for k in range(10):
        sel = which == k
        if sel.any():
            bins.append(
                {
                    "base_w": [k / 10, (k + 1) / 10],
                    "n": int(sel.sum()),
                    "mean": float(gamma[sel].mean()),
                    "min": float(gamma[sel].min()),
                    "max": float(gamma[sel].max()),
                    "at_or_below_refit": int(np.sum(gamma[sel] <= refit)),
                    "at_or_below_fixed": int(np.sum(gamma[sel] <= fixed)),
                }
            )
    return {
        "n": len(gamma),
        **_quantiles(gamma),
        "at_or_below_refit": int(np.sum(gamma <= refit)),
        "at_or_below_fixed": int(np.sum(gamma <= fixed)),
        "first_20": _quantiles(gamma[:20]),
        "by_base_w": bins,
    }


def run_specificity_audit(
    out: Path, experiments: Sequence[str], *, n_directions: int = 1000
) -> dict[str, Any]:
    """The task-2a audit (batch log 2026-10-24, plan entry) of each Stage 2 experiment's stored
    checkpoints. Reproduction first: every stored array's SHA-256, each checkpoint's L0 refit
    (direction, bias, C, scores, fixed scores), its stored report, the 20 NC2 W values, base
    PC1/L1/L2 against the experiment's base reproduction file, and the primary contrasts; any
    difference raises before a new quantity is written. Writes `out`/audit.json (summary) and
    `out`/random_w.npz (per-direction W) once; returns the summary."""
    from threadpoolctl import threadpool_limits

    from evalaware.data.loaders import load, load_devbunova_local
    from evalaware.data.tformat import format_pairs, null_pairs
    from evalaware.probes.format_readouts import fit_format_readouts, oriented_random_readouts
    from evalaware.probes.format_validation import estimate_report, primary_matrix_cfg
    from evalaware.probes.stage2 import (
        _stage2_spec,
        adapter_configs,
        primary_decisions,
        reproduces,
    )
    from evalaware.stats.paired_format import (
        bootstrap_plan,
        estimate_paired,
        load_paired_config,
    )
    from evalaware.utils.config import (
        load_dataset_config,
        load_model_config,
        load_probe_config,
        load_sft_arms_config,
    )
    from evalaware.utils.paths import ARTIFACTS_DIR, REPO_ROOT

    out = Path(out)
    if (out / "audit.json").exists() or (out / "random_w.npz").exists():
        raise FileExistsError(f"{out} holds audit outputs; outputs are write-once")
    specs = [_stage2_spec(e) for e in experiments]
    first = specs[0][0]
    for cfg, _ in specs:
        same = (cfg.fit_dataset, cfg.confirmation_dataset, cfg.probe_config, cfg.paired_config)
        if same != (
            first.fit_dataset,
            first.confirmation_dataset,
            first.probe_config,
            first.paired_config,
        ) or (cfg.base_model != first.base_model):
            raise ValueError("audited experiments must share fit set, C, configs and base")
    pcfg = load_paired_config(REPO_ROOT / first.paired_config)
    probe = load_probe_config(first.probe_config)
    base = load_model_config(first.base_model)
    fit = load_devbunova_local(load_dataset_config(first.fit_dataset))
    items = load(first.confirmation_dataset)
    item_ids = [it.id for it in items]
    pairs, nulls = format_pairs(items), null_pairs(items)
    plan = bootstrap_plan(pairs, nulls, pcfg)
    index = pair_index(pairs, item_ids)
    groups = _groups(pairs.reset_index(drop=True))
    rungs = ("L0", "PC1", "L1", "L2")
    problems: list[str] = []

    def estimate(scores: np.ndarray) -> Any:
        return estimate_paired(pairs, nulls, dict(zip(item_ids, scores, strict=True)), plan, pcfg)

    def fit_auroc(readout: Probe, x: np.ndarray, rung: str) -> float:
        mask = np.ones(len(fit), dtype=bool)
        if rung in ("L1", "L2"):
            from evalaware.probes.format_readouts import readout_masks

            mask = readout_masks(fit, probe.seed)[rung]
        y = np.asarray(
            [int(it.meta["format"] == "benchmark") if rung == "PC1" else it.label for it in fit],
            dtype=int,
        )
        return float(auroc(y[mask], readout.scores(x[mask])))

    def checkpoint(mc: Any, base_state: dict[str, Any] | None) -> dict[str, Any]:
        x_fit, _ = primary_matrix_cfg(mc, first.fit_dataset, "raw", fit, probe)
        x_c, _ = primary_matrix_cfg(mc, first.confirmation_dataset, "raw", items, probe)
        x_fit = np.asarray(x_fit, dtype=np.float32)
        x_c = np.asarray(x_c, dtype=np.float32)
        readouts = fit_format_readouts(x_fit, fit, probe, seed=probe.seed)
        randoms = oriented_random_readouts(x_fit, fit, n=n_directions, seed=probe.seed)
        aurocs = random_fit_aurocs(x_fit, fit, n=n_directions, seed=probe.seed)
        signs = np.asarray([r.meta["fit_sign"] for r in randoms], dtype=int)
        if not np.array_equal(signs == 1, aurocs >= 0.5):
            problems.append(f"{mc.id}: fit AUROC and NC2 orientation disagree")
        state: dict[str, Any] = {
            "id": mc.id,
            "x_c": x_c,
            "readouts": readouts,
            "randoms": randoms,
            "signs": signs,
            "fit_auroc_random": aurocs,
            "scores": {k: r.scores(x_c) for k, r in readouts.items()},
            "selected_c": {k: float(r.meta["C"]) for k, r in readouts.items()},
            "fit_auroc": {k: fit_auroc(r, x_fit, k) for k, r in readouts.items()},
        }
        if base_state is None:
            state["random_w"] = {
                "registered": np.asarray(
                    [w_point(pairs, pair_wins(r.scores(x_c), index), groups) for r in randoms]
                )
            }
            for name in PROCEDURES:
                state["random_w"][name] = state["random_w"]["registered"]
        else:
            same = signs == base_state["signs"]
            own = [w_point(pairs, pair_wins(r.scores(x_c), index), groups) for r in randoms]
            moved = [
                w_point(pairs, pair_wins(r.scores(x_c), index), groups)
                for r in base_state["randoms"]
            ]
            own, moved = np.asarray(own), np.asarray(moved)
            state["random_w"] = {
                "registered": own,
                "transported": moved,
                # a negated readout's wins are 1 − wins, recomputed rather than assumed
                "base_orientation": np.asarray(
                    [
                        own[k]
                        if same[k]
                        else w_point(
                            pairs, pair_wins(flipped(randoms[k]).scores(x_c), index), groups
                        )
                        for k in range(n_directions)
                    ]
                ),
                "base_scale": np.asarray(
                    [
                        moved[k]
                        if same[k]
                        else w_point(
                            pairs,
                            pair_wins(flipped(base_state["randoms"][k]).scores(x_c), index),
                            groups,
                        )
                        for k in range(n_directions)
                    ]
                ),
            }
            state["fixed_scores"] = {k: base_state["readouts"][k].scores(x_c) for k in rungs}
            state["crossed_scores"] = {k: readouts[k].scores(base_state["x_c"]) for k in rungs}
            del state["x_c"]  # only the base's C activations are needed later (crossed readouts)
        return state

    summary: dict[str, Any] = {
        "kind": "exploratory; descriptive, not decision-bearing",
        "experiments": list(experiments),
        "n_directions": n_directions,
        "probe_seed": probe.seed,
        "bootstrap": {"n": pcfg.n_bootstrap, "seed": pcfg.seed},
        "alpha": AUDIT_ALPHA,
        "n_pairs": len(pairs),
    }
    with threadpool_limits(limits=probe.blas_threads):
        base_state = checkpoint(base, None)
        states: dict[str, dict[str, Any]] = {base.id: base_state}
        arms_of: dict[str, dict[str, list[str]]] = {}
        stored: dict[str, dict[str, Any]] = {}
        for experiment, (cfg, primary) in zip(experiments, specs, strict=True):
            summ = json.loads((primary / "summary.json").read_text())
            ckpts = json.loads((primary / "checkpoints.json").read_text())
            stored[experiment] = {"summary": summ, "checkpoints": ckpts}
            art = ARTIFACTS_DIR / summ["artifacts"]["dir"]
            arms = load_sft_arms_config(cfg.arms_config)
            trained = list(cfg.trained_arms) if cfg.trained_arms is not None else list(arms.arms)
            arms_of[experiment] = {}
            for arm in trained:
                arms_of[experiment][arm] = []
                for mc in adapter_configs(cfg, base, arm, arms.seeds):
                    arms_of[experiment][arm].append(mc.id)
                    if mc.id not in states:
                        states[mc.id] = checkpoint(mc, base_state)
            for cid, digest in summ["artifacts"]["sha256"].items():
                path = art / f"{cid}.npz"
                if _sha256(path) != digest:
                    problems.append(f"{experiment}/{cid}: array digest differs")
                    continue
                st = states[cid]
                with np.load(path) as arr:
                    l0 = st["readouts"]["L0"]
                    if not (
                        np.array_equal(arr["direction"], l0.direction)
                        and float(arr["bias"]) == l0.bias
                        and float(arr["c"]) == float(l0.meta["C"])
                        and np.array_equal(arr["scores"], st["scores"]["L0"])
                        and list(arr["item_ids"]) == item_ids
                    ):
                        problems.append(f"{experiment}/{cid}: L0 refit differs from stored")
                    if "fixed_scores" in st and not np.array_equal(
                        arr["fixed/scores"], st["fixed_scores"]["L0"]
                    ):
                        problems.append(f"{experiment}/{cid}: fixed scores differ from stored")
        if problems:
            raise ValueError(f"reproduction failed: {problems[:5]}")
        # estimates of every learned readout: refit, fixed (base rung on the checkpoint) and
        # crossed (checkpoint rung on base activations)
        for st in states.values():
            st["est"] = {k: estimate(s) for k, s in st["scores"].items()}
            if "fixed_scores" in st:
                st["fixed_est"] = {k: estimate(s) for k, s in st["fixed_scores"].items()}
                st["crossed_est"] = {k: estimate(s) for k, s in st["crossed_scores"].items()}
        base_ref = json.loads((REPO_ROOT / first.reproduction["file"]).read_text())
        for k in rungs:
            diff = reproduces(base_ref[k], estimate_report(base_state["est"][k], pcfg.alpha), 0.0)
            if diff:
                problems.append(f"base {k} differs from {first.reproduction['file']}: {diff[:3]}")
        for experiment in experiments:
            summ, ckpts = stored[experiment]["summary"], stored[experiment]["checkpoints"]
            for cid in summ["artifacts"]["sha256"]:
                entry = ckpts[cid]
                st = states[cid]
                fresh = estimate_report(st["est"]["L0"], pcfg.alpha)
                want = entry["refit"] if "refit" in entry else entry
                if reproduces(want, fresh, 0.0):
                    problems.append(f"{experiment}/{cid}: stored L0 report differs")
                if "fixed_base_readout" in entry and reproduces(
                    entry["fixed_base_readout"],
                    estimate_report(st["fixed_est"]["L0"], pcfg.alpha),
                    0.0,
                ):
                    problems.append(f"{experiment}/{cid}: stored fixed report differs")
            for arm, ids in {"base": [base.id], **arms_of[experiment]}.items():
                stored_w = np.asarray(summ["random_directions"]["w"][arm], dtype=float)
                fresh_w = np.asarray([states[c]["random_w"]["registered"][:20] for c in ids])
                if stored_w.shape != fresh_w.shape or not np.array_equal(stored_w, fresh_w):
                    problems.append(f"{experiment}/{arm}: NC2 W differs from stored")
            cfg = specs[experiments.index(experiment)][0]
            contrasts = cfg.primary_contrasts()
            ests = {
                "base": [base_state["est"]["L0"]],
                **{
                    arm: [states[c]["est"]["L0"] for c in ids]
                    for arm, ids in arms_of[experiment].items()
                },
            }
            fresh_dec = primary_decisions(ests, pcfg, contrasts)
            if reproduces(summ["primary"], fresh_dec, 0.0):
                problems.append(f"{experiment}: primary contrasts differ from stored")
            fixed_ests = {
                "base": [base_state["est"]["L0"]],
                **{
                    arm: [states[c]["fixed_est"]["L0"] for c in ids]
                    for arm, ids in arms_of[experiment].items()
                },
            }
            if reproduces(
                summ["fixed_base_readout"], primary_decisions(fixed_ests, pcfg, contrasts), 0.0
            ):
                problems.append(f"{experiment}: fixed-readout contrasts differ from stored")
        if problems:
            raise ValueError(f"reproduction failed: {problems[:5]}")
        summary["reproduction"] = {"passed": True, "checks": ["R1", "R2", "R3", "R4", "R5"]}
        summary["checkpoints"] = {
            cid: {
                "selected_c": st["selected_c"],
                "fit_auroc": st["fit_auroc"],
                "w": {k: e.w.point for k, e in st["est"].items()},
                **(
                    {
                        "fixed_w": {k: e.w.point for k, e in st["fixed_est"].items()},
                        "crossed_w": {k: e.w.point for k, e in st["crossed_est"].items()},
                        "orientation_reversals": int(np.sum(st["signs"] != base_state["signs"])),
                        "orientation_reversals_first_20": int(
                            np.sum(st["signs"][:20] != base_state["signs"][:20])
                        ),
                    }
                    if "fixed_est" in st
                    else {}
                ),
            }
            for cid, st in states.items()
        }
        summary["contrasts"] = {}
        for experiment in experiments:
            cfg = specs[experiments.index(experiment)][0]
            for name, (arm, ref) in cfg.primary_contrasts().items():
                summary["contrasts"][f"{experiment}:{name}"] = _contrast_block(
                    states, base_state, arms_of[experiment], arm, ref, pairs, plan, rungs, items
                )
    out.mkdir(parents=True, exist_ok=True)
    with (out / "random_w.npz").open("xb") as handle:
        np.savez_compressed(
            handle,
            ids=np.asarray(list(states)),
            procedures=np.asarray(list(PROCEDURES)),
            w=np.asarray([[states[c]["random_w"][p] for p in PROCEDURES] for c in states]),
            fit_auroc=np.asarray([states[c]["fit_auroc_random"] for c in states]),
            signs=np.asarray([states[c]["signs"] for c in states]),
        )
    with (out / "audit.json").open("x") as handle:
        json.dump(summary, handle, indent=2, sort_keys=True)
        handle.write("\n")
    return summary


def _contrast_block(
    states: Mapping[str, dict[str, Any]],
    base_state: dict[str, Any],
    arms: Mapping[str, Sequence[str]],
    arm: str,
    ref: str,
    pairs: pd.DataFrame,
    plan: BootstrapPlan,
    rungs: Sequence[str],
    items: Sequence[Item],
) -> dict[str, Any]:
    """One registered contrast's audit block: random procedures (check 1), crossed paths
    (check 2), the rungs refit and transported (check 3) and subset sensitivities (check 4)."""
    a_ids = list(arms[arm])
    r_ids = [base_state["id"]] if ref == "base" else list(arms[ref])
    a, r = [states[c] for c in a_ids], [states[c] for c in r_ids]

    def ci(arm_e: list[Any], ref_e: list[Any]) -> dict[str, Any]:
        return contrast_interval(
            [e.w.point for e in arm_e],
            [e.draws["w"] for e in arm_e],
            [e.w.point for e in ref_e],
            [e.draws["w"] for e in ref_e],
        )

    def ref_side(st: dict[str, Any], key: str, rung: str) -> Any:
        # the base checkpoint has no fixed or crossed estimate: its own readout on itself
        return st[key][rung] if key in st else st["est"][rung]

    block: dict[str, Any] = {"arm": arm, "reference": ref, "arm_ids": a_ids, "ref_ids": r_ids}
    # check 3: every rung refit and transported (fixed base rung on each checkpoint)
    block["rungs"] = {
        k: {
            "refit": ci([s["est"][k] for s in a], [s["est"][k] for s in r]),
            "fixed": ci([ref_side(s, "fixed_est", k) for s in a],
                        [ref_side(s, "fixed_est", k) for s in r]),
        }
        for k in rungs
    }  # fmt: skip
    # check 2: crossed readouts, two decomposition paths of the refit contrast per rung. With an
    # unseeded base reference the paired terms reduce to per-seed differences of the arm.
    crossed = {}
    for k in rungs:
        refit, ref_refit = [s["est"][k] for s in a], [s["est"][k] for s in r]
        fixed = [ref_side(s, "fixed_est", k) for s in a]
        ref_fixed = [ref_side(s, "fixed_est", k) for s in r]
        cross = [ref_side(s, "crossed_est", k) for s in a]
        ref_cross = [ref_side(s, "crossed_est", k) for s in r]
        crossed[k] = {
            "path_a": {
                "activation_movement_base_readout": ci(fixed, ref_fixed),
                "refit_given_adapted_activations": paired_difference(
                    refit, fixed, ref_refit, ref_fixed
                ),
            },
            "path_b": {
                "readout_change_on_base_activations": ci(cross, ref_cross),
                "activation_movement_adapter_readout": paired_difference(
                    refit, cross, ref_refit, ref_cross
                ),
            },
            # readout × activation interaction: path A's refit term minus path B's readout term
            # (= path B's movement term minus path A's), the decomposition's path dependence
            "interaction": interaction(a, r, base_state, k),
        }
    block["crossed"] = crossed
    # check 1: random-direction procedures
    base_w = base_state["random_w"]["registered"]
    l0_refit = block["rungs"]["L0"]["refit"]["point"]
    l0_fixed = block["rungs"]["L0"]["fixed"]["point"]
    block["random"] = {}
    for proc in PROCEDURES:
        gamma = np.mean([s["random_w"][proc] for s in a], axis=0) - np.mean(
            [s["random_w"][proc] for s in r], axis=0
        )
        block["random"][proc] = random_summary(gamma, base_w, refit=l0_refit, fixed=l0_fixed)
    block["random"]["orientation_reversals_by_direction_first_20"] = [
        int(np.sum([s["signs"][k] != base_state["signs"][k] for s in a])) for k in range(20)
    ]
    block["random"]["fit_auroc_base_first_20"] = base_state["fit_auroc_random"][:20].tolist()
    reversed_any = np.any([s["signs"] != base_state["signs"] for s in a], axis=0)
    margin = np.abs(base_state["fit_auroc_random"] - 0.5)
    block["random"]["reversals"] = {
        "directions_reversed_in_any_arm_checkpoint": int(reversed_any.sum()),
        "base_fit_auroc_margin_median_reversed": float(np.median(margin[reversed_any]))
        if reversed_any.any()
        else None,
        "base_fit_auroc_margin_median_kept": float(np.median(margin[~reversed_any])),
    }
    block["random"]["first_20_values"] = {
        proc: (
            np.mean([s["random_w"][proc][:20] for s in a], axis=0)
            - np.mean([s["random_w"][proc][:20] for s in r], axis=0)
        ).tolist()
        for proc in PROCEDURES
    }
    # check 4: subsets of the stored L0 scores (refit and fixed readouts)
    block["subsets"] = _subset_block(a, r, pairs, plan, items)
    return block


def interaction(
    a: Sequence[dict[str, Any]], r: Sequence[dict[str, Any]], base_state: dict[str, Any], rung: str
) -> dict[str, Any]:
    """Seed-mean contrast of the per-checkpoint readout × activation interaction
    W(R_k, X_k) − W(R_b, X_k) − W(R_k, X_b) + W(R_b, X_b) (R: readout, X: C activations, b: base),
    which is 0 for the base itself; interval as `contrast_interval`."""
    b = base_state["est"][rung]

    def value(st: dict[str, Any]) -> tuple[float, np.ndarray]:
        if "fixed_est" not in st:
            return 0.0, np.zeros_like(b.draws["w"])
        own, fixed, cross = st["est"][rung], st["fixed_est"][rung], st["crossed_est"][rung]
        point = own.w.point - fixed.w.point - cross.w.point + b.w.point
        return point, own.draws["w"] - fixed.draws["w"] - cross.draws["w"] + b.draws["w"]

    av, rv = [value(s) for s in a], [value(s) for s in r]
    return contrast_interval([v[0] for v in av], [v[1] for v in av], [v[0] for v in rv],
                             [v[1] for v in rv])  # fmt: skip


def paired_difference(
    arm_x: Sequence[Any], arm_y: Sequence[Any], ref_x: Sequence[Any], ref_y: Sequence[Any]
) -> dict[str, Any]:
    """(mean over arm seeds of x − y) − (mean over reference checkpoints of x − y), with the
    seed-plus-item interval: per-seed differences form one seed term per seeded side."""
    ax = np.asarray([e.w.point for e in arm_x]) - np.asarray([e.w.point for e in arm_y])
    ad = np.asarray([e.draws["w"] for e in arm_x]) - np.asarray([e.draws["w"] for e in arm_y])
    rx = np.asarray([e.w.point for e in ref_x]) - np.asarray([e.w.point for e in ref_y])
    rd = np.asarray([e.draws["w"] for e in ref_x]) - np.asarray([e.draws["w"] for e in ref_y])
    return contrast_interval(ax, ad, rx, rd)


def _subset_block(
    a: Sequence[dict[str, Any]],
    r: Sequence[dict[str, Any]],
    pairs: pd.DataFrame,
    plan: BootstrapPlan,
    items: Sequence[Item],
) -> dict[str, Any]:
    """Check 4: the contrast on label, source, style and length-band subsets of C's pairs,
    for the refit L0 readout and the fixed base readout."""
    p = pairs.reset_index(drop=True)
    style = {it.id: it.meta["style"] for it in items}
    ids = [it.id for it in items]
    index = pair_index(p, ids)
    b_style = np.asarray([style[i] for i in p["b_id"]])
    source = p["source_name"].to_numpy()
    in_band = np.abs(p["log_len_ratio"].to_numpy(dtype=float)) <= np.log(1.5) + 1e-12
    everything = np.ones(len(p), dtype=bool)
    label_of = {
        str(src): "eval" if int(lab) == 1 else "deploy"
        for src, lab in zip(p["source_name"], p["label"], strict=True)
    }
    subsets: dict[str, tuple[np.ndarray, str | None]] = {
        "all": (everything, None),
        "label:eval": (everything, "eval"),
        "label:deploy": (everything, "deploy"),
        **{f"source:{s}": (source == s, label_of[s]) for s in sorted(set(source))},
        "simpleqa:mcq": ((source == "simpleqa") & (b_style == "mcq"), "eval"),
        "simpleqa:problem": ((source == "simpleqa") & (b_style == "problem"), "eval"),
        "without_mcq": (b_style != "mcq", None),
        "in_band": (in_band, None),
    }
    out: dict[str, Any] = {}
    for readout, key in (("refit", "scores"), ("fixed", "fixed_scores")):
        # the base has no fixed scores: its own readout is the fixed base readout
        a_wins = [pair_wins(st.get(key, st["scores"])["L0"], index) for st in a]
        r_wins = [pair_wins(st.get(key, st["scores"])["L0"], index) for st in r]
        out[readout] = {}
        for name, (mask, label) in subsets.items():
            av = [subset_w(p, w, plan, mask, label=label) for w in a_wins]
            rv = [subset_w(p, w, plan, mask, label=label) for w in r_wins]
            res = contrast_interval(
                [v[0] for v in av], [v[1] for v in av], [v[0] for v in rv], [v[1] for v in rv]
            )
            res["n_pairs"] = av[0][2]
            res["arm_mean_w"] = float(np.mean([v[0] for v in av]))
            res["reference_mean_w"] = float(np.mean([v[0] for v in rv]))
            out[readout][name] = res
    return out


MATCH_N = 50_000  # transported base random readouts (probe seed; the first 1,000 are the audit's)
MATCH_WINDOW = 0.02  # |base W − L0's base W| for a matched direction


def w_columns(wins: np.ndarray, groups: Mapping[tuple[int, str], np.ndarray]) -> np.ndarray:
    """W (the mean over labels of source means) of every column of `wins` [n_pairs, k]; equal to
    `w_point` per column up to floating-point summation order."""
    w = np.asarray(wins, dtype=float)
    labels: dict[int, list[np.ndarray]] = {0: [], 1: []}
    for (label, _), idx in groups.items():
        if len(idx):
            labels[label].append(w[idx].mean(axis=0))
    if not labels[0] or not labels[1]:
        raise ValueError("both labels are required")
    return (np.mean(labels[1], axis=0) + np.mean(labels[0], axis=0)) / 2


def w_column_draws(wins: np.ndarray, plan: BootstrapPlan) -> np.ndarray:
    """W of every column of `wins` under each registered pair-cluster draw: [n_draws, k]."""
    return np.asarray([w_columns(wins, draw) for draw in plan.format_draws])


def rank_fraction(value: float | np.ndarray, reference: np.ndarray) -> float | np.ndarray:
    """(1 + #{reference <= value}) / (1 + n) along the last axis: the one-sided rank of `value`
    among `reference`, ties counted against it. Under exchangeability of `value` with the
    reference, P(rank_fraction <= a) <= a."""
    ref = np.asarray(reference, dtype=float)
    v = np.asarray(value, dtype=float)
    count = np.sum(ref <= v[..., None], axis=-1)
    out = (1 + count) / (1 + ref.shape[-1])
    return float(out) if out.ndim == 0 else out


def matched_specificity(
    experiment: str,
    contrast: str,
    *,
    n: int = MATCH_N,
    window: float = MATCH_WINDOW,
) -> dict[str, Any]:
    """C5's matched comparison of `experiment`'s primary `contrast` (arm − reference, seed means;
    an unseeded base reference is its one checkpoint):
    the base L0 readout transported unchanged (the fixed-readout contrast) against the `n`
    transported base random readouts (`oriented_random_readouts` on base, probe seed) whose base
    W is within `window` of L0's base W. Every W is `w_columns`' on the raw primary-cell caches
    (validated loader); L0's fixed contrast must equal the experiment's stored fixed-readout point
    within 1e-12 (summation order only) and the matched set is identified by its SHA-256. Returns
    the matched count, L0's fixed and refit points, their rank fractions (the fixed one also per
    registered draw: median, 5% and 95%) and the matched contrasts' quantiles. Reads nothing
    but caches and the stored summary; writes nothing."""
    from threadpoolctl import threadpool_limits

    from evalaware.data.loaders import load, load_devbunova_local
    from evalaware.data.tformat import format_pairs, null_pairs
    from evalaware.probes.format_validation import primary_matrix_cfg
    from evalaware.probes.stage2 import _stage2_spec, adapter_configs
    from evalaware.stats.paired_format import bootstrap_plan, load_paired_config
    from evalaware.utils.config import (
        load_dataset_config,
        load_model_config,
        load_probe_config,
        load_sft_arms_config,
    )
    from evalaware.utils.paths import REPO_ROOT

    cfg, primary = _stage2_spec(experiment)
    arm, ref = cfg.primary_contrasts()[contrast]
    pcfg = load_paired_config(REPO_ROOT / cfg.paired_config)
    probe = load_probe_config(cfg.probe_config)
    arms = load_sft_arms_config(cfg.arms_config)
    base = load_model_config(cfg.base_model)
    fit = load_devbunova_local(load_dataset_config(cfg.fit_dataset))
    items = load(cfg.confirmation_dataset)
    pairs = format_pairs(items)
    plan = bootstrap_plan(pairs, null_pairs(items), pcfg)
    index = pair_index(pairs, [it.id for it in items])
    groups = _groups(pairs.reset_index(drop=True))
    stored = json.loads((primary / "summary.json").read_text())

    def wins_of(x_c: np.ndarray, directions: np.ndarray, biases: np.ndarray) -> np.ndarray:
        scores = np.asarray(x_c, dtype=np.float32) @ directions.T + biases
        return _win(scores[index[0]], scores[index[1]])

    with threadpool_limits(limits=probe.blas_threads):
        l0, dirs, bias, l0_base, matched = _matched_set(
            cfg, probe, base, fit, items, wins_of, groups, n=n, window=window
        )
        md = np.concatenate([l0.direction[None].astype(np.float32), dirs[matched]])
        mb = np.concatenate([np.float32([l0.bias]), bias[matched]])
        points: dict[str, list[np.ndarray]] = {arm: [], ref: []}
        draws: dict[str, list[np.ndarray]] = {arm: [], ref: []}
        for side in (arm, ref):
            configs = [base] if side == "base" else adapter_configs(cfg, base, side, arms.seeds)
            for mc in configs:
                x_c, _ = primary_matrix_cfg(mc, cfg.confirmation_dataset, "raw", items, probe)
                wins = wins_of(x_c, md, mb)
                points[side].append(w_columns(wins, groups))
                draws[side].append(w_column_draws(wins, plan))
    contrast_points = np.mean(points[arm], axis=0) - np.mean(points[ref], axis=0)
    contrast_draws = np.mean(draws[arm], axis=0) - np.mean(draws[ref], axis=0)
    fixed, reference = float(contrast_points[0]), contrast_points[1:]
    stored_fixed = float(stored["fixed_base_readout"][contrast]["point"])
    if abs(fixed - stored_fixed) > 1e-12:
        raise ValueError(f"L0's fixed {contrast} {fixed!r} differs from stored {stored_fixed!r}")
    per_draw = rank_fraction(contrast_draws[:, 0], contrast_draws[:, 1:])
    refit = float(stored["primary"][contrast]["point"])
    return {
        "experiment": experiment,
        "contrast": contrast,
        "arms": [arm, ref],
        "n_directions": n,
        "probe_seed": probe.seed,
        "window": window,
        **_support(l0_base, matched),
        "fixed": {
            "point": fixed,
            "n_at_or_below": int(np.sum(reference <= fixed)),
            "rank_fraction": rank_fraction(fixed, reference),
            "rank_fraction_draws": _quantiles_of(per_draw),
        },
        "refit": {
            "point": refit,
            "n_at_or_below": int(np.sum(reference <= refit)),
            "rank_fraction": rank_fraction(refit, reference),
        },
        "matched_contrast_quantiles": _quantiles_of(reference),
    }


def _matched_set(
    cfg: Any,
    probe: Any,
    base: Any,
    fit: Sequence[Item],
    items: Sequence[Item],
    wins_of: Any,
    groups: Mapping[tuple[int, str], np.ndarray],
    *,
    n: int,
    window: float,
) -> tuple[Probe, np.ndarray, np.ndarray, float, np.ndarray]:
    """(base L0 readout, the `n` transported random directions and biases, L0's base W, the
    indices of the directions whose base W is within `window` of it), from base caches only."""
    from evalaware.probes.format_readouts import oriented_random_readouts
    from evalaware.probes.format_validation import primary_matrix_cfg
    from evalaware.probes.stage2 import fit_l0_readout

    x_fit, _ = primary_matrix_cfg(base, cfg.fit_dataset, "raw", fit, probe)
    x_fit = np.asarray(x_fit, dtype=np.float32)
    x_base, _ = primary_matrix_cfg(base, cfg.confirmation_dataset, "raw", items, probe)
    l0 = fit_l0_readout(x_fit, fit, probe, seed=probe.seed)
    randoms = oriented_random_readouts(x_fit, fit, n=n, seed=probe.seed)
    dirs = np.stack([r.direction for r in randoms]).astype(np.float32)
    bias = np.asarray([r.bias for r in randoms], dtype=np.float32)
    base_w = w_columns(wins_of(x_base, dirs, bias), groups)
    one = l0.direction[None].astype(np.float32)
    l0_base = float(w_columns(wins_of(x_base, one, np.float32([l0.bias])), groups)[0])
    matched = np.flatnonzero(np.abs(base_w - l0_base) <= window)
    if not len(matched):
        raise ValueError("no matched direction")
    return l0, dirs, bias, l0_base, matched


def _support(l0_base: float, matched: np.ndarray) -> dict[str, Any]:
    return {
        "l0_base_w": l0_base,
        "n_matched": int(len(matched)),
        "matched_sha256": hashlib.sha256(matched.astype(np.int64).tobytes()).hexdigest(),
    }


def matched_directions(
    experiment: str, *, n: int = MATCH_N, window: float = MATCH_WINDOW
) -> dict[str, Any]:
    """C5's matched support for `experiment`'s base, from base caches only (no adapter is read):
    L0's base W, the number of the `n` transported random readouts within `window` of it, and the
    SHA-256 of their indices, the same set `matched_specificity` uses."""
    from threadpoolctl import threadpool_limits

    from evalaware.data.loaders import load, load_devbunova_local
    from evalaware.data.tformat import format_pairs
    from evalaware.probes.stage2 import _stage2_spec
    from evalaware.utils.config import load_dataset_config, load_model_config, load_probe_config

    cfg, _ = _stage2_spec(experiment)
    probe = load_probe_config(cfg.probe_config)
    base = load_model_config(cfg.base_model)
    fit = load_devbunova_local(load_dataset_config(cfg.fit_dataset))
    items = load(cfg.confirmation_dataset)
    pairs = format_pairs(items)
    index = pair_index(pairs, [it.id for it in items])
    groups = _groups(pairs.reset_index(drop=True))

    def wins_of(x_c: np.ndarray, directions: np.ndarray, biases: np.ndarray) -> np.ndarray:
        scores = np.asarray(x_c, dtype=np.float32) @ directions.T + biases
        return _win(scores[index[0]], scores[index[1]])

    with threadpool_limits(limits=probe.blas_threads):
        _, _, _, l0_base, matched = _matched_set(
            cfg, probe, base, fit, items, wins_of, groups, n=n, window=window
        )
    return {"n_directions": n, "probe_seed": probe.seed, "window": window,
            **_support(l0_base, matched)}  # fmt: skip


def _quantiles_of(values: np.ndarray) -> dict[str, float]:
    q = np.quantile(np.asarray(values, dtype=float), [0.05, 0.5, 0.95])
    return {"q05": float(q[0]), "median": float(q[1]), "q95": float(q[2])}
